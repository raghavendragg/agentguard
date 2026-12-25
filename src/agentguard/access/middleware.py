"""Centralized HTTP access protection for AgentGaurd."""

import hmac
from uuid import uuid4

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from agentguard.access.config import AccessConfig
from agentguard.access.rate_limiter import SlidingWindowRateLimiter


def access_error_response(
    status_code: int,
    code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Build a sanitized access security error response."""

    request_id = str(uuid4())

    response_headers = {
        **(headers or {}),
        "X-Request-ID": request_id,
        "Cache-Control": "no-store",
    }

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": {
                "request_id": request_id,
                "code": code,
                "message": message,
            }
        },
        headers=response_headers,
    )


class AccessMiddleware:
    """Protect HTTP access and application resources."""

    def __init__(
        self,
        app: ASGIApp,
        config: AccessConfig,
    ) -> None:
        self.app = app
        self.config = config

        self._expected_key = (
            config.api_key.get_secret_value().encode("ascii")
            if config.auth_enabled and config.api_key is not None
            else None
        )

        self._rate_limiter = (
            SlidingWindowRateLimiter(
                max_requests=config.rate_limit_requests,
                window_seconds=config.rate_limit_window_seconds,
            )
            if config.rate_limit_enabled
            else None
        )

    @staticmethod
    def _is_public_endpoint(scope: Scope) -> bool:
        """Allow only the minimal public health endpoint."""

        return scope["method"] == "GET" and scope["path"] == "/health"

    @staticmethod
    def _is_gateway_request(scope: Scope) -> bool:
        """Identify requests that may invoke the LLM."""

        return (
            scope["method"] == "POST"
            and scope["path"].rstrip("/") == "/api/v1/gateway/chat"
        )

    def _has_valid_api_key(self, scope: Scope) -> bool:
        """Validate exactly one API key header."""

        supplied_keys = [
            value
            for name, value in scope.get("headers", [])
            if name.lower() == b"x-api-key"
        ]

        if len(supplied_keys) != 1:
            return False

        if self._expected_key is None:
            return False

        supplied_key = supplied_keys[0]

        if not 32 <= len(supplied_key) <= 256:
            return False

        return hmac.compare_digest(
            supplied_key,
            self._expected_key,
        )

    def _validate_content_length(
        self,
        scope: Scope,
    ) -> JSONResponse | None:
        """Reject invalid or oversized declared body sizes."""

        values = [
            value
            for name, value in scope.get("headers", [])
            if name.lower() == b"content-length"
        ]

        if not values:
            return None

        if len(values) != 1 or not values[0].isdigit():
            return access_error_response(
                status_code=400,
                code="INVALID_CONTENT_LENGTH",
                message="Invalid request content length",
            )

        # Normalize leading zeros and avoid parsing huge integers.
        normalized = values[0].lstrip(b"0") or b"0"
        maximum = str(self.config.max_body_bytes).encode("ascii")

        if len(normalized) > len(maximum) or (
            len(normalized) == len(maximum) and normalized > maximum
        ):
            return self._body_size_error()

        return None

    @staticmethod
    def _body_size_error() -> JSONResponse:
        """Return a sanitized oversized request response."""

        return access_error_response(
            status_code=413,
            code="REQUEST_TOO_LARGE",
            message="Request body exceeds the permitted size",
        )

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        """Apply access protection before route processing."""

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # --------------------------------------------------
        # 1. API authentication
        # --------------------------------------------------

        if (
            self.config.auth_enabled
            and not self._is_public_endpoint(scope)
            and not self._has_valid_api_key(scope)
        ):
            response = access_error_response(
                status_code=401,
                code="UNAUTHORIZED",
                message="API authentication failed",
                headers={
                    "WWW-Authenticate": "APIKey",
                },
            )

            await response(scope, receive, send)
            return

        # --------------------------------------------------
        # 2. Declared request body size
        # --------------------------------------------------

        length_error = self._validate_content_length(scope)

        if length_error is not None:
            await length_error(scope, receive, send)
            return

        # --------------------------------------------------
        # 3. Actual request body size
        # --------------------------------------------------

        body = bytearray()

        while True:
            message = await receive()

            if message["type"] == "http.disconnect":
                return

            if message["type"] != "http.request":
                continue

            chunk = message.get("body", b"")

            if len(body) + len(chunk) > self.config.max_body_bytes:
                response = self._body_size_error()

                await response(scope, receive, send)
                return

            body.extend(chunk)

            if not message.get("more_body", False):
                break

        request_body = bytes(body)
        del body

        # --------------------------------------------------
        # 4. Gateway rate limiting
        # --------------------------------------------------

        if self._rate_limiter is not None and self._is_gateway_request(scope):
            decision = self._rate_limiter.check()

            if not decision.allowed:
                response = access_error_response(
                    status_code=429,
                    code="RATE_LIMIT_EXCEEDED",
                    message="Gateway request limit exceeded",
                    headers={
                        "Retry-After": str(decision.retry_after),
                    },
                )

                await response(scope, receive, send)
                return

        # --------------------------------------------------
        # 5. Replay validated body to FastAPI
        # --------------------------------------------------

        body_delivered = False

        async def replay_receive() -> Message:
            nonlocal body_delivered

            if not body_delivered:
                body_delivered = True

                return {
                    "type": "http.request",
                    "body": request_body,
                    "more_body": False,
                }

            return await receive()

        await self.app(
            scope,
            replay_receive,
            send,
        )
