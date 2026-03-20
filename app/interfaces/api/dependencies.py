from __future__ import annotations

from functools import lru_cache

from app.application.services import UploadedFileValidator
from app.application.use_cases import CheckHealthUseCase, ProcessSalesUploadUseCase
from app.core.config import Settings, get_settings
from app.domain.services import RetailMetricsCalculator
from app.infrastructure.ai import OpenAIInsightService
from app.infrastructure.persistence.database import create_session_factory
from app.infrastructure.persistence.repositories import (
    SqlAlchemyAnalysisRepository,
    SqlAlchemyHealthRepository,
)
from app.infrastructure.processing import PandasExcelProcessor


@lru_cache
def get_app_settings() -> Settings:
    return get_settings()


@lru_cache
def get_session_factory():
    return create_session_factory(get_app_settings())


@lru_cache
def get_excel_processor() -> PandasExcelProcessor:
    return PandasExcelProcessor()


@lru_cache
def get_uploaded_file_validator() -> UploadedFileValidator:
    return UploadedFileValidator()


@lru_cache
def get_metrics_calculator() -> RetailMetricsCalculator:
    return RetailMetricsCalculator()


@lru_cache
def get_insight_generator() -> OpenAIInsightService:
    return OpenAIInsightService(settings=get_app_settings())


@lru_cache
def get_analysis_repository() -> SqlAlchemyAnalysisRepository:
    return SqlAlchemyAnalysisRepository(session_factory=get_session_factory())


@lru_cache
def get_health_repository() -> SqlAlchemyHealthRepository:
    return SqlAlchemyHealthRepository(session_factory=get_session_factory())


def get_process_sales_upload_use_case() -> ProcessSalesUploadUseCase:
    return ProcessSalesUploadUseCase(
        uploaded_file_validator=get_uploaded_file_validator(),
        excel_processor=get_excel_processor(),
        metrics_calculator=get_metrics_calculator(),
        insight_generator=get_insight_generator(),
        analysis_repository=get_analysis_repository(),
    )


def get_check_health_use_case() -> CheckHealthUseCase:
    return CheckHealthUseCase(health_repository=get_health_repository())
