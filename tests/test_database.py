from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from agentguard.database.config import (
    DatabaseConfig,
    get_database_config,
)
from agentguard.database.connection import (
    check_database_connection,
    get_db,
    get_engine,
    get_session_factory,
)


@pytest.fixture(autouse=True)
def clear_database_caches():
    """Isolate cached configuration between tests."""

    get_database_config.cache_clear()
    get_engine.cache_clear()
    get_session_factory.cache_clear()

    yield

    get_session_factory.cache_clear()
    get_engine.cache_clear()
    get_database_config.cache_clear()


@pytest.fixture
def database_config():
    """Provide a database configuration for unit tests."""

    return DatabaseConfig(password="test_password")


# ==========================================
# Database configuration tests
# ==========================================


def test_default_database_configuration(database_config):
    assert database_config.host == "localhost"
    assert database_config.port == 5432
    assert database_config.database == "agentguard_db"
    assert database_config.username == "agentguard_app"
    assert database_config.schema_name == "agentguard_audit"

    assert database_config.pool_size == 3
    assert database_config.max_overflow == 2
    assert database_config.echo is False


def test_invalid_database_port():
    with pytest.raises(ValidationError):
        DatabaseConfig(
            password="test_password",
            port=70000,
        )


def test_empty_database_password():
    with pytest.raises(ValidationError):
        DatabaseConfig(password="")


def test_password_masking(database_config):
    assert "test_password" not in str(database_config)
    assert "test_password" not in str(database_config.database_url)


def test_password_with_special_characters():
    password = "Test@Password#123:/"

    config = DatabaseConfig(password=password)

    assert config.database_url.password == password
    assert config.database_url.drivername == ("postgresql+psycopg")
    assert password not in str(config.database_url)


def test_invalid_schema_name():
    with pytest.raises(ValidationError):
        DatabaseConfig(
            password="test_password",
            schema_name="invalid-schema!",
        )


def test_invalid_connection_pool_size():
    with pytest.raises(ValidationError):
        DatabaseConfig(
            password="test_password",
            pool_size=0,
        )


def test_environment_configuration_loading(monkeypatch):
    monkeypatch.setenv("DB_HOST", "test-host")
    monkeypatch.setenv("DB_PORT", "5433")
    monkeypatch.setenv("DB_NAME", "test_db")
    monkeypatch.setenv("DB_USER", "test_user")
    monkeypatch.setenv("DB_PASSWORD", "test_password")
    monkeypatch.setenv("DB_SCHEMA", "test_schema")
    monkeypatch.setenv("DB_POOL_SIZE", "2")

    config = get_database_config()

    assert config.host == "test-host"
    assert config.port == 5433
    assert config.database == "test_db"
    assert config.username == "test_user"
    assert config.schema_name == "test_schema"
    assert config.pool_size == 2


def test_database_configuration_caching(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "test_password")

    config_one = get_database_config()
    config_two = get_database_config()

    assert config_one is config_two


# ==========================================
# SQLAlchemy engine tests
# ==========================================


def test_engine_configuration(database_config):
    with (
        patch(
            "agentguard.database.connection.get_database_config",
            return_value=database_config,
        ),
        patch("agentguard.database.connection.create_engine") as mock_create_engine,
    ):
        engine = get_engine()

        assert engine is mock_create_engine.return_value

        arguments = mock_create_engine.call_args.kwargs

        assert arguments["pool_size"] == 3
        assert arguments["max_overflow"] == 2
        assert arguments["pool_pre_ping"] is True
        assert arguments["hide_parameters"] is True
        assert arguments["echo"] is False

        assert arguments["connect_args"] == {
            "connect_timeout": 5,
            "application_name": "agentguard",
        }


def test_engine_caching(database_config):
    with (
        patch(
            "agentguard.database.connection.get_database_config",
            return_value=database_config,
        ),
        patch("agentguard.database.connection.create_engine") as mock_create_engine,
    ):
        engine_one = get_engine()
        engine_two = get_engine()

        assert engine_one is engine_two

        mock_create_engine.assert_called_once()


# ==========================================
# Database session tests
# ==========================================


def test_session_factory_configuration():
    with (
        patch("agentguard.database.connection.get_engine") as mock_engine,
        patch("agentguard.database.connection.sessionmaker") as mock_sessionmaker,
    ):
        factory = get_session_factory()

        assert factory is mock_sessionmaker.return_value

        mock_sessionmaker.assert_called_once_with(
            bind=mock_engine.return_value,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )


def test_successful_session_lifecycle():
    mock_session = MagicMock()

    with patch("agentguard.database.connection.get_session_factory") as mock_factory:
        mock_factory.return_value.return_value = mock_session

        generator = get_db()

        session = next(generator)

        assert session is mock_session

        with pytest.raises(StopIteration):
            next(generator)

        mock_session.close.assert_called_once()
        mock_session.rollback.assert_not_called()
        mock_session.commit.assert_not_called()


def test_session_rollback_on_failure():
    mock_session = MagicMock()

    with patch("agentguard.database.connection.get_session_factory") as mock_factory:
        mock_factory.return_value.return_value = mock_session

        generator = get_db()

        next(generator)

        with pytest.raises(RuntimeError):
            generator.throw(RuntimeError("Database operation failed"))

        mock_session.rollback.assert_called_once()
        mock_session.close.assert_called_once()


# ==========================================
# Database connectivity tests
# ==========================================


def test_successful_database_connection():
    with patch("agentguard.database.connection.get_engine") as mock_engine:
        mock_connection = (
            mock_engine.return_value.connect.return_value.__enter__.return_value
        )

        mock_connection.execute.return_value.scalar_one.return_value = 1

        assert check_database_connection() is True

        mock_connection.execute.assert_called_once()


def test_database_connection_failure():
    with patch("agentguard.database.connection.get_engine") as mock_engine:
        mock_engine.return_value.connect.side_effect = OperationalError(
            "SELECT 1",
            None,
            Exception("Database unavailable"),
        )

        assert check_database_connection() is False
