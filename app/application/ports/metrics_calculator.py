from __future__ import annotations

from typing import Protocol

from app.domain.models import SalesMetrics
from app.domain.models.sales import SaleRecord


class MetricsCalculatorPort(Protocol):
    def calculate(self, records: list[SaleRecord]) -> SalesMetrics:
        ...
