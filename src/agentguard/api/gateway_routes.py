from fastapi import APIRouter, HTTPException

from agentguard.api.gateway_schemas import (
    GatewayChatRequest,
    GatewayChatResponse,
)
from agentguard.llm.gateway_service import (
    GatewayError,
    GatewayService,
)
from agentguard.llm.exceptions import (
    LLMConnectionError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)


router = APIRouter(
    prefix="/api/v1/gateway",
    tags=["LLM Gateway"],
)


@router.post(
    "/chat",
    response_model=GatewayChatResponse,
)
def gateway_chat(request: GatewayChatRequest):

    try:
        service = GatewayService()

        return service.chat(
            agent_id=request.agent_id,
            prompt=request.prompt,
        )

    except GatewayError as exc:
        status_codes = {
            "UNAUTHORIZED_AGENT": 403,
            "PROMPT_REJECTED": 403,
            "SECURITY_ENGINE_ERROR": 500,
        }

        raise HTTPException(
            status_code=status_codes.get(exc.code, 500),
            detail={
                "code": exc.code,
                "message": exc.message,
            },
        ) from None

    except LLMTimeoutError:
        raise HTTPException(
            status_code=504,
            detail={
                "code": "LLM_TIMEOUT",
                "message": "LLM request timed out",
            },
        ) from None

    except LLMConnectionError:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "LLM_UNAVAILABLE",
                "message": "LLM provider is unavailable",
            },
        ) from None

    except LLMResponseError:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "INVALID_LLM_RESPONSE",
                "message": "Invalid response from LLM",
            },
        ) from None

    except LLMProviderError:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "LLM_PROVIDER_ERROR",
                "message": "LLM request failed",
            },
        ) from None

    except Exception:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "INTERNAL_ERROR",
                "message": "Gateway request failed",
            },
        ) from None
