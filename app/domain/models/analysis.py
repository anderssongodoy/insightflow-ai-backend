from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass(frozen=True)
class MonthlyGrowthPoint:
    month: str
    sales: float
    growth_rate: float | None


@dataclass(frozen=True)
class StockAlert:
    product: str
    region: str
    store: str
    stock_available: float


@dataclass(frozen=True)
class DiscountImpactPoint:
    discount_range: str
    total_sales: float
    average_margin: float


@dataclass(frozen=True)
class SalesMetrics:
    total_sales: float
    sales_by_region: dict[str, float]
    sales_by_category: dict[str, float]
    sales_by_channel: dict[str, float]
    total_margin: float
    margin_by_category: dict[str, float]
    monthly_growth: list[MonthlyGrowthPoint]
    low_stock_products: list[StockAlert]
    discount_impact: list[DiscountImpactPoint]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class AIInsights:
    summary: str
    key_insights: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class AnalysisResult:
    metrics: SalesMetrics
    insights: AIInsights

    def to_dict(self) -> dict[str, object]:
        return {
            "metrics": self.metrics.to_dict(),
            "insights": self.insights.to_dict(),
        }


@dataclass(frozen=True)
class AnalysisRecord:
    id: int | None
    filename: str
    created_at: datetime
    result: AnalysisResult
