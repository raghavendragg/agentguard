
import logging
from typing import NoReturn

from agentguard.api.gateway_schemas import GatewayChatResponse
from agentguard.audit.enums import InputAction, OutputAction
from agentguard.core.error_codes import GatewayErrorCode
from agentguard.core.metadata_validator import (
    validate_boolean,
    validate_count,
    validate_input_action,
    validate_latency,
    validate_risk_score,
)
from agentguard.llm.exceptions import (
    LLMConnectionError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)
from agentguard.llm.gateway_audit import GatewayAuditAdapter
from agentguard.llm.gateway_exceptions import GatewayError
from agentguard.llm.llm_provider import LLMProvider
from agentguard.llm.request_context import GatewayRequestContext
from agentguard.security.pii_detector import detect_sensitive_data
from agentguard.security.security_pipeline import analyze_prompt


logger = logging.getLogger(__name__)


class GatewayService:
    """Secure LLM gateway with mandatory audit logging."""

    def __init__(
        self,
        provider: LLMProvider | None = None,
        audit_adapter: GatewayAuditAdapter | None = None,
    ):
        self.provider = provider

        self.audit_adapter = (
            audit_adapter
            if audit_adapter is not None
            else GatewayAuditAdapter()
        )

    # ==========================================
    # Public gateway entry point
    # ==========================================

    def chat(
        self,
        agent_id: str,
        prompt: str,
    ) -> dict:

        context = GatewayRequestContext(
            agent_id=agent_id
        )

        try:
            result = self._execute(
                context=context,
                prompt=prompt,
            )

        except GatewayError as exc:
            self._record_error(
                context,
                exc.code,
            )
            raise

        except LLMTimeoutError:
            self._fail(
                context,
                GatewayErrorCode.LLM_TIMEOUT,
            )

        except LLMConnectionError:
            self._fail(
                context,
                GatewayErrorCode.LLM_UNAVAILABLE,
            )

        except LLMResponseError:
            self._fail(
                context,
                GatewayErrorCode.INVALID_LLM_RESPONSE,
            )

        except LLMProviderError:
            self._fail(
                context,
                GatewayErrorCode.LLM_PROVIDER_ERROR,
            )

        except Exception:
            self._fail(
                context,
                GatewayErrorCode.INTERNAL_ERROR,
            )

        self._record_success(context)

        return result

    # ==========================================
    # Gateway execution orchestration
    # ==========================================

    def _execute(
        self,
        context: GatewayRequestContext,
        prompt: str,
    ) -> dict:

        if context.agent_id is None:
            raise GatewayError(
                code=GatewayErrorCode.UNAUTHORIZED_AGENT,
                request_id=context.request_id,
            )

        sanitized_prompt = self._validate_input(
            context,
            prompt,
        )

        llm_result = self._invoke_llm(
            context,
            sanitized_prompt,
        )

        safe_response = self._validate_output(
            context,
            llm_result["response"],
        )

        response = GatewayChatResponse(
            request_id=str(context.request_id),
            agent_id=context.agent_id,
            status="SUCCESS",
            model=llm_result["model"],
            response=safe_response,
            finish_reason=llm_result["finish_reason"],
            security={
                "input_action": context.input_action,
                "injection_risk_score": (
                    context.injection_risk_score
                ),
                "input_sensitive_entities": (
                    context.input_sensitive_entities
                ),
                "output_sensitive_entities": (
                    context.output_sensitive_entities
                ),
                "output_action": context.output_action,
            },
            usage={
                "prompt_tokens": context.prompt_tokens,
                "completion_tokens": (
                    context.completion_tokens
                ),
                "total_tokens": context.total_tokens,
            },
            llm_latency_ms=context.llm_latency_ms,
            total_latency_ms=context.total_latency_ms,
        )

        return response.model_dump(mode="json")

    # ==========================================
    # Input security and metadata validation
    # ==========================================

    def _validate_input(
        self,
        context: GatewayRequestContext,
        prompt: str,
    ) -> str:

        try:
            security_result = analyze_prompt(prompt)

            input_action = validate_input_action(
                security_result["overall_action"]
            )

            injection_risk_score = validate_risk_score(
                security_result["injection_analysis"][
                    "risk_score"
                ]
            )

            input_sensitive_entities = validate_count(
                security_result["pii_analysis"][
                    "total_entities"
                ]
            )

            # Validate security decision consistency.
            if injection_risk_score >= 70:
                expected_action = InputAction.BLOCK

            elif injection_risk_score >= 30:
                expected_action = InputAction.FLAG

            elif input_sensitive_entities > 0:
                expected_action = InputAction.MASK

            else:
                expected_action = InputAction.ALLOW

            if input_action != expected_action:
                raise ValueError(
                    "Inconsistent input security decision"
                )

            sanitized_prompt = ""

            if input_action not in {
                InputAction.FLAG,
                InputAction.BLOCK,
            }:
                sanitized_prompt = security_result[
                    "sanitized_prompt"
                ]

                if (
                    not isinstance(sanitized_prompt, str)
                    or not sanitized_prompt.strip()
                ):
                    raise ValueError(
                        "Invalid sanitized prompt"
                    )

        except Exception:
            raise GatewayError(
                code=GatewayErrorCode.SECURITY_ENGINE_ERROR,
                request_id=context.request_id,
            ) from None

        # Update context only after validation.
        context.input_action = input_action

        context.injection_risk_score = (
            injection_risk_score
        )

        context.input_sensitive_entities = (
            input_sensitive_entities
        )

        if input_action in {
            InputAction.FLAG,
            InputAction.BLOCK,
        }:
            raise GatewayError(
                code=GatewayErrorCode.PROMPT_REJECTED,
                request_id=context.request_id,
            )

        return sanitized_prompt

    # ==========================================
    # LLM invocation and metadata validation
    # ==========================================

    def _invoke_llm(
        self,
        context: GatewayRequestContext,
        prompt: str,
    ) -> dict:

        provider = (
            self.provider
            if self.provider is not None
            else LLMProvider()
        )

        context.model = provider.config.model

        # Preserve provider-specific exceptions.
        result = provider.generate(prompt)

        try:
            if not isinstance(result, dict):
                raise ValueError(
                    "Invalid provider response"
                )

            usage = result["usage"]

            if not isinstance(usage, dict):
                raise ValueError(
                    "Invalid token usage"
                )

            prompt_tokens = validate_count(
                usage.get("prompt_tokens"),
                allow_none=True,
            )

            completion_tokens = validate_count(
                usage.get("completion_tokens"),
                allow_none=True,
            )

            total_tokens = validate_count(
                usage.get("total_tokens"),
                allow_none=True,
            )

            llm_latency_ms = validate_latency(
                result["latency_ms"]
            )

            response = result["response"]

            if (
                not isinstance(response, str)
                or not response.strip()
            ):
                raise ValueError(
                    "Invalid response content"
                )

            model = result["model"]

            if (
                not isinstance(model, str)
                or not model.strip()
                or len(model) > 200
            ):
                raise ValueError(
                    "Invalid model identifier"
                )

            finish_reason = result["finish_reason"]

            if finish_reason is not None and (
                not isinstance(finish_reason, str)
                or not finish_reason.strip()
                or len(finish_reason) > 100
            ):
                raise ValueError(
                    "Invalid finish reason"
                )

        except Exception:
            raise LLMResponseError(
                "Invalid LLM response metadata"
            ) from None

        # Update context only after validation.
        context.prompt_tokens = prompt_tokens

        context.completion_tokens = completion_tokens

        context.total_tokens = total_tokens

        context.llm_latency_ms = llm_latency_ms

        return {
            "model": model,
            "response": response,
            "finish_reason": finish_reason,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
            },
            "latency_ms": llm_latency_ms,
        }

    # ==========================================
    # Output security and metadata validation
    # ==========================================

    def _validate_output(
        self,
        context: GatewayRequestContext,
        response: str,
    ) -> str:

        try:
            security_result = detect_sensitive_data(
                response
            )

            contains_sensitive_data = validate_boolean(
                security_result["contains_sensitive_data"]
            )

            output_sensitive_entities = validate_count(
                security_result["total_entities"]
            )

            safe_response = security_result[
                "masked_text"
            ]

            if (
                not isinstance(safe_response, str)
                or not safe_response.strip()
            ):
                raise ValueError(
                    "Invalid sanitized output"
                )

            if contains_sensitive_data != (
                output_sensitive_entities > 0
            ):
                raise ValueError(
                    "Inconsistent output security metadata"
                )

            output_action = (
                OutputAction.MASK
                if contains_sensitive_data
                else OutputAction.ALLOW
            )

        except Exception:
            raise GatewayError(
                code=GatewayErrorCode.SECURITY_ENGINE_ERROR,
                request_id=context.request_id,
            ) from None

        # Update context only after validation.
        context.output_sensitive_entities = (
            output_sensitive_entities
        )

        context.output_action = output_action

        return safe_response

    # ==========================================
    # Audit success handling
    # ==========================================

    def _record_success(
        self,
        context: GatewayRequestContext,
    ) -> None:

        try:
            self.audit_adapter.record_success(
                context
            )

        except Exception:
            self._raise_audit_failure(context)

    # ==========================================
    # Audit error handling
    # ==========================================

    def _record_error(
        self,
        context: GatewayRequestContext,
        code: GatewayErrorCode,
    ) -> None:

        try:
            self.audit_adapter.record_error(
                context,
                code,
            )

        except Exception:
            self._raise_audit_failure(context)

    # ==========================================
    # Gateway failure handling
    # ==========================================

    def _fail(
        self,
        context: GatewayRequestContext,
        code: GatewayErrorCode,
    ) -> NoReturn:

        self._record_error(
            context,
            code,
        )

        raise GatewayError(
            code=code,
            request_id=context.request_id,
        ) from None

    # ==========================================
    # Mandatory audit failure handling
    # ==========================================

    @staticmethod
    def _raise_audit_failure(
        context: GatewayRequestContext,
    ) -> NoReturn:

        logger.error(
            "Gateway audit failed; request_id=%s",
            context.request_id,
        )

        raise GatewayError(
            code=GatewayErrorCode.AUDIT_UNAVAILABLE,
            request_id=context.request_id,
        ) from None
