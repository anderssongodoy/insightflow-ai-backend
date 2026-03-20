from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.models import SalesMetrics
from app.domain.models.sales import SaleRecord


class MetricsCalculatorPort(ABC):
    @abstractmethod
    def calculate(self, records: list[SaleRecord]) -> SalesMetrics:
        raise NotImplementedError
