from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from agentguard.access.config import (
    AccessConfig,
    get_access_config,
)
from agentguard.access.middleware import AccessMiddleware
from agentguard.api.audit_routes import router as audit_router
from agentguard.api.exception_handlers import (
    validation_exception_handler,
)
from agentguard.api.gateway_routes import (
    router as gateway_router,
)
from agentguard.api.monitoring_routes import (
    router as monitoring_router,
)
from agentguard.api.policy_routes import router as policy_router
from agentguard.api.redteam_routes import (
    router as redteam_router,
)
from agentguard.api.routes import router as security_router


def root():
    return {
        "application": "AgentGuard",
        "version": "0.1.0",
        "message": "AI Security Gateway is running",
    }


def health_check():
    return {
        "status": "healthy",
        "service": "agentguard-api",
    }


def create_app(
    access_config: AccessConfig | None = None,
) -> FastAPI:
    """Create AgentGaurd with validated access settings."""

    config = access_config if access_config is not None else get_access_config()

    application = FastAPI(
        title="AgentGuard",
        description="AI Agent Security & Governance Platform",
        version="0.1.0",
        docs_url="/docs" if config.docs_enabled else None,
        redoc_url="/redoc" if config.docs_enabled else None,
        openapi_url=("/openapi.json" if config.docs_enabled else None),
    )

    application.add_middleware(
        AccessMiddleware,
        config=config,
    )

    application.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    application.include_router(monitoring_router)
    application.include_router(redteam_router)
    application.include_router(security_router)
    application.include_router(policy_router)
    application.include_router(gateway_router)
    application.include_router(audit_router)

    application.add_api_route(
        "/",
        root,
        methods=["GET"],
    )

    application.add_api_route(
        "/health",
        health_check,
        methods=["GET"],
    )

    return application


app = create_app()


def run():
    import uvicorn

    uvicorn.run(
        "agentguard.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
