from src.domain.interfaces import ITranscriptionRepository
from src.domain.exceptions import TranscriptionNotFoundException
from src.application.dtos import TranscriptionDTO, TranscriptionListDTO, SegmentDTO


class GetTranscriptionUseCase:
    def __init__(self, repository: ITranscriptionRepository):
        self.repository = repository

    def _to_dto(self, entity) -> TranscriptionDTO:
        return TranscriptionDTO(
            id=entity.id,
            original_filename=entity.original_filename,
            file_size_bytes=entity.file_size_bytes,
            duration_seconds=entity.duration_seconds,
            detected_language=entity.detected_language,
            model_used=entity.model_used,
            status=entity.status,
            generated_text=entity.generated_text,
            progress=entity.progress,
            error_message=entity.error_message,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            segments=[
                SegmentDTO(
                    id=s.id,
                    start_time=s.start_time,
                    end_time=s.end_time,
                    text=s.text,
                    order_index=s.order_index,
                )
                for s in sorted(entity.segments, key=lambda x: x.order_index)
            ],
        )

    def get_by_id(self, transcription_id: str) -> TranscriptionDTO:
        entity = self.repository.get_by_id(transcription_id)
        if not entity:
            raise TranscriptionNotFoundException(transcription_id)
        return self._to_dto(entity)

    def get_all(self, page: int = 1, page_size: int = 100) -> TranscriptionListDTO:
        skip = (page - 1) * page_size
        entities = self.repository.get_all(skip=skip, limit=page_size)
        # Note: In a real system we would also return the total count from a query
        # Here we just mock total
        return TranscriptionListDTO(
            items=[self._to_dto(e) for e in entities],
            total=len(entities),  # Mock total, should be count query
            page=page,
            page_size=page_size,
        )
