from __future__ import annotations

from typing import Protocol


class HealthRepositoryPort(Protocol):
    def is_healthy(self) -> bool:
        ...
