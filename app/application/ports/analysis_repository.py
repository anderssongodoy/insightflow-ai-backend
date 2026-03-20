from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.models import AnalysisRecord, AnalysisResult


class AnalysisRepositoryPort(ABC):
    @abstractmethod
    def save(self, filename: str, result: AnalysisResult) -> AnalysisRecord:
        raise NotImplementedError
