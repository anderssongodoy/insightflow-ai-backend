from __future__ import annotations

import pandas as pd

from app.core.exceptions import TooManyRowsError


class DataFrameRowLimitValidator:
    def __init__(self, max_rows: int) -> None:
        self._max_rows = max_rows

    def validate(self, dataframe: pd.DataFrame) -> None:
        if len(dataframe.index) > self._max_rows:
            raise TooManyRowsError()
