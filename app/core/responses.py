from __future__ import annotations

from app.core.exceptions import AppError


def success_response(data: dict[str, object], message: str) -> dict[str, object]:
    return {
        "success": True,
        "data": data,
        "message": message,
    }


def error_response(error: AppError) -> dict[str, object]:
    payload: dict[str, object] = {
        "success": False,
        "error": {
            "code": error.code,
            "message": error.message,
        },
    }
    if error.detail:
        payload["error"]["detail"] = error.detail
    return payload
