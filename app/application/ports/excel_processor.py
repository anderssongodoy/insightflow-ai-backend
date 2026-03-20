from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.models.sales import SaleRecord


class ExcelProcessorPort(ABC):
    @abstractmethod
    def extract_sales_records(self, file_bytes: bytes, filename: str) -> list[SaleRecord]:
        raise NotImplementedError
