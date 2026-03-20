from __future__ import annotations

from typing import Protocol

from app.domain.models.sales import SaleRecord


class ExcelProcessorPort(Protocol):
    def extract_sales_records(self, file_bytes: bytes, filename: str) -> list[SaleRecord]:
        ...
