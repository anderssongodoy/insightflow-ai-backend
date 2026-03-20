from __future__ import annotations

from app.core.exceptions import InvalidFileTypeError, InvalidInputError


class UploadedFileValidator:
    ALLOWED_EXTENSIONS = (".xlsx", ".xls")

    def validate(self, filename: str | None, file_bytes: bytes) -> None:
        if not filename:
            raise InvalidInputError("Debe enviar un archivo.")
        if not file_bytes:
            raise InvalidInputError("El archivo enviado esta vacio.")
        if not filename.lower().endswith(self.ALLOWED_EXTENSIONS):
            raise InvalidFileTypeError()
