from pydantic import BaseModel
from fastapi import Request
from fastapi.responses import JSONResponse
from src.domain.exceptions import (
    DomainException,
    VideoTooLargeException,
    InvalidAudioFormatException,
    TranscriptionNotFoundException,
)


class ErrorDetail(BaseModel):
    field: str
    issue: str
    message: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []


def add_exception_handlers(app):
    @app.exception_handler(VideoTooLargeException)
    async def video_too_large_handler(request: Request, exc: VideoTooLargeException):
        return JSONResponse(
            status_code=413,
            content={"error": {"code": "PAYLOAD_TOO_LARGE", "message": exc.message}},
        )

    @app.exception_handler(InvalidAudioFormatException)
    async def invalid_format_handler(
        request: Request, exc: InvalidAudioFormatException
    ):
        return JSONResponse(
            status_code=415,
            content={
                "error": {"code": "UNSUPPORTED_MEDIA_TYPE", "message": exc.message}
            },
        )

    @app.exception_handler(TranscriptionNotFoundException)
    async def not_found_handler(request: Request, exc: TranscriptionNotFoundException):
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "NOT_FOUND", "message": exc.message}},
        )

    @app.exception_handler(DomainException)
    async def generic_domain_handler(request: Request, exc: DomainException):
        return JSONResponse(
            status_code=400,
            content={"error": {"code": "BAD_REQUEST", "message": str(exc)}},
        )
