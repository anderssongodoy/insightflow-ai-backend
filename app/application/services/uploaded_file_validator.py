from __future__ import annotations

from app.core.exceptions import FileTooLargeError, InvalidFileTypeError, InvalidInputError


class UploadedFileValidator:
    ALLOWED_EXTENSIONS = (".xlsx", ".xls")

    def __init__(self, max_file_size_bytes: int) -> None:
        self._max_file_size_bytes = max_file_size_bytes

    def validate(self, filename: str | None, file_bytes: bytes) -> None:
        if not filename:
            raise InvalidInputError("Debe enviar un archivo.")
        if not file_bytes:
            raise InvalidInputError("El archivo enviado esta vacio.")
        if len(file_bytes) > self._max_file_size_bytes:
            raise FileTooLargeError()
        if not filename.lower().endswith(self.ALLOWED_EXTENSIONS):
            raise InvalidFileTypeError()
