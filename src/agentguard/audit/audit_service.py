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
            raise AuditValidationError("Invalid audit event metadata")

        if event_data.model is not None:
            configured_model = get_llm_config().model

            if event_data.model != configured_model:
                logger.error(
                    "Audit model validation failed; "
                    "request_id=%s; reason=model_mismatch",
                    event_data.request_id,
                )

                raise AuditValidationError("Unapproved audit model identifier")

    def record_event(
        self,
        event_data: AuditEventCreate,
    ) -> UUID:
        """Validate and permanently persist an audit event."""

        self._validate_metadata(event_data)

        stage = "session_factory"

        try:
            session_factory = self._session_factory or get_session_factory()

            stage = "session_creation"

            with session_factory() as session:
                try:
                    stage = "repository_initialization"
                    repository = AuditRepository(session)

                    stage = "event_construction"
                    event = AuditEvent(**event_data.model_dump(mode="python"))

                    stage = "insert_and_flush"
                    saved_event = repository.create_event(event)

                    stage = "event_id_retrieval"
                    event_id = saved_event.event_id

                    stage = "commit"
                    session.commit()

                    stage = "session_close"

                except Exception:
                    try:
                        session.rollback()
                    except Exception as rollback_exc:
                        logger.error(
                            "Audit rollback failed; request_id=%s; exception_type=%s",
                            event_data.request_id,
                            type(rollback_exc).__name__,
                        )
                    raise

            return event_id

        except Exception as exc:
            original = getattr(exc, "orig", exc)

            sqlstate = getattr(original, "sqlstate", None)

            logger.error(
                "Audit persistence failed; "
                "request_id=%s; "
                "stage=%s; "
                "exception_type=%s; "
                "original_exception_type=%s; "
                "sqlstate=%s",
                event_data.request_id,
                stage,
                type(exc).__name__,
                type(original).__name__,
                sqlstate,
            )

            raise AuditPersistenceError("Unable to persist audit event") from None
