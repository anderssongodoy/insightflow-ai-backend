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

    def to_filterable_dict(self) -> dict[str, object]:
        return {
            "fecha": self.date.strftime("%Y-%m-%d"),
            "region": self.region,
            "tienda": self.store,
            "canal": self.channel,
            "categoria": self.category,
            "producto": self.product,
            "ventas": self.sales,
            "unidades": self.units,
            "costo": self.cost,
            "cliente_tipo": self.customer_type,
            "campaña": self.campaign,
            "descuento": self.discount,
            "stock_disponible": self.stock_available,
            "mes": self.month,
            "margen": self.margin,
        }
