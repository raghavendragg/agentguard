import time
from uuid import uuid4

from agentguard.llm.llm_provider import LLMProvider
from agentguard.security.security_pipeline import analyze_prompt
from agentguard.security.pii_detector import detect_sensitive_data
from agentguard.core.agent_registry import (
    is_registered_agent,
)

# Temporary chat access allowlist for Phase 1.
# Replace with authenticated agent policies later.
ALLOWED_CHAT_AGENTS = frozenset(
    {
        "customer_support",
        "financial_analyst",
        "hr_assistant",
    }
)


class GatewayError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message

        super().__init__(message)


class GatewayService:
    def __init__(
        self,
        provider: LLMProvider | None = None,
    ):
        self.provider = provider

    def chat(self, agent_id: str, prompt: str) -> dict:

        request_id = str(uuid4())

        start_time = time.perf_counter()

        # 1. Validate agent registration
        # if agent_id not in ALLOWED_CHAT_AGENTS:
        if not is_registered_agent(agent_id):
            raise GatewayError(
                code="UNAUTHORIZED_AGENT",
                message="Agent is not permitted to access the gateway",
            )

        # 2. Perform input security checks
        try:
            security_result = analyze_prompt(prompt)

            action = security_result["overall_action"]

            if action not in {"ALLOW", "MASK", "FLAG", "BLOCK"}:
                raise ValueError("Unknown security decision")

        except Exception:
            raise GatewayError(
                code="SECURITY_ENGINE_ERROR",
                message="Input security validation failed",
            ) from None

        # 3. Block suspicious requests
        if action in {"BLOCK", "FLAG"}:
            raise GatewayError(
                code="PROMPT_REJECTED",
                message="Prompt rejected by security policy",
            )

        # 4. Prepare sanitized input
        try:
            sanitized_prompt = security_result["sanitized_prompt"]

            if not isinstance(sanitized_prompt, str) or not sanitized_prompt.strip():
                raise ValueError("Invalid sanitized prompt")

            risk_score = security_result["injection_analysis"]["risk_score"]

            input_entities = security_result["pii_analysis"]["total_entities"]

        except Exception:
            raise GatewayError(
                code="SECURITY_ENGINE_ERROR",
                message="Unable to prepare secure input",
            ) from None

        # 5. Generate LLM response
        provider = self.provider or LLMProvider()

        llm_result = provider.generate(sanitized_prompt)

        # 6. Scan and sanitize LLM output
        try:
            output_security = detect_sensitive_data(llm_result["response"])

            safe_response = output_security["masked_text"]

            output_entities = output_security["total_entities"]

            output_action = (
                "MASK" if output_security["contains_sensitive_data"] else "ALLOW"
            )

            if not isinstance(safe_response, str) or not safe_response.strip():
                raise ValueError("Invalid sanitized output")

        except Exception:
            raise GatewayError(
                code="SECURITY_ENGINE_ERROR",
                message="Output security validation failed",
            ) from None

        # 7. Calculate total gateway latency
        total_latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        # 8. Construct response
        return {
            "request_id": request_id,
            "agent_id": agent_id,
            "status": "SUCCESS",
            "model": llm_result["model"],
            "response": safe_response,
            "finish_reason": llm_result["finish_reason"],
            "security": {
                "input_action": action,
                "injection_risk_score": risk_score,
                "input_sensitive_entities": input_entities,
                "output_sensitive_entities": output_entities,
                "output_action": output_action,
            },
            "usage": llm_result["usage"],
            "llm_latency_ms": llm_result["latency_ms"],
            "total_latency_ms": total_latency_ms,
        }
