import os
from uuid import uuid4

import pytest
from sqlalchemy import text

from agentguard.database.config import get_database_config
from agentguard.database.connection import (
    check_database_connection,
    get_engine,
)


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_DB_INTEGRATION_TESTS") != "1",
        reason="Database integration tests are disabled",
    ),
]


def test_real_database_connection():
    """Verify actual PostgreSQL connectivity."""

    assert check_database_connection() is True


def test_database_identity():
    """Verify database, user, schema and timezone."""

    config = get_database_config()

    with get_engine().connect() as connection:
        result = connection.execute(
            text("""
                SELECT
                    current_database() AS database_name,
                    current_user AS username,
                    current_schema() AS schema_name,
                    inet_server_port() AS port,
                    current_setting('TimeZone') AS timezone
            """)
        )

        row = result.mappings().one()

        assert row["database_name"] == config.database
        assert row["username"] == config.username
        assert row["schema_name"] == config.schema_name
        assert row["port"] == config.port
        assert row["timezone"] == "UTC"


def test_database_write_permissions():
    """Verify schema creation and write permissions."""

    config = get_database_config()

    table_name = f"connection_test_{uuid4().hex}"
    qualified_table = f"{config.schema_name}.{table_name}"

    with get_engine().connect() as connection:
        transaction = connection.begin()

        try:
            connection.execute(
                text(f"""
                    CREATE TABLE {qualified_table} (
                        id INTEGER GENERATED ALWAYS
                            AS IDENTITY PRIMARY KEY,
                        message VARCHAR(100)
                    )
                """)
            )

            connection.execute(
                text(f"""
                    INSERT INTO {qualified_table} (message)
                    VALUES (:message)
                """),
                {"message": "AgentGaurd integration test"},
            )

            result = connection.execute(
                text(f"""
                    SELECT message
                    FROM {qualified_table}
                """)
            )

            assert result.scalar_one() == ("AgentGaurd integration test")

        finally:
            transaction.rollback()
