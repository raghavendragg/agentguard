from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session


class UsageMonitoringService:
    """Retrieve usage metrics from existing audit events."""

    def __init__(self, session: Session):
        self.session = session

    def _fetch_one(
        self,
        query: str,
        params: dict | None = None,
    ) -> dict[str, Any]:
        """Execute a query returning a single row."""

        result = self.session.execute(
            text(query),
            params or {},
        )

        return dict(result.mappings().one())

    def _fetch_all(
        self,
        query: str,
        params: dict | None = None,
    ) -> list[dict[str, Any]]:
        """Execute a query returning multiple rows."""

        result = self.session.execute(
            text(query),
            params or {},
        )

        return [dict(row) for row in result.mappings().all()]

    def get_summary(self) -> dict[str, Any]:
        """Return overall gateway usage statistics."""

        query = """
            SELECT
                COUNT(*) AS total_requests,

                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                ) AS successful_requests,

                COUNT(*) FILTER (
                    WHERE status = 'REJECTED'
                ) AS rejected_requests,

                COUNT(*) FILTER (
                    WHERE status = 'FAILED'
                ) AS failed_requests,

                COALESCE(SUM(prompt_tokens), 0)
                    AS total_prompt_tokens,

                COALESCE(SUM(completion_tokens), 0)
                    AS total_completion_tokens,

                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens,

                COUNT(*) FILTER (
                    WHERE total_tokens IS NOT NULL
                ) AS requests_with_token_usage,

                COALESCE(
                    ROUND(AVG(llm_latency_ms)::numeric, 2),
                    0
                )::double precision AS avg_llm_latency_ms,

                COALESCE(
                    ROUND(AVG(total_latency_ms)::numeric, 2),
                    0
                )::double precision AS avg_gateway_latency_ms

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
        """

        return self._fetch_one(query)

    def get_agent_usage(self) -> list[dict[str, Any]]:
        """Return usage statistics for registered agents."""

        query = """
            SELECT
                agent_id,

                COUNT(*) AS total_requests,

                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                ) AS successful_requests,

                COUNT(*) FILTER (
                    WHERE status = 'REJECTED'
                ) AS rejected_requests,

                COUNT(*) FILTER (
                    WHERE status = 'FAILED'
                ) AS failed_requests,

                COALESCE(SUM(prompt_tokens), 0)
                    AS prompt_tokens,

                COALESCE(SUM(completion_tokens), 0)
                    AS completion_tokens,

                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens,

                COALESCE(
                    ROUND(AVG(llm_latency_ms)::numeric, 2),
                    0
                )::double precision AS avg_llm_latency_ms

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
              AND agent_id IS NOT NULL

            GROUP BY agent_id

            ORDER BY total_tokens DESC, agent_id
        """

        return self._fetch_all(query)

    def get_model_usage(self) -> list[dict[str, Any]]:
        """Return model-level usage statistics."""

        query = """
            SELECT
                model,

                COUNT(*) AS total_requests,

                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                ) AS successful_requests,

                COUNT(*) FILTER (
                    WHERE status = 'FAILED'
                ) AS failed_requests,

                COALESCE(SUM(prompt_tokens), 0)
                    AS prompt_tokens,

                COALESCE(SUM(completion_tokens), 0)
                    AS completion_tokens,

                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens,

                COALESCE(
                    ROUND(AVG(llm_latency_ms)::numeric, 2),
                    0
                )::double precision AS avg_llm_latency_ms

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
              AND model IS NOT NULL

            GROUP BY model

            ORDER BY total_tokens DESC, model
        """

        return self._fetch_all(query)

    def get_daily_trends(
        self,
        days: int = 7,
    ) -> list[dict[str, Any]]:
        """Return daily usage trends for a UTC date range."""

        if type(days) is not int or not 1 <= days <= 90:
            raise ValueError("Days must be an integer between 1 and 90")

        now = datetime.now(timezone.utc)

        start_time = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        ) - timedelta(days=days - 1)

        query = """
            SELECT
                DATE(created_at AT TIME ZONE 'UTC')
                    AS usage_date,

                COUNT(*) AS total_requests,

                COUNT(*) FILTER (
                    WHERE status = 'SUCCESS'
                ) AS successful_requests,

                COUNT(*) FILTER (
                    WHERE status = 'REJECTED'
                ) AS rejected_requests,

                COUNT(*) FILTER (
                    WHERE status = 'FAILED'
                ) AS failed_requests,

                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
              AND created_at >= :start_time
              AND created_at < :end_time

            GROUP BY DATE(created_at AT TIME ZONE 'UTC')

            ORDER BY usage_date
        """

        return self._fetch_all(
            query,
            {
                "start_time": start_time,
                "end_time": now,
            },
        )

    def get_security_summary(self) -> dict[str, Any]:
        """Return security-related gateway statistics."""

        query = """
            SELECT
                COUNT(*) FILTER (
                    WHERE input_action = 'BLOCK'
                ) AS blocked_requests,

                COUNT(*) FILTER (
                    WHERE input_action = 'FLAG'
                ) AS flagged_requests,

                COUNT(*) FILTER (
                    WHERE input_action = 'MASK'
                ) AS masked_input_requests,

                COUNT(*) FILTER (
                    WHERE output_action = 'MASK'
                ) AS masked_output_requests,

                COUNT(*) FILTER (
                    WHERE error_code = 'PROMPT_REJECTED'
                ) AS rejected_prompts,

                COUNT(*) FILTER (
                    WHERE error_code = 'UNAUTHORIZED_AGENT'
                ) AS unauthorized_agent_requests,

                COALESCE(
                    SUM(input_sensitive_entities), 0
                ) AS input_sensitive_entities,

                COALESCE(
                    SUM(output_sensitive_entities), 0
                ) AS output_sensitive_entities

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
        """

        return self._fetch_one(query)

    def get_agent_model_usage(self) -> list[dict[str, Any]]:
        """Return token consumption by agent and model."""

        query = """
            SELECT
                agent_id,
                model,

                COALESCE(SUM(prompt_tokens), 0)
                    AS prompt_tokens,

                COALESCE(SUM(completion_tokens), 0)
                    AS completion_tokens,

                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens

            FROM agentguard_audit.audit_events

            WHERE event_type = 'GATEWAY_CHAT'
              AND agent_id IS NOT NULL
              AND model IS NOT NULL

            GROUP BY agent_id, model

            ORDER BY total_tokens DESC, agent_id, model
        """

        return self._fetch_all(query)
