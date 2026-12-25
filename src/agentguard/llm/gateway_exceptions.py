from uuid import UUID

from agentguard.core.error_codes import (
    GatewayErrorCode,
    get_error_definition,
)


class GatewayError(Exception):
    """Safe gateway execution exception."""

    def __init__(
        self,
        code: GatewayErrorCode,
        request_id: UUID,
    ):
        definition = get_error_definition(code)

        self.code = code
        self.request_id = request_id
        self.http_status = definition.http_status
        self.message = definition.message

        super().__init__(self.message)
