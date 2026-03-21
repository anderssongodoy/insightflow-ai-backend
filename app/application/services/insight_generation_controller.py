from __future__ import annotations

import hashlib
import json
from threading import Lock
from time import monotonic

from app.application.ports import InsightGeneratorPort
from app.domain.models import AIInsights, SalesMetrics


class InsightGenerationController:
    def __init__(self, insight_generator: InsightGeneratorPort, cache_ttl_seconds: int) -> None:
        self._insight_generator = insight_generator
        self._cache_ttl_seconds = cache_ttl_seconds
        self._cache: dict[str, tuple[float, AIInsights]] = {}
        self._lock = Lock()

    def generate(self, metrics: SalesMetrics) -> AIInsights:
        cache_key = self._build_cache_key(metrics)
        current_time = monotonic()

        with self._lock:
            cached_entry = self._cache.get(cache_key)
            if cached_entry and current_time - cached_entry[0] < self._cache_ttl_seconds:
                return cached_entry[1]
            if cached_entry:
                self._cache.pop(cache_key, None)

        insights = self._insight_generator.generate(metrics=metrics)

        with self._lock:
            self._cache[cache_key] = (current_time, insights)
        return insights

    def _build_cache_key(self, metrics: SalesMetrics) -> str:
        serialized_metrics = json.dumps(metrics.to_dict(), ensure_ascii=True, sort_keys=True)
        return hashlib.sha256(serialized_metrics.encode("utf-8")).hexdigest()
