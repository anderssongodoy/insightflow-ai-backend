"""API routes."""

from app.interfaces.api.routes.health import router as health_router
from app.interfaces.api.routes.upload import router as upload_router

__all__ = ["health_router", "upload_router"]
