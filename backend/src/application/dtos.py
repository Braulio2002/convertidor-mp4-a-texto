from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from src.domain.value_objects import TranscriptionState, AIModelType


class SegmentDTO(BaseModel):
    id: str
    start_time: float
    end_time: float
    text: str
    order_index: int


class TranscriptionDTO(BaseModel):
    id: str
    original_filename: str
    file_size_bytes: int
    duration_seconds: Optional[int] = None
    detected_language: Optional[str] = None
    model_used: AIModelType
    status: TranscriptionState
    generated_text: Optional[str] = None
    progress: float = 0.0
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    segments: List[SegmentDTO]


class TranscriptionListDTO(BaseModel):
    items: List[TranscriptionDTO]
    total: int
    page: int
    page_size: int


class UpdateTextDTO(BaseModel):
    text: str
