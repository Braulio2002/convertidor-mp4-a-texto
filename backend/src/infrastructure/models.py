from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.infrastructure.database import Base
from src.domain.value_objects import TranscriptionState, AIModelType


def generate_uuid() -> str:
    return str(uuid.uuid4())


class TranscriptionModel(Base):
    __tablename__ = "transcriptions"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    original_filename: Mapped[str] = mapped_column(String, nullable=False)
    safe_filename: Mapped[str] = mapped_column(String, nullable=False)
    video_path: Mapped[str] = mapped_column(String, nullable=False)
    audio_path: Mapped[str | None] = mapped_column(String, nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    detected_language: Mapped[str | None] = mapped_column(String, nullable=True)

    model_used: Mapped[AIModelType] = mapped_column(
        SAEnum(AIModelType), default=AIModelType.BASE, nullable=False
    )
    status: Mapped[TranscriptionState] = mapped_column(
        SAEnum(TranscriptionState),
        default=TranscriptionState.PENDING,
        nullable=False,
    )
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    generated_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    segments: Mapped[list[SegmentModel]] = relationship(
        back_populates="transcription", cascade="all, delete-orphan"
    )


class SegmentModel(Base):
    __tablename__ = "transcription_segments"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    transcription_id: Mapped[str] = mapped_column(
        String, ForeignKey("transcriptions.id", ondelete="CASCADE"), nullable=False
    )

    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    transcription: Mapped[TranscriptionModel] = relationship(back_populates="segments")
