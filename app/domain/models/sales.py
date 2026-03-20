from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SaleRecord:
    date: datetime
    region: str
    store: str
    channel: str
    category: str
    product: str
    sales: float
    units: float
    cost: float
    customer_type: str
    campaign: str
    discount: float
    stock_available: float
    month: str
    margin: float
