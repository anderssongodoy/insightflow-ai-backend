from __future__ import annotations

from functools import lru_cache

from fastapi import Request

from app.application.services import InsightGenerationController, UploadRateLimiter, UploadedFileValidator
from app.application.use_cases import CheckHealthUseCase, ProcessSalesUploadUseCase
from app.core.config import Settings, get_settings
from app.domain.services import RetailMetricsCalculator
from app.infrastructure.ai import OpenAIInsightService
from app.infrastructure.persistence.database import create_session_factory
from app.infrastructure.persistence.repositories import (
    SqlAlchemyAnalysisRepository,
    SqlAlchemyHealthRepository,
)
from app.infrastructure.processing import DataFrameRowLimitValidator, PandasExcelProcessor


@lru_cache
def get_app_settings() -> Settings:
    return get_settings()


@lru_cache
def get_session_factory():
    return create_session_factory(get_app_settings())


@lru_cache
def get_excel_processor() -> PandasExcelProcessor:
    return PandasExcelProcessor(
        row_limit_validator=DataFrameRowLimitValidator(max_rows=get_app_settings().max_upload_rows)
    )


@lru_cache
def get_uploaded_file_validator() -> UploadedFileValidator:
    return UploadedFileValidator(max_file_size_bytes=get_app_settings().max_upload_file_size_bytes)


@lru_cache
def get_upload_rate_limiter() -> UploadRateLimiter:
    settings = get_app_settings()
    return UploadRateLimiter(
        max_requests=settings.upload_rate_limit,
        window_seconds=settings.upload_rate_window_seconds,
    )


@lru_cache
def get_metrics_calculator() -> RetailMetricsCalculator:
    return RetailMetricsCalculator()


@lru_cache
def get_insight_generator() -> InsightGenerationController:
    return InsightGenerationController(
        insight_generator=OpenAIInsightService(settings=get_app_settings()),
        cache_ttl_seconds=get_app_settings().openai_insights_cache_ttl_seconds,
    )


@lru_cache
def get_analysis_repository() -> SqlAlchemyAnalysisRepository:
    return SqlAlchemyAnalysisRepository(session_factory=get_session_factory())


@lru_cache
def get_health_repository() -> SqlAlchemyHealthRepository:
    return SqlAlchemyHealthRepository(session_factory=get_session_factory())


def get_process_sales_upload_use_case() -> ProcessSalesUploadUseCase:
    return ProcessSalesUploadUseCase(
        upload_rate_limiter=get_upload_rate_limiter(),
        uploaded_file_validator=get_uploaded_file_validator(),
        excel_processor=get_excel_processor(),
        metrics_calculator=get_metrics_calculator(),
        insight_generator=get_insight_generator(),
        analysis_repository=get_analysis_repository(),
    )


def get_check_health_use_case() -> CheckHealthUseCase:
    return CheckHealthUseCase(health_repository=get_health_repository())


def get_client_ip(request: Request) -> str:
    if request.client is None or not request.client.host:
        return "unknown"
    return request.client.host
