import uuid
from typing import List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field
from src.domain.value_objects import TranscriptionState, AIModelType


@dataclass
class Segment:
    start_time: float
    end_time: float
    text: str
    order_index: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class Transcription:
    original_filename: str
    safe_filename: str
    video_path: str
    file_size_bytes: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    audio_path: Optional[str] = None
    duration_seconds: Optional[int] = None
    detected_language: Optional[str] = None
    model_used: AIModelType = AIModelType.BASE
    status: TranscriptionState = TranscriptionState.PENDING
    generated_text: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    segments: List[Segment] = field(default_factory=list)
    progress: float = 0.0

    def mark_as_extracting(self) -> None:
        self.status = TranscriptionState.EXTRACTING
        self.updated_at = datetime.now(timezone.utc)

    def mark_as_transcribing(self, audio_path: str) -> None:
        self.audio_path = audio_path
        self.status = TranscriptionState.TRANSCRIBING
        self.updated_at = datetime.now(timezone.utc)

    def mark_as_completed(
        self,
        generated_text: str,
        segments: List[Segment],
        language: str | None = None,
        duration: int | None = None,
    ) -> None:
        self.generated_text = generated_text
        self.segments = segments
        self.detected_language = language
        self.duration_seconds = duration
        self.status = TranscriptionState.COMPLETED
        self.progress = 100.0
        self.updated_at = datetime.now(timezone.utc)

    def mark_as_error(self, error_message: str) -> None:
        self.error_message = error_message
        self.status = TranscriptionState.ERROR
        self.updated_at = datetime.now(timezone.utc)

    def update_text(self, new_text: str) -> None:
        self.generated_text = new_text
        self.updated_at = datetime.now(timezone.utc)

    def update_progress(self, progress: float) -> None:
        normalized_progress = max(0.0, min(progress, 100.0))
        self.progress = normalized_progress
        self.updated_at = datetime.now(timezone.utc)
