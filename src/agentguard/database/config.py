import os
from functools import lru_cache
from typing import Literal

import certifi
from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr, model_validator
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError

load_dotenv()


class DatabaseConfig(BaseModel):
    """Database configuration for AgentGaurd."""

    app_env: Literal["local", "cloud"] = "local"

    # Local database configuration.
    host: str = Field(default="localhost", min_length=1)
    port: int = Field(default=5432, ge=1, le=65535)
    database: str = Field(default="agentguard_db", min_length=1)
    username: str = Field(default="agentguard_app", min_length=1)
    password: SecretStr | None = Field(default=None, min_length=1)

    # Cloud database configuration.
    cloud_database_url: SecretStr | None = Field(
        default=None,
        min_length=1,
    )

    schema_name: str = Field(
        default="agentguard_audit",
        pattern=r"^[a-z_][a-z0-9_]*$",
        max_length=63,
    )

    pool_size: int = Field(default=3, ge=1)
    max_overflow: int = Field(default=2, ge=0)
    pool_timeout: int = Field(default=30, gt=0)
    pool_recycle: int = Field(default=1800, gt=0)
    connect_timeout: int = Field(default=5, gt=0)

    echo: bool = False

    @model_validator(mode="after")
    def validate_database_configuration(self):
        """Validate configuration for the selected environment."""

        if self.app_env == "local":
            if self.password is None:
                raise ValueError("DB_PASSWORD is required in local mode")

            return self

        if self.cloud_database_url is None:
            raise ValueError("DATABASE_URL is required in cloud mode")

        url = self._parse_cloud_url()

        if url.drivername not in (
            "postgres",
            "postgresql",
            "postgresql+psycopg",
        ):
            raise ValueError("Cloud database must use PostgreSQL")

        if not all(
            (
                url.host,
                url.database,
                url.username,
                url.password,
            )
        ):
            raise ValueError("Cloud database URL is incomplete")

        if not url.host.endswith(".neon.tech"):
            raise ValueError("Cloud database must use a Neon hostname")

        if "-pooler" in url.host:
            raise ValueError("Cloud database requires a direct connection")

        # Restrict the URL to expected Neon connection parameters.
        allowed_query_parameters = {
            "sslmode",
            "sslrootcert",
            "channel_binding",
            "gssencmode",
        }

        if set(url.query) - allowed_query_parameters:
            raise ValueError("Unsupported cloud database URL parameters")

        # Keep identity fields consistent with the cloud URL.
        self.host = url.host
        self.port = url.port or 5432
        self.database = url.database
        self.username = url.username

        return self

    def _parse_cloud_url(self) -> URL:
        """Parse the cloud URL without exposing credentials."""

        if self.cloud_database_url is None:
            raise ValueError("Cloud database URL is missing")

        try:
            return make_url(self.cloud_database_url.get_secret_value())

        except (ArgumentError, ValueError):
            raise ValueError("Invalid cloud database URL") from None

    @property
    def database_url(self) -> URL:
        """Construct the SQLAlchemy database URL."""

        if self.app_env == "cloud":
            url = self._parse_cloud_url()

            return url.set(drivername="postgresql+psycopg").update_query_dict(
                {
                    "sslmode": "verify-full",
                    "sslrootcert": certifi.where(),
                    "gssencmode": "disable",
                }
            )

        if self.password is None:
            raise ValueError("Local database password is missing")

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.username,
            password=self.password.get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.database,
        )


@lru_cache(maxsize=1)
def get_database_config() -> DatabaseConfig:
    """Load and cache database configuration."""

    app_env = os.getenv("APP_ENV", "local")

    return DatabaseConfig(
        app_env=app_env,
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "agentguard_db"),
        username=os.getenv("DB_USER", "agentguard_app"),
        password=(os.getenv("DB_PASSWORD") or None if app_env == "local" else None),
        cloud_database_url=(
            os.getenv("DATABASE_URL") or None if app_env == "cloud" else None
        ),
        schema_name=os.getenv(
            "DB_SCHEMA",
            "agentguard_audit",
        ),
        pool_size=os.getenv("DB_POOL_SIZE", "3"),
        max_overflow=os.getenv("DB_MAX_OVERFLOW", "2"),
        pool_timeout=os.getenv("DB_POOL_TIMEOUT", "30"),
        pool_recycle=os.getenv("DB_POOL_RECYCLE", "1800"),
        connect_timeout=os.getenv("DB_CONNECT_TIMEOUT", "5"),
        echo=os.getenv("DB_ECHO", "false"),
    )
