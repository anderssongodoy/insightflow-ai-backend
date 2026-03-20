from __future__ import annotations

from abc import ABC, abstractmethod


class HealthRepositoryPort(ABC):
    @abstractmethod
    def is_healthy(self) -> bool:
        raise NotImplementedError
