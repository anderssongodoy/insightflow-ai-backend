from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.infrastructure.persistence import init_database
from app.interfaces.api.exception_handlers import register_exception_handlers
from app.interfaces.api.dependencies import get_session_factory
from app.interfaces.api.routes import health_router, upload_router


configure_logging()
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_database(get_session_factory())
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
register_exception_handlers(app)
app.include_router(health_router)
app.include_router(upload_router)
