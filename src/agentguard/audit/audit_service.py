import logging
from collections.abc import Callable
from uuid import UUID

from sqlalchemy.orm import Session

from agentguard.audit.exceptions import (
    AuditPersistenceError,
    AuditValidationError,
)
from agentguard.audit.models import AuditEvent
from agentguard.audit.repository import AuditRepository
from agentguard.audit.schemas import AuditEventCreate
from agentguard.database.connection import get_session_factory
from agentguard.llm.config import get_llm_config


logger = logging.getLogger(__name__)


class AuditService:
    """Service for secure audit event persistence."""

    def __init__(
        self,
        session_factory: Callable[[], Session] | None = None,
    ):
        self._session_factory = session_factory

    @staticmethod
    def _validate_metadata(
        event_data: AuditEventCreate,
    ) -> None:
        """Restrict model metadata to trusted configuration."""

        if not isinstance(event_data, AuditEventCreate):
            raise AuditValidationError(
                "Invalid audit event metadata"
            )

        if event_data.model is not None:
            configured_model = get_llm_config().model

            if event_data.model != configured_model:
                raise AuditValidationError(
                    "Unapproved audit model identifier"
                )

    def record_event(
        self,
        event_data: AuditEventCreate,
    ) -> UUID:
        """Validate and permanently persist an audit event."""

        self._validate_metadata(event_data)

        try:
            session_factory = (
                self._session_factory
                or get_session_factory()
            )

            with session_factory() as session:
                try:
                    repository = AuditRepository(session)

                    event = AuditEvent(
                        **event_data.model_dump(mode="python")
                    )

                    saved_event = repository.create_event(
                        event
                    )

                    event_id = saved_event.event_id

                    session.commit()

                except Exception:
                    session.rollback()
                    raise

            return event_id

        except Exception:
            logger.error(
                "Audit persistence failed; request_id=%s",
                event_data.request_id,
            )

            raise AuditPersistenceError(
                "Unable to persist audit event"
            ) from None