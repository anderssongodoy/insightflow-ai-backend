from __future__ import annotations

import unicodedata

import pandas as pd

from app.core.exceptions import InvalidSchemaError


class SalesExcelSchemaValidator:
    REQUIRED_COLUMNS = [
        "fecha",
        "region",
        "tienda",
        "canal",
        "categoria",
        "producto",
        "ventas",
        "unidades",
        "costo",
        "cliente_tipo",
        "campana",
        "descuento",
        "stock_disponible",
        "mes",
        "margen",
    ]

    def validate(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        normalized_columns = {column: self._normalize_column_name(column) for column in dataframe.columns}
        normalized_dataframe = dataframe.rename(columns=normalized_columns)
        missing_columns = [column for column in self.REQUIRED_COLUMNS if column not in normalized_dataframe.columns]
        if missing_columns:
            raise InvalidSchemaError(detail=", ".join(missing_columns))
        return normalized_dataframe

    def _normalize_column_name(self, column_name: object) -> str:
        normalized = unicodedata.normalize("NFKD", str(column_name)).encode("ascii", "ignore").decode("ascii")
        return normalized.strip().lower().replace(" ", "_")
