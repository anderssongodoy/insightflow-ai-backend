"""Domain models."""

from app.domain.models.analysis import (
    AIInsights,
    AnalysisRecord,
    AnalysisResult,
    DiscountImpactPoint,
    MonthlyGrowthPoint,
    SalesMetrics,
    StockAlert,
)
from app.domain.models.health import HealthStatus
from app.domain.models.sales import SaleRecord

__all__ = [
    "AIInsights",
    "AnalysisRecord",
    "AnalysisResult",
    "DiscountImpactPoint",
    "HealthStatus",
    "MonthlyGrowthPoint",
    "SaleRecord",
    "SalesMetrics",
    "StockAlert",
]
