import uuid
import magic
from src.domain.entities import Transcription
from src.domain.exceptions import VideoTooLargeException, InvalidAudioFormatException
from src.domain.interfaces import ITranscriptionRepository, IStorageService
from src.domain.value_objects import AIModelType
from src.core.config import settings


class UploadVideoUseCase:
    def __init__(
        self, repository: ITranscriptionRepository, storage_service: IStorageService
    ):
        self.repository = repository
        self.storage_service = storage_service

    def execute(
        self,
        filename: str,
        file_contents: bytes,
        model_used: AIModelType = AIModelType.MEDIUM,
    ) -> str:
        # 1. Validar tamaño
        size_bytes = len(file_contents)
        size_mb = size_bytes / (1024 * 1024)
        if size_mb > settings.MAX_UPLOAD_SIZE_MB:
            raise VideoTooLargeException(
                size_mb=size_mb, max_mb=settings.MAX_UPLOAD_SIZE_MB
            )

        # 2. Validar MIME type (usando bytes mágicos)
        # Tomamos los primeros 4096 bytes para determinar el mime type
        mime_type = magic.from_buffer(file_contents[:4096], mime=True)
        
        # Extensiones de video comunes para fallback
        video_extensions = ('.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm')
        is_video_extension = filename.lower().endswith(video_extensions)
        
        # Aceptamos si empieza con video/ o si es octet-stream con extensión de video
        if not mime_type.startswith("video/") and not (mime_type == "application/octet-stream" and is_video_extension):
            raise InvalidAudioFormatException(detected_mime=mime_type)

        # 3. Guardar archivo en disco
        safe_filename = f"{uuid.uuid4()}.mp4"
        video_path = self.storage_service.save_upload(file_contents, safe_filename)

        # 4. Crear entidad de dominio
        transcription = Transcription(
            original_filename=filename,
            safe_filename=safe_filename,
            video_path=video_path,
            file_size_bytes=size_bytes,
            model_used=model_used,
        )

        # 5. Persistir
        saved_transcription = self.repository.save(transcription)

        return saved_transcription.id
