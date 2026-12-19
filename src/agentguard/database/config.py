import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy.engine import URL

load_dotenv()


class DatabaseConfig(BaseModel):
    """Database configuration for AgentGaurd."""

    host: str = Field(default="localhost", min_length=1)
    port: int = Field(default=5432, ge=1, le=65535)
    database: str = Field(default="agentguard_db", min_length=1)
    username: str = Field(default="agentguard_app", min_length=1)
    password: SecretStr = Field(min_length=1)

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

    @property
    def database_url(self) -> URL:
        """Construct the SQLAlchemy database URL."""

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

    return DatabaseConfig(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "agentguard_db"),
        username=os.getenv("DB_USER", "agentguard_app"),
        password=os.getenv("DB_PASSWORD", ""),
        schema_name=os.getenv("DB_SCHEMA", "agentguard_audit"),
        pool_size=os.getenv("DB_POOL_SIZE", "3"),
        max_overflow=os.getenv("DB_MAX_OVERFLOW", "2"),
        pool_timeout=os.getenv("DB_POOL_TIMEOUT", "30"),
        pool_recycle=os.getenv("DB_POOL_RECYCLE", "1800"),
        connect_timeout=os.getenv("DB_CONNECT_TIMEOUT", "5"),
        echo=os.getenv("DB_ECHO", "false"),
    )
