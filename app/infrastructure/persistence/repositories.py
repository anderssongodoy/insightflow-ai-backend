from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.exceptions import DatabaseError
from app.domain.models import AnalysisRecord, AnalysisResult
from app.infrastructure.persistence.models import AnalysisRunOrm


class SqlAlchemyAnalysisRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save(self, filename: str, result: AnalysisResult) -> AnalysisRecord:
        try:
            with self._new_session() as session:
                entity = AnalysisRunOrm(filename=filename, result_payload=result.to_dict())
                session.add(entity)
                session.commit()
                session.refresh(entity)
                return AnalysisRecord(
                    id=entity.id,
                    filename=entity.filename,
                    created_at=entity.created_at if entity.created_at else datetime.utcnow(),
                    result=result,
                )
        except SQLAlchemyError as exc:
            raise DatabaseError(detail=str(exc)) from exc

    @contextmanager
    def _new_session(self):
        session = self._session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


class SqlAlchemyHealthRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def is_healthy(self) -> bool:
        try:
            with self._session_factory() as session:
                session.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            return False
