from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session
from src.infrastructure.database import get_db
from src.infrastructure.repositories import SQLAlchemyTranscriptionRepository
from src.infrastructure.storage import LocalFileSystemStorage
from src.application.use_cases.upload_video import UploadVideoUseCase
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.application.use_cases.export_transcription import ExportTranscriptionUseCase


def get_transcription_repository(
    db: Annotated[Session, Depends(get_db)],
) -> SQLAlchemyTranscriptionRepository:
    return SQLAlchemyTranscriptionRepository(db)


def get_storage_service() -> LocalFileSystemStorage:
    return LocalFileSystemStorage()


def get_upload_video_use_case(
    repo: Annotated[
        SQLAlchemyTranscriptionRepository, Depends(get_transcription_repository)
    ],
    storage: Annotated[LocalFileSystemStorage, Depends(get_storage_service)],
) -> UploadVideoUseCase:
    return UploadVideoUseCase(repo, storage)


def get_get_transcription_use_case(
    repo: Annotated[
        SQLAlchemyTranscriptionRepository, Depends(get_transcription_repository)
    ],
) -> GetTranscriptionUseCase:
    return GetTranscriptionUseCase(repo)


def get_export_transcription_use_case(
    repo: Annotated[
        SQLAlchemyTranscriptionRepository, Depends(get_transcription_repository)
    ],
) -> ExportTranscriptionUseCase:
    return ExportTranscriptionUseCase(repo)
