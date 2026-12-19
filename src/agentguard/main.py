from fastapi import FastAPI

from agentguard.api.routes import router as security_router

from agentguard.api.policy_routes import router as policy_router

from agentguard.api.gateway_routes import (
    router as gateway_router,
)

from agentguard.api.monitoring_routes import (
    router as monitoring_router,
)

from fastapi.exceptions import RequestValidationError

from agentguard.api.exception_handlers import (
    validation_exception_handler,
)

from agentguard.api.redteam_routes import (
    router as redteam_router,
)

from agentguard.api.audit_routes import router as audit_router

app = FastAPI(
    title="AgentGuard",
    description="AI Agent Security & Governance Platform",
    version="0.1.0",
)

app.include_router(monitoring_router)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.include_router(redteam_router)

app.include_router(security_router)
app.include_router(policy_router)
app.include_router(gateway_router)
app.include_router(audit_router)


@app.get("/")
def root():
    return {
        "application": "AgentGuard",
        "version": "0.1.0",
        "message": "AI Security Gateway is running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "agentguard-api"}


def run():
    import uvicorn

    uvicorn.run("agentguard.main:app", host="127.0.0.1", port=8000, reload=True)
