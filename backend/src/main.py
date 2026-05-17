from typing import Any

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from src.core.config import settings

# Aca se importaran los routers luego
from src.presentation.routers import api_router
from src.presentation.exception_handlers import add_exception_handlers
from src.infrastructure.database import Base, engine

READY_CHECK_ERROR_RESPONSE: dict[int | str, dict[str, Any]] = {
    503: {"description": "Database is not ready."}
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    # Asegurar que existan los directorios
    settings.get_uploads_path()
    settings.get_audio_path()
    settings.get_exports_path()

    # Solo para desarrollo local, crear tablas si no existen:
    Base.metadata.create_all(bind=engine)

    yield
    # Shutdown actions


app = FastAPI(
    title="MP4 to Text Transcriber API",
    description="API for extracting audio from MP4 and transcribing with local AI",
    version="1.0.0",
    lifespan=lifespan,
)

add_exception_handlers(app)

# CORS configuration
origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT}


@app.get("/ready", tags=["Health"], responses=READY_CHECK_ERROR_RESPONSE)
def ready_check():
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database is not ready") from exc

    return {"status": "ready"}


app.include_router(api_router, prefix="/api/v1")
