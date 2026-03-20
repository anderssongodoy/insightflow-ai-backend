from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.models import AIInsights, SalesMetrics


class InsightGeneratorPort(ABC):
    @abstractmethod
    def generate(self, metrics: SalesMetrics) -> AIInsights:
        raise NotImplementedError
