from __future__ import annotations

from collections import defaultdict

from app.core.exceptions import FileValidationError
from app.domain.models import DiscountImpactPoint, MonthlyGrowthPoint, SalesMetrics, StockAlert
from app.domain.models.sales import SaleRecord


class RetailMetricsCalculator:
    LOW_STOCK_THRESHOLD = 10

    def calculate(self, records: list[SaleRecord]) -> SalesMetrics:
        if not records:
            raise FileValidationError("No existen registros de ventas validos para procesar.")

        total_sales = round(sum(record.sales for record in records), 2)
        total_margin = round(sum(record.margin for record in records), 2)

        sales_by_region = self._aggregate(records, key_getter=lambda record: record.region, value_getter=lambda record: record.sales)
        sales_by_category = self._aggregate(records, key_getter=lambda record: record.category, value_getter=lambda record: record.sales)
        sales_by_channel = self._aggregate(records, key_getter=lambda record: record.channel, value_getter=lambda record: record.sales)
        margin_by_category = self._aggregate(records, key_getter=lambda record: record.category, value_getter=lambda record: record.margin)

        monthly_growth = self._build_monthly_growth(records)
        low_stock_products = self._build_low_stock_alerts(records)
        discount_impact = self._build_discount_impact(records)

        return SalesMetrics(
            total_sales=total_sales,
            sales_by_region=sales_by_region,
            sales_by_category=sales_by_category,
            sales_by_channel=sales_by_channel,
            total_margin=total_margin,
            margin_by_category=margin_by_category,
            monthly_growth=monthly_growth,
            low_stock_products=low_stock_products,
            discount_impact=discount_impact,
        )

    def _aggregate(self, records: list[SaleRecord], key_getter, value_getter) -> dict[str, float]:
        values: dict[str, float] = defaultdict(float)
        for record in records:
            values[key_getter(record)] += float(value_getter(record))
        return {key: round(value, 2) for key, value in sorted(values.items(), key=lambda item: item[1], reverse=True)}

    def _build_monthly_growth(self, records: list[SaleRecord]) -> list[MonthlyGrowthPoint]:
        monthly_sales: dict[str, float] = defaultdict(float)
        for record in records:
            month_key = record.date.strftime("%Y-%m")
            monthly_sales[month_key] += record.sales

        sorted_months = sorted(monthly_sales.items())
        growth_points: list[MonthlyGrowthPoint] = []
        previous_sales: float | None = None
        for month, sales in sorted_months:
            growth_rate = None
            if previous_sales not in (None, 0):
                growth_rate = round(((sales - previous_sales) / previous_sales) * 100, 2)
            growth_points.append(
                MonthlyGrowthPoint(month=month, sales=round(sales, 2), growth_rate=growth_rate)
            )
            previous_sales = sales
        return growth_points

    def _build_low_stock_alerts(self, records: list[SaleRecord]) -> list[StockAlert]:
        product_stock: dict[tuple[str, str, str], float] = {}
        for record in records:
            key = (record.product, record.region, record.store)
            current_value = product_stock.get(key)
            if current_value is None or record.stock_available < current_value:
                product_stock[key] = record.stock_available

        alerts = [
            StockAlert(
                product=product,
                region=region,
                store=store,
                stock_available=round(stock, 2),
            )
            for (product, region, store), stock in product_stock.items()
            if stock <= self.LOW_STOCK_THRESHOLD
        ]
        return sorted(alerts, key=lambda alert: (alert.stock_available, alert.product))[:10]

    def _build_discount_impact(self, records: list[SaleRecord]) -> list[DiscountImpactPoint]:
        bucket_labels = {
            "0%": lambda value: value == 0,
            "0-10%": lambda value: 0 < value <= 10,
            "10-20%": lambda value: 10 < value <= 20,
            "20%+": lambda value: value > 20,
        }
        bucket_sales: dict[str, float] = defaultdict(float)
        bucket_margin_totals: dict[str, float] = defaultdict(float)
        bucket_margin_counts: dict[str, int] = defaultdict(int)

        for record in records:
            bucket = next(label for label, matcher in bucket_labels.items() if matcher(record.discount))
            bucket_sales[bucket] += record.sales
            bucket_margin_totals[bucket] += record.margin
            bucket_margin_counts[bucket] += 1

        points: list[DiscountImpactPoint] = []
        for label in bucket_labels:
            if bucket_margin_counts[label] == 0:
                continue
            average_margin = bucket_margin_totals[label] / bucket_margin_counts[label]
            points.append(
                DiscountImpactPoint(
                    discount_range=label,
                    total_sales=round(bucket_sales[label], 2),
                    average_margin=round(average_margin, 2),
                )
            )
        return points
