import time
import os
from contextlib import asynccontextmanager

from backend.core.config import get_settings
from backend.schemas.health import HealthResponse
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from backend.core.monitoring import get_logger

logger = get_logger()

#Lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    logger.info(f"Starting server", extra={
        "app_name": settings.app_name,
        "app_env": settings.app_env,
        "app_version": settings.app_version
        })

    yield

    logger.info(f"Shutting down server")

app = FastAPI(
    lifespan=lifespan
)

@app.get("/health", response_model=HealthResponse)
async def health():

    settings = get_settings()

    return HealthResponse(
        status="healthy" ,
        environment=settings.app_env,
        version=settings.app_version,
    )
