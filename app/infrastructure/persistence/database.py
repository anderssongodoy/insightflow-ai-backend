from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import Settings


class Base(DeclarativeBase):
    pass


def create_session_factory(settings: Settings) -> sessionmaker[Session]:
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    return sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


def init_database(session_factory: sessionmaker[Session]) -> None:
    import app.infrastructure.persistence.models  # noqa: F401

    engine = session_factory.kw["bind"]
    Base.metadata.create_all(bind=engine)
