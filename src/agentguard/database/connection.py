from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from agentguard.database.config import get_database_config


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create and cache the SQLAlchemy database engine."""

    config = get_database_config()

    return create_engine(
        url=config.database_url,
        pool_size=config.pool_size,
        max_overflow=config.max_overflow,
        pool_timeout=config.pool_timeout,
        pool_recycle=config.pool_recycle,
        pool_pre_ping=True,
        echo=config.echo,
        hide_parameters=True,
        connect_args={
            "connect_timeout": config.connect_timeout,
            "application_name": "agentguard",
        },
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Create and cache the database session factory."""

    return sessionmaker(
        bind=get_engine(),
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


def get_db() -> Generator[Session, None, None]:
    """Provide a database session for FastAPI dependencies."""

    session = get_session_factory()()

    try:
        yield session

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def check_database_connection() -> bool:
    """Verify PostgreSQL database connectivity."""

    try:
        with get_engine().connect() as connection:
            result = connection.execute(text("SELECT 1"))

            return result.scalar_one() == 1

    except SQLAlchemyError:
        return False
