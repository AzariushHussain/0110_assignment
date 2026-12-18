from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.services.inquiries import NotFound

from backend.api import auth, inquiries, studios
from backend.core.config import get_settings
from backend.core.monitoring import get_logger
from backend.schemas.health import HealthResponse

logger = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("Starting server", extra={
        "app_name": settings.app_name,
        "app_env": settings.app_env,
        "app_version": settings.app_version,
    })
    yield
    logger.info("Shutting down server")


app = FastAPI(lifespan=lifespan)
app.include_router(auth.router)
app.include_router(inquiries.router)
app.include_router(studios.router)


@app.get("/health")
async def health() -> HealthResponse:
    return HealthResponse(status="healthy")


@app.exception_handler(NotFound)
async def not_found(request: Request, exc: NotFound):
    return JSONResponse({"detail": str(exc)}, status_code=404)
