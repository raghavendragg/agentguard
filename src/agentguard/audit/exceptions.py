class AuditError(Exception):
    """Base exception for audit operations."""


class AuditValidationError(AuditError):
    """Audit metadata validation failed."""


class AuditPersistenceError(AuditError):
    """Audit event could not be persisted."""
