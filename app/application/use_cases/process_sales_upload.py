from app.application.services import UploadedFileValidator
from app.application.ports.analysis_repository import AnalysisRepositoryPort
from app.application.ports.excel_processor import ExcelProcessorPort
from app.application.ports.insight_generator import InsightGeneratorPort
from app.application.ports.metrics_calculator import MetricsCalculatorPort
from app.domain.models import AnalysisResult


class ProcessSalesUploadUseCase:
    def __init__(
        self,
        uploaded_file_validator: UploadedFileValidator,
        excel_processor: ExcelProcessorPort,
        metrics_calculator: MetricsCalculatorPort,
        insight_generator: InsightGeneratorPort,
        analysis_repository: AnalysisRepositoryPort,
    ) -> None:
        self._uploaded_file_validator = uploaded_file_validator
        self._excel_processor = excel_processor
        self._metrics_calculator = metrics_calculator
        self._insight_generator = insight_generator
        self._analysis_repository = analysis_repository

    def execute(self, file_bytes: bytes, filename: str) -> AnalysisResult:
        self._uploaded_file_validator.validate(filename=filename, file_bytes=file_bytes)
        sales_records = self._excel_processor.extract_sales_records(file_bytes=file_bytes, filename=filename)
        metrics = self._metrics_calculator.calculate(records=sales_records)
        insights = self._insight_generator.generate(metrics=metrics)
        result = AnalysisResult(metrics=metrics, insights=insights)
        self._analysis_repository.save(filename=filename, result=result)
        return result
