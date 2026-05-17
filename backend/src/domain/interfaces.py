from abc import ABC, abstractmethod
from typing import List, Optional, Callable
from src.domain.entities import Transcription

class ITranscriptionRepository(ABC):
    @abstractmethod
    def save(self, transcription: Transcription) -> Transcription:
        pass

    @abstractmethod
    def get_by_id(self, transcription_id: str) -> Optional[Transcription]:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Transcription]:
        pass

    @abstractmethod
    def delete(self, transcription_id: str) -> bool:
        pass


class IAudioProcessor(ABC):
    @abstractmethod
    def extract_audio(self, video_path: str, output_path: str | None = None) -> str:
        """Extracts audio from video and returns the path to the audio file."""
        pass


class ITranscriptionEngine(ABC):
    @abstractmethod
    def transcribe(
        self, 
        audio_path: str, 
        model_size: str, 
        language: str | None = None,
        progress_callback: Optional[Callable[[float], None]] = None
    ) -> tuple[str, List[dict], str, int]:
        """Transcribes audio and returns a tuple of (full_text, segments_list, detected_language, duration)"""
        pass


class IStorageService(ABC):
    @abstractmethod
    def save_upload(self, file_contents: bytes, filename: str) -> str:
        pass

    @abstractmethod
    def delete_file(self, path: str) -> bool:
        pass
