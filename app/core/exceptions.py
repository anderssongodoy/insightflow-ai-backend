from __future__ import annotations

from fastapi import HTTPException


class AppError(HTTPException):
    def __init__(self, code: str, message: str, status_code: int, detail: str | None = None) -> None:
        super().__init__(status_code=status_code, detail=message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.detail = detail


class InvalidFileTypeError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="INVALID_FILE_TYPE",
            message="El archivo debe ser un Excel valido (.xlsx o .xls)",
            status_code=400,
        )


class InvalidInputError(AppError):
    def __init__(self, message: str, detail: str | None = None) -> None:
        super().__init__(code="INVALID_INPUT", message=message, status_code=400, detail=detail)


class RateLimitExceededError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message="Demasiadas solicitudes, intenta mas tarde",
            status_code=429,
        )


class FileTooLargeError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="FILE_TOO_LARGE",
            message="El archivo excede el tamano permitido",
            status_code=413,
        )


class TooManyRowsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="TOO_MANY_ROWS",
            message="El archivo excede el numero maximo de filas permitido",
            status_code=422,
        )


class InvalidSchemaError(AppError):
    def __init__(self, detail: str) -> None:
        super().__init__(
            code="INVALID_SCHEMA",
            message="El archivo no contiene las columnas requeridas",
            status_code=422,
            detail=detail,
        )


class FileValidationError(AppError):
    def __init__(self, message: str, detail: str | None = None) -> None:
        super().__init__(code="FILE_VALIDATION_ERROR", message=message, status_code=422, detail=detail)


class DatabaseError(AppError):
    def __init__(self, message: str = "No se pudo completar la operacion sobre la base de datos.", detail: str | None = None) -> None:
        super().__init__(code="DATABASE_ERROR", message=message, status_code=500, detail=detail)


class OpenAIServiceError(AppError):
    def __init__(self, message: str = "La generacion de insights con OpenAI fallo.", detail: str | None = None) -> None:
        super().__init__(code="OPENAI_ERROR", message=message, status_code=500, detail=detail)
