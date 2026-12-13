from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from agentguard.audit.models import AuditEvent
from agentguard.database.base import Base
from agentguard.database.config import get_database_config


# Alembic configuration
config = context.config

# Configure logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Register ORM metadata
target_metadata = Base.metadata

# Load database configuration
db_config = get_database_config()

# Schema defined by our ORM model
AUDIT_SCHEMA = AuditEvent.__table__.schema

if db_config.schema_name != AUDIT_SCHEMA:
    raise RuntimeError(
        "Configured database schema does not match "
        "the audit ORM schema"
    )


def include_name(name, type_, parent_names):
    """Restrict migration discovery to AgentGaurd schema."""

    if type_ == "schema":
        return name == AUDIT_SCHEMA

    if type_ == "table":
        qualified_name = parent_names.get(
            "schema_qualified_table_name"
        )

        return qualified_name in target_metadata.tables

    return True


def run_migrations_offline() -> None:
    """Generate migration SQL without connecting to PostgreSQL."""

    context.configure(
        url=db_config.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
        include_name=include_name,
        version_table_schema=AUDIT_SCHEMA,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Execute migrations against PostgreSQL."""

    connectable = create_engine(
        db_config.database_url,
        poolclass=pool.NullPool,
        echo=False,
        hide_parameters=True,
        connect_args={
            "connect_timeout": db_config.connect_timeout,
            "application_name": "agentguard-alembic",
            "options": "-c search_path=public",
        },
    )

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                include_name=include_name,
                version_table_schema=AUDIT_SCHEMA,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()