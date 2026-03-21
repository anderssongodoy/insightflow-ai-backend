from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.infrastructure.persistence import init_database
from app.interfaces.api.exception_handlers import register_exception_handlers
from app.interfaces.api.dependencies import get_session_factory
from app.interfaces.api.routes import health_router, upload_router


configure_logging()
settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        init_database(get_session_factory())
    except Exception:
        logger.exception("Database initialization failed during startup")
        raise
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_methods_list,
    allow_headers=settings.cors_headers_list,
)
register_exception_handlers(app)
app.include_router(health_router)
app.include_router(upload_router)
