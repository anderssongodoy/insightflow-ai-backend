from __future__ import annotations

from typing import Protocol

from app.domain.models import AnalysisRecord, AnalysisResult


class AnalysisRepositoryPort(Protocol):
    def save(self, filename: str, result: AnalysisResult) -> AnalysisRecord:
        ...
