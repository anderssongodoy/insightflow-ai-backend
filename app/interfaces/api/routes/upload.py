from fastapi import APIRouter, Depends, File, UploadFile

from app.application.use_cases import ProcessSalesUploadUseCase
from app.core.exceptions import InvalidInputError
from app.core.responses import success_response
from app.interfaces.api.dependencies import get_process_sales_upload_use_case

router = APIRouter(tags=["analysis"])


@router.post("/upload")
async def upload_sales_file(
    file: UploadFile = File(...),
    process_sales_upload_use_case: ProcessSalesUploadUseCase = Depends(get_process_sales_upload_use_case),
) -> dict[str, object]:
    if not file.filename:
        raise InvalidInputError("Debe enviar un archivo Excel valido.")

    file_bytes = await file.read()
    if not file_bytes:
        raise InvalidInputError("El archivo enviado esta vacio.")

    result = process_sales_upload_use_case.execute(file_bytes=file_bytes, filename=file.filename or "")
    return success_response(data=result.to_dict(), message="Procesamiento exitoso")
