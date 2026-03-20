from __future__ import annotations

from typing import Protocol

from app.domain.models import AIInsights, SalesMetrics


class InsightGeneratorPort(Protocol):
    def generate(self, metrics: SalesMetrics) -> AIInsights:
        ...
