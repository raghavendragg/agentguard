import httpx
from config import (
    API_BASE_URL,
    API_KEY,
    API_TIMEOUT,
    GATEWAY_TIMEOUT,
)


class APIClientError(Exception):
    """Dashboard API communication error."""


class APIClient:
    def __init__(self):
        self.base_url = API_BASE_URL
        self.timeout = API_TIMEOUT

        self._headers = {}

        if API_KEY:
            self._headers["X-API-Key"] = API_KEY

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        payload: dict | None = None,
        timeout: float | None = None,
    ):
        try:
            response = httpx.request(
                method=method,
                url=f"{self.base_url}{endpoint}",
                headers=self._headers,
                params=params,
                json=payload,
                timeout=(timeout if timeout is not None else self.timeout),
                follow_redirects=False,
            )

        except httpx.TimeoutException:
            raise APIClientError("Backend request timed out.") from None

        except httpx.RequestError:
            raise APIClientError("Unable to connect to AgentGaurd backend.") from None

        # Application access errors.
        if response.status_code == 401:
            raise APIClientError(
                "Backend authentication failed. Contact the dashboard administrator."
            )

        if response.status_code == 413:
            raise APIClientError(
                "Request exceeds the permitted size. Please reduce the input length."
            )

        if response.status_code == 429:
            retry_after = response.headers.get(
                "Retry-After",
                "",
            )

            if (
                retry_after.isascii()
                and retry_after.isdigit()
                and len(retry_after) <= 4
                and 1 <= int(retry_after) <= 3600
            ):
                message = (
                    "Gateway request limit reached. "
                    f"Please retry after {retry_after} seconds."
                )
            else:
                message = "Gateway request limit reached. Please try again later."

            raise APIClientError(message)

        if not response.is_success:
            message = f"Backend request failed (HTTP {response.status_code})."

            try:
                body = response.json()

                if isinstance(body, dict):
                    detail = body.get("detail")

                    if isinstance(detail, dict):
                        backend_message = detail.get("message")

                        if isinstance(backend_message, str):
                            message = backend_message

            except ValueError:
                pass

            raise APIClientError(message)

        try:
            return response.json()

        except ValueError:
            raise APIClientError("Backend returned an invalid JSON response.") from None

    def get(self, endpoint: str, params: dict | None = None):

        return self._request(
            method="GET",
            endpoint=endpoint,
            params=params,
        )

    def post(
        self,
        endpoint: str,
        payload: dict | None = None,
        timeout: float | None = None,
    ):

        return self._request(
            method="POST",
            endpoint=endpoint,
            payload=payload,
            timeout=timeout,
        )

    def get_monitoring_summary(self):

        return self.get("/api/v1/monitoring/summary")

    def get_daily_trends(self, days: int = 7):

        return self.get(
            "/api/v1/monitoring/trends",
            params={"days": days},
        )

    def get_agent_usage(self):

        return self.get("/api/v1/monitoring/agents")

    def get_model_usage(self):

        return self.get("/api/v1/monitoring/models")

    def scan_prompt(self, agent_id: str, prompt: str):

        return self.post(
            "/api/v1/security/scan",
            payload={
                "agent_id": agent_id,
                "prompt": prompt,
            },
        )

    def gateway_chat(self, agent_id: str, prompt: str):

        return self.post(
            "/api/v1/gateway/chat",
            payload={
                "agent_id": agent_id,
                "prompt": prompt,
            },
            timeout=GATEWAY_TIMEOUT,
        )

    def evaluate_policy(
        self,
        agent_id: str,
        tool_name: str,
        action: str,
    ):

        return self.post(
            "/api/v1/policy/evaluate",
            payload={
                "agent_id": agent_id,
                "tool_name": tool_name,
                "action": action,
            },
        )

    def get_redteam_dataset(self):

        return self.get("/api/v1/redteam/dataset")

    def run_redteam_evaluation(self):

        return self.post("/api/v1/redteam/run")

    def get_audit_events(
        self,
        agent_id: str | None = None,
        status: str | None = None,
        input_action: str | None = None,
        output_action: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ):

        params = {
            "limit": limit,
            "offset": offset,
        }

        optional_filters = {
            "agent_id": agent_id,
            "status": status,
            "input_action": input_action,
            "output_action": output_action,
        }

        params.update(
            {key: value for key, value in optional_filters.items() if value is not None}
        )

        return self.get(
            "/api/v1/audit/events",
            params=params,
        )

    def get_request_audit_events(
        self,
        request_id: str,
        limit: int = 20,
        offset: int = 0,
    ):

        return self.get(
            f"/api/v1/audit/requests/{request_id}",
            params={
                "limit": limit,
                "offset": offset,
            },
        )
