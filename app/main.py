from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import configure_logging


configure_logging()
settings = get_settings()

app = FastAPI(title=settings.app_name)


@app.get("/health")
async def health() -> dict[str, object]:
    return {"success": True, "data": {"status": "ok"}, "message": "Service available"}
