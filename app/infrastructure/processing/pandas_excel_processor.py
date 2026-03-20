from __future__ import annotations

import logging
import unicodedata
from io import BytesIO

import pandas as pd

from app.core.exceptions import FileValidationError, InvalidInputError
from app.domain.models.sales import SaleRecord

logger = logging.getLogger(__name__)


class PandasExcelProcessor:
    REQUIRED_COLUMNS = {
        "fecha": "date",
        "region": "region",
        "tienda": "store",
        "canal": "channel",
        "categoria": "category",
        "producto": "product",
        "ventas": "sales",
        "unidades": "units",
        "costo": "cost",
        "cliente_tipo": "customer_type",
        "campana": "campaign",
        "descuento": "discount",
        "stock_disponible": "stock_available",
        "mes": "month",
        "margen": "margin",
    }
    TEXT_COLUMNS = ["region", "store", "channel", "category", "product", "customer_type", "campaign", "month"]
    NUMERIC_COLUMNS = ["sales", "units", "cost", "discount", "stock_available", "margin"]
    OPTIONAL_FILL_DEFAULTS = {
        "units": 0.0,
        "discount": 0.0,
        "stock_available": 0.0,
        "customer_type": "Sin especificar",
        "campaign": "Sin campana",
    }

    def extract_sales_records(self, file_bytes: bytes, filename: str) -> list[SaleRecord]:
        if not filename.lower().endswith((".xlsx", ".xls")):
            raise InvalidInputError("El archivo debe estar en formato Excel (.xlsx o .xls).")

        try:
            dataframe = pd.read_excel(BytesIO(file_bytes))
        except Exception as exc:
            logger.exception("Failed to read Excel file")
            raise FileValidationError("No se pudo leer el archivo Excel.", detail=str(exc)) from exc

        if dataframe.empty:
            raise FileValidationError("El archivo Excel no contiene datos.")

        dataframe = dataframe.dropna(how="all")
        normalized_columns = {column: self._normalize_column_name(column) for column in dataframe.columns}
        dataframe = dataframe.rename(columns=normalized_columns)

        missing_columns = [column for column in self.REQUIRED_COLUMNS if column not in dataframe.columns]
        if missing_columns:
            missing_list = ", ".join(sorted(missing_columns))
            raise FileValidationError(f"Faltan columnas obligatorias en el archivo: {missing_list}.")

        dataframe = dataframe[list(self.REQUIRED_COLUMNS.keys())].rename(columns=self.REQUIRED_COLUMNS)
        dataframe["date"] = pd.to_datetime(dataframe["date"], errors="coerce")

        for column in self.TEXT_COLUMNS:
            dataframe[column] = dataframe[column].fillna("").astype(str).str.strip()

        for column in self.NUMERIC_COLUMNS:
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce")

        for column, default_value in self.OPTIONAL_FILL_DEFAULTS.items():
            dataframe[column] = dataframe[column].fillna(default_value)

        invalid_critical_columns: list[str] = []
        critical_columns = ["date", "region", "store", "channel", "category", "product", "sales", "cost", "month", "margin"]
        for column in critical_columns:
            if dataframe[column].isnull().any() or (dataframe[column].astype(str).str.len() == 0).any():
                invalid_critical_columns.append(column)

        if invalid_critical_columns:
            invalid_list = ", ".join(invalid_critical_columns)
            raise FileValidationError(
                f"El archivo contiene valores nulos o invalidos en columnas criticas: {invalid_list}."
            )

        records = [
            SaleRecord(
                date=row.date.to_pydatetime(),
                region=row.region,
                store=row.store,
                channel=row.channel,
                category=row.category,
                product=row.product,
                sales=float(row.sales),
                units=float(row.units),
                cost=float(row.cost),
                customer_type=row.customer_type,
                campaign=row.campaign,
                discount=float(row.discount),
                stock_available=float(row.stock_available),
                month=row.month,
                margin=float(row.margin),
            )
            for row in dataframe.itertuples(index=False)
        ]
        if not records:
            raise FileValidationError("No se pudieron construir registros de ventas validos.")
        return records

    def _normalize_column_name(self, column_name: object) -> str:
        normalized = unicodedata.normalize("NFKD", str(column_name)).encode("ascii", "ignore").decode("ascii")
        normalized = normalized.strip().lower().replace(" ", "_")
        return normalized
