import logging
from uuid import UUID

from pydantic import ValidationError

from agentguard.audit.audit_service import AuditService
from agentguard.audit.enums import (
    AuditEventType,
    AuditStatus,
)
from agentguard.audit.exceptions import AuditValidationError
from agentguard.audit.schemas import AuditEventCreate
from agentguard.core.error_codes import (
    GatewayErrorCode,
    get_error_definition,
)
from agentguard.llm.request_context import GatewayRequestContext

logger = logging.getLogger(__name__)


class GatewayAuditAdapter:
    """Convert gateway metadata into audit events."""

    def __init__(
        self,
        audit_service: AuditService | None = None,
    ):
        self.audit_service = (
            audit_service if audit_service is not None else AuditService()
        )

    def record_success(
        self,
        context: GatewayRequestContext,
    ) -> UUID:
        """Record a successful gateway request."""

        return self._record(
            context=context,
            status=AuditStatus.SUCCESS,
            http_status=200,
        )

    def record_error(
        self,
        context: GatewayRequestContext,
        error_code: GatewayErrorCode,
    ) -> UUID:
        """Record a rejected or failed gateway request."""

        definition = get_error_definition(error_code)

        status = (
            AuditStatus.REJECTED
            if definition.http_status == 403
            else AuditStatus.FAILED
        )

        return self._record(
            context=context,
            status=status,
            http_status=definition.http_status,
            error_code=error_code,
        )

    def _record(
        self,
        context: GatewayRequestContext,
        status: AuditStatus,
        http_status: int,
        error_code: GatewayErrorCode | None = None,
    ) -> UUID:
        """Validate and persist gateway audit metadata."""

        try:
            event_data = AuditEventCreate(
                request_id=context.request_id,
                agent_id=context.agent_id,
                event_type=AuditEventType.GATEWAY_CHAT,
                status=status,
                model=context.model,
                input_action=context.input_action,
                output_action=context.output_action,
                injection_risk_score=context.injection_risk_score,
                input_sensitive_entities=context.input_sensitive_entities,
                output_sensitive_entities=context.output_sensitive_entities,
                prompt_tokens=context.prompt_tokens,
                completion_tokens=context.completion_tokens,
                total_tokens=context.total_tokens,
                llm_latency_ms=context.llm_latency_ms,
                total_latency_ms=context.total_latency_ms,
                http_status=http_status,
                error_code=error_code,
            )

        except ValidationError as exc:
            validation_errors = [
                {
                    "field": ".".join(str(part) for part in error["loc"]) or "model",
                    "type": error["type"],
                }
                for error in exc.errors(
                    include_input=False,
                    include_context=False,
                    include_url=False,
                )
            ]

            logger.error(
                "Gateway audit metadata validation failed; "
                "request_id=%s; status=%s; "
                "validation_errors=%s",
                context.request_id,
                status.value,
                validation_errors,
            )

            raise AuditValidationError("Invalid gateway audit metadata") from None

        return self.audit_service.record_event(event_data)
