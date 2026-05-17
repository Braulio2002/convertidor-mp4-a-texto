import logging
from src.infrastructure.celery_app import celery_app
from src.infrastructure.database import SessionLocal
from src.infrastructure.repositories import SQLAlchemyTranscriptionRepository
from src.infrastructure.storage import LocalFileSystemStorage
from src.infrastructure.audio_processor import FFmpegAudioProcessor
from src.infrastructure.transcription_engine import FasterWhisperEngine
from src.domain.entities import Segment

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_video_task(self, transcription_id: str):
    logger.info(f"Starting process_video_task for {transcription_id}")

    # We create a new DB session for the worker
    db = SessionLocal()
    try:
        repo = SQLAlchemyTranscriptionRepository(db)

        # 1. Recuperar la entidad
        transcription = repo.get_by_id(transcription_id)
        if not transcription:
            logger.error(f"Transcription {transcription_id} not found.")
            return

        # Initialize infra services
        audio_processor = FFmpegAudioProcessor()
        ai_engine = FasterWhisperEngine()
        storage = LocalFileSystemStorage()

        try:
            # 2. Extract Audio
            transcription.mark_as_extracting()
            transcription.update_progress(1.0)
            repo.save(transcription)

            audio_path = audio_processor.extract_audio(transcription.video_path)

            # 3. Transcribe
            transcription.mark_as_transcribing(audio_path)
            transcription.update_progress(5.0)
            repo.save(transcription)

            def update_db_progress(p: float):
                # Whisper only reports progress while yielding segments.
                # Reserve the first 5% for extraction/model startup and keep
                # the final 1% for the commit of the completed transcription.
                next_progress = max(transcription.progress, 5.0 + (p * 0.94))
                transcription.update_progress(next_progress)
                repo.save(transcription)

            full_text, segments_data, detected_language, duration = (
                ai_engine.transcribe(
                    audio_path=audio_path,
                    model_size=transcription.model_used.value,
                    language=transcription.detected_language,
                    progress_callback=update_db_progress,
                )
            )

            # Map segments
            domain_segments = [
                Segment(
                    start_time=s["start_time"],
                    end_time=s["end_time"],
                    text=s["text"],
                    order_index=i,
                )
                for i, s in enumerate(segments_data)
            ]

            # 4. Save results
            transcription.mark_as_completed(
                generated_text=full_text,
                segments=domain_segments,
                language=detected_language,
                duration=duration,
            )
            repo.save(transcription)

            # Cleanup temporary audio file
            storage.delete_file(audio_path)

            logger.info(f"Successfully processed {transcription_id}")

        except Exception as e:
            logger.exception(f"Error processing transcription {transcription_id}")
            transcription.mark_as_error(str(e))
            repo.save(transcription)
            # Re-raise para que celery lo marque como fallido y reintente si aplica
            raise self.retry(exc=e, countdown=60)  # Reintenta en 60 seg

    finally:
        db.close()
