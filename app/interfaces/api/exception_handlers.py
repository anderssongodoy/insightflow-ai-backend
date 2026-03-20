from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError, InvalidInputError
from app.core.responses import error_response

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        log_method = logger.error if exc.status_code >= 500 else logger.warning
        log_method(
            "Application error raised",
            extra={"code": exc.code, "status_code": exc.status_code, "detail": exc.detail},
        )
        return JSONResponse(status_code=exc.status_code, content=error_response(exc))

    @app.exception_handler(HTTPException)
    async def handle_http_error(_: Request, exc: HTTPException) -> JSONResponse:
        logger.warning(
            "HTTP exception raised",
            extra={"status_code": exc.status_code, "detail": exc.detail},
        )
        app_error = AppError(
            code="HTTP_ERROR",
            message=str(exc.detail),
            status_code=exc.status_code,
        )
        return JSONResponse(status_code=app_error.status_code, content=error_response(app_error))

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        detail = "; ".join(
            f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}" for error in exc.errors()
        )
        app_error = InvalidInputError(message="La solicitud no es valida.", detail=detail)
        return JSONResponse(status_code=app_error.status_code, content=error_response(app_error))

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled exception", exc_info=exc)
        app_error = AppError(
            code="INTERNAL_SERVER_ERROR",
            message="Ocurrio un error interno inesperado.",
            status_code=500,
        )
        return JSONResponse(status_code=app_error.status_code, content=error_response(app_error))
