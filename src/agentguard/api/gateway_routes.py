
from fastapi import APIRouter, HTTPException, Response

from agentguard.api.gateway_schemas import (
    GatewayChatRequest,
    GatewayChatResponse,
)
from agentguard.llm.gateway_exceptions import GatewayError
from agentguard.llm.gateway_service import GatewayService


router = APIRouter(
    prefix="/api/v1/gateway",
    tags=["LLM Gateway"],
)


@router.post(
    "/chat",
    response_model=GatewayChatResponse,
)
def gateway_chat(
    request: GatewayChatRequest,
    response: Response,
):
    """Process a secure and audited gateway request."""

    try:
        service = GatewayService()

        result = service.chat(
            agent_id=request.agent_id,
            prompt=request.prompt,
        )

        response.headers["X-Request-ID"] = (
            result["request_id"]
        )

        return result

    except GatewayError as exc:
        request_id = str(exc.request_id)

        raise HTTPException(
            status_code=exc.http_status,
            detail={
                "request_id": request_id,
                "code": exc.code.value,
                "message": exc.message,
            },
            headers={
                "X-Request-ID": request_id,
            },
        ) from None
