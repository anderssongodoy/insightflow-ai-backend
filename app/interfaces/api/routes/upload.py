from fastapi import APIRouter, Depends, File, UploadFile

from app.application.use_cases import ProcessSalesUploadUseCase
from app.core.responses import success_response
from app.interfaces.api.dependencies import get_client_ip, get_process_sales_upload_use_case

router = APIRouter(tags=["analysis"])


@router.post("/upload")
async def upload_sales_file(
    file: UploadFile = File(...),
    client_ip: str = Depends(get_client_ip),
    process_sales_upload_use_case: ProcessSalesUploadUseCase = Depends(get_process_sales_upload_use_case),
) -> dict[str, object]:
    file_bytes = await file.read()
    result = process_sales_upload_use_case.execute(
        file_bytes=file_bytes,
        filename=file.filename or "",
        client_ip=client_ip,
    )
    return success_response(data=result.to_dict(), message="Procesamiento exitoso")
