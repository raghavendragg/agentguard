from uuid import uuid4

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Return sanitized request validation errors."""

    request_id = str(uuid4())

    return JSONResponse(
        status_code=422,
        content={
            "detail": {
                "request_id": request_id,
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
            }
        },
        headers={
            "X-Request-ID": request_id,
        },
    )
