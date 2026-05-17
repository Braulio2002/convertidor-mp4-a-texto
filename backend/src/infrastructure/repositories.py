from typing import List, Optional
from sqlalchemy.orm import Session
from src.domain.entities import Transcription, Segment
from src.domain.interfaces import ITranscriptionRepository
from src.infrastructure.models import TranscriptionModel, SegmentModel


class SQLAlchemyTranscriptionRepository(ITranscriptionRepository):
    def __init__(self, session: Session):
        self.session = session

    def _to_entity(self, model: TranscriptionModel) -> Transcription:
        entity = Transcription(
            id=model.id,
            original_filename=model.original_filename,
            safe_filename=model.safe_filename,
            video_path=model.video_path,
            audio_path=model.audio_path,
            duration_seconds=model.duration_seconds,
            file_size_bytes=model.file_size_bytes,
            detected_language=model.detected_language,
            model_used=model.model_used,
            status=model.status,
            generated_text=model.generated_text,
            progress=model.progress_percentage,
            error_message=model.error_message,
            created_at=model.created_at,
            updated_at=model.updated_at,
            segments=[
                Segment(
                    id=s.id,
                    start_time=s.start_time,
                    end_time=s.end_time,
                    text=s.text,
                    order_index=s.order_index,
                )
                for s in model.segments
            ],
        )
        return entity

    def _to_model(self, entity: Transcription) -> TranscriptionModel:
        model = TranscriptionModel(
            id=entity.id,
            original_filename=entity.original_filename,
            safe_filename=entity.safe_filename,
            video_path=entity.video_path,
            audio_path=entity.audio_path,
            duration_seconds=entity.duration_seconds,
            file_size_bytes=entity.file_size_bytes,
            detected_language=entity.detected_language,
            model_used=entity.model_used,
            status=entity.status,
            generated_text=entity.generated_text,
            progress_percentage=entity.progress,
            error_message=entity.error_message,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
        model.segments = [
            SegmentModel(
                id=s.id,
                transcription_id=entity.id,
                start_time=s.start_time,
                end_time=s.end_time,
                text=s.text,
                order_index=s.order_index,
            )
            for s in entity.segments
        ]
        return model

    def save(self, transcription: Transcription) -> Transcription:
        model = (
            self.session.query(TranscriptionModel)
            .filter_by(id=transcription.id)
            .first()
        )

        if model:
            # Update fields
            model.audio_path = transcription.audio_path
            model.duration_seconds = transcription.duration_seconds
            model.detected_language = transcription.detected_language
            model.model_used = transcription.model_used
            model.status = transcription.status
            model.generated_text = transcription.generated_text
            model.progress_percentage = transcription.progress
            model.error_message = transcription.error_message
            model.updated_at = transcription.updated_at

            # Sync segments (simple approach: delete old and insert new)
            self.session.query(SegmentModel).filter_by(
                transcription_id=model.id
            ).delete()
            for s in transcription.segments:
                self.session.add(
                    SegmentModel(
                        id=s.id,
                        transcription_id=model.id,
                        start_time=s.start_time,
                        end_time=s.end_time,
                        text=s.text,
                        order_index=s.order_index,
                    )
                )
        else:
            model = self._to_model(transcription)
            self.session.add(model)

        self.session.commit()
        return self._to_entity(model)

    def get_by_id(self, transcription_id: str) -> Optional[Transcription]:
        model = (
            self.session.query(TranscriptionModel)
            .filter_by(id=transcription_id)
            .first()
        )
        if not model:
            return None
        return self._to_entity(model)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Transcription]:
        models = (
            self.session.query(TranscriptionModel)
            .order_by(TranscriptionModel.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [self._to_entity(m) for m in models]

    def delete(self, transcription_id: str) -> bool:
        model = (
            self.session.query(TranscriptionModel)
            .filter_by(id=transcription_id)
            .first()
        )
        if not model:
            return False
        self.session.delete(model)
        self.session.commit()
        return True
