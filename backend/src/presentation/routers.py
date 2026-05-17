import logging
from typing import Annotated, Any, Dict

from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from fastapi.responses import Response

from src.application.use_cases.upload_video import UploadVideoUseCase
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.application.use_cases.export_transcription import ExportTranscriptionUseCase
from src.presentation.dependencies import (
    get_upload_video_use_case,
    get_get_transcription_use_case,
    get_export_transcription_use_case,
    get_transcription_repository,
)
from src.application.dtos import UpdateTextDTO
from src.domain.value_objects import AIModelType
from src.infrastructure.celery_app import celery_app
from src.infrastructure.repositories import SQLAlchemyTranscriptionRepository

logger = logging.getLogger(__name__)

UPLOAD_QUEUE_ERROR_RESPONSE: dict[int | str, dict[str, Any]] = {
    500: {"description": "The transcription task could not be queued for processing."}
}
TRANSCRIPTION_NOT_FOUND_RESPONSE: dict[int | str, dict[str, Any]] = {
    404: {"description": "The requested transcription was not found."}
}
INVALID_EXPORT_FORMAT_RESPONSE: dict[int | str, dict[str, Any]] = {
    400: {"description": "The requested export format is invalid or unsupported."}
}

api_router = APIRouter()


@api_router.post(
    "/transcriptions/upload", status_code=202, responses=UPLOAD_QUEUE_ERROR_RESPONSE
)
async def upload_video(
    file: Annotated[UploadFile, File(...)],
    use_case: Annotated[UploadVideoUseCase, Depends(get_upload_video_use_case)],
    model_used: Annotated[AIModelType, Form()] = AIModelType.MEDIUM,
) -> Dict[str, Any]:
    # Lee el archivo en memoria (cuidado con archivos gigantes,
    # en prod usaríamos streaming chunk by chunk, pero lo mantendremos simple aquí)
    contents = await file.read()

    # 1. Ejecutar caso de uso (Guarda en disco y BD en PENDING)
    original_filename = file.filename or "uploaded-video.mp4"
    transcription_id = use_case.execute(
        filename=original_filename, file_contents=contents, model_used=model_used
    )

    # 2. Encolar tarea en Celery
    try:
        celery_app.send_task(
            "src.infrastructure.worker.process_video_task", args=[transcription_id]
        )
    except Exception:
        # En caso de no tener redis levantado, podríamos hacer fallback a background_tasks
        # pero para mantener strictidad, asumimos que Celery está corriendo.
        logger.exception("Failed to enqueue transcription task")
        raise HTTPException(status_code=500, detail="Failed to enqueue processing task")

    return {
        "data": {"id": transcription_id},
        "meta": {"message": "Upload accepted and processing started"},
    }


@api_router.get("/transcriptions", response_model=Dict[str, Any])
def list_transcriptions(
    use_case: Annotated[
        GetTranscriptionUseCase, Depends(get_get_transcription_use_case)
    ],
    page: int = 1,
    page_size: int = 20,
):
    result = use_case.get_all(page=page, page_size=page_size)
    return {
        "data": [t.model_dump() for t in result.items],
        "meta": {
            "total": result.total,
            "page": result.page,
            "page_size": result.page_size,
        },
    }


@api_router.get(
    "/transcriptions/{id}",
    response_model=Dict[str, Any],
    responses=TRANSCRIPTION_NOT_FOUND_RESPONSE,
)
def get_transcription(
    id: str,
    use_case: Annotated[
        GetTranscriptionUseCase, Depends(get_get_transcription_use_case)
    ],
):
    result = use_case.get_by_id(id)
    return {"data": result.model_dump()}


@api_router.put("/transcriptions/{id}/text", responses=TRANSCRIPTION_NOT_FOUND_RESPONSE)
def update_transcription_text(
    id: str,
    payload: UpdateTextDTO,
    repo: Annotated[
        SQLAlchemyTranscriptionRepository, Depends(get_transcription_repository)
    ],
):
    entity = repo.get_by_id(id)
    if not entity:
        raise HTTPException(status_code=404, detail="Transcription not found")

    entity.update_text(payload.text)
    repo.save(entity)
    return {"data": {"id": id, "message": "Text updated successfully"}}


@api_router.delete(
    "/transcriptions/{id}", status_code=204, responses=TRANSCRIPTION_NOT_FOUND_RESPONSE
)
def delete_transcription(
    id: str,
    repo: Annotated[
        SQLAlchemyTranscriptionRepository, Depends(get_transcription_repository)
    ],
):
    success = repo.delete(id)
    if not success:
        raise HTTPException(status_code=404, detail="Transcription not found")
    return Response(status_code=204)


@api_router.get("/transcriptions/{id}/export", responses=INVALID_EXPORT_FORMAT_RESPONSE)
def export_transcription(
    id: str,
    use_case: Annotated[
        ExportTranscriptionUseCase, Depends(get_export_transcription_use_case)
    ],
    format: str = "txt",
):
    try:
        filename, content, mime_type = use_case.export(id, format)
        return Response(
            content=content,
            media_type=mime_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
