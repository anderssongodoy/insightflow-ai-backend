from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI

from app.core.config import Settings
from app.core.exceptions import OpenAIServiceError
from app.domain.models import AIInsights, SalesMetrics

logger = logging.getLogger(__name__)


class OpenAIInsightService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(api_key=settings.openai_api_key)

    def generate(self, metrics: SalesMetrics) -> AIInsights:
        metrics_payload = json.dumps(metrics.to_dict(), ensure_ascii=True, indent=2)
        prompt = (
            "Eres un analista senior de retail. Recibiras solo metricas agregadas, nunca el dataset crudo. "
            "Tu tarea es producir analisis avanzado y util para direccion de negocio. "
            "No describas datos obvios ni enumeres rankings triviales. "
            "Explica causas plausibles, detecta patrones relevantes, identifica riesgos operativos o comerciales "
            "y propone acciones concretas priorizadas. "
            "Cuando una inferencia no sea segura, expresala como hipotesis razonable basada en las metricas."
        )

        try:
            response = self._client.responses.create(
                model=self._settings.openai_model,
                #reasoning={"effort": self._settings.openai_reasoning_effort},
                input=[
                    {"role": "developer", "content": prompt},
                    {
                        "role": "user",
                        "content": (
                            "Analiza estas metricas agregadas de ventas retail y responde en JSON valido. "
                            "El campo summary debe ser un resumen ejecutivo de maximo 120 palabras. "
                            "key_insights debe contener exactamente 3 insights no obvios, cada uno con impacto o riesgo. "
                            "recommendations debe contener exactamente 3 recomendaciones accionables y concretas. "
                            f"Metricas:\n{metrics_payload}"
                        ),
                    },
                ],
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "retail_insights",
                        "strict": True,
                        "schema": {
                            "type": "object",
                            "properties": {
                                "summary": {"type": "string", "minLength": 1},
                                "key_insights": {
                                    "type": "array",
                                    "items": {"type": "string", "minLength": 1},
                                    "minItems": 3,
                                    "maxItems": 3,
                                },
                                "recommendations": {
                                    "type": "array",
                                    "items": {"type": "string", "minLength": 1},
                                    "minItems": 3,
                                    "maxItems": 3,
                                },
                            },
                            "required": ["summary", "key_insights", "recommendations"],
                            "additionalProperties": False,
                        },
                    }
                },
            )
        except Exception as exc:
            logger.exception("OpenAI request failed")
            raise OpenAIServiceError(detail=str(exc)) from exc

        if not response.output_text:
            logger.error("OpenAI response did not include output_text")
            raise OpenAIServiceError(message="OpenAI no devolvio una respuesta estructurada.")

        try:
            payload = json.loads(response.output_text)
        except json.JSONDecodeError as exc:
            logger.exception("Failed to parse OpenAI structured response")
            raise OpenAIServiceError(message="La respuesta de OpenAI no se pudo interpretar como JSON valido.") from exc

        self._validate_payload(payload)
        return AIInsights(
            summary=payload["summary"],
            key_insights=payload["key_insights"],
            recommendations=payload["recommendations"],
        )

    def _validate_payload(self, payload: dict[str, Any]) -> None:
        if not isinstance(payload.get("summary"), str) or not payload["summary"].strip():
            raise OpenAIServiceError(message="OpenAI devolvio un summary vacio o invalido.")
        for field in ("key_insights", "recommendations"):
            values = payload.get(field)
            if not isinstance(values, list) or len(values) != 3 or not all(isinstance(item, str) and item.strip() for item in values):
                raise OpenAIServiceError(message=f"OpenAI devolvio un campo invalido: {field}.")
