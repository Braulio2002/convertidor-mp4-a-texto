import logging
import os
import site
from typing import List, Optional, Callable

_DLL_DIRECTORY_HANDLES = []
_DLL_DIRECTORIES = []

if os.name == "nt":
    for site_package in site.getsitepackages():
        for relative_path in (
            "nvidia/cublas/bin",
            "nvidia/cuda_runtime/bin",
            "nvidia/cuda_nvrtc/bin",
            "ctranslate2",
        ):
            dll_path = os.path.join(site_package, relative_path)
            if os.path.isdir(dll_path):
                _DLL_DIRECTORIES.append(dll_path)
                _DLL_DIRECTORY_HANDLES.append(os.add_dll_directory(dll_path))
    if _DLL_DIRECTORIES:
        os.environ["PATH"] = os.pathsep.join(_DLL_DIRECTORIES + [os.environ["PATH"]])

from faster_whisper import WhisperModel
from src.domain.interfaces import ITranscriptionEngine
from src.core.config import settings

logger = logging.getLogger(__name__)


class FasterWhisperEngine(ITranscriptionEngine):
    _cached_model_key: tuple[str, str, str] | None = None
    _cached_model: WhisperModel | None = None

    def __init__(self):
        # Initializing the model takes time and memory.
        self.device = settings.WHISPER_DEVICE
        self.compute_type = settings.WHISPER_COMPUTE_TYPE

    def _get_model(self, model_size: str) -> WhisperModel:
        cache_key = (model_size, self.device, self.compute_type)
        if self._cached_model_key != cache_key or self._cached_model is None:
            logger.info(
                "Loading Whisper model %s on %s with %s",
                model_size,
                self.device,
                self.compute_type,
            )
            self.__class__._cached_model = WhisperModel(
                model_size, device=self.device, compute_type=self.compute_type
            )
            self.__class__._cached_model_key = cache_key
        model = self.__class__._cached_model
        if model is None:
            raise RuntimeError("Whisper model could not be loaded.")
        return model

    def transcribe(
        self, 
        audio_path: str, 
        model_size: str, 
        language: str | None = None,
        progress_callback: Optional[Callable[[float], None]] = None
    ) -> tuple[str, List[dict], str, int]:
        model = self._get_model(model_size)
        logger.info("Transcribing %s", audio_path)

        segments_generator, info = model.transcribe(
            audio_path,
            beam_size=5,
            language=language,
            vad_filter=True,  # Prevent hallucination in silence
            vad_parameters={"min_silence_duration_ms": 500},
        )

        segments_list = []
        full_text_parts = []
        total_duration = info.duration if info.duration else 0

        # Generator yields segments as they are processed
        for segment in segments_generator:
            full_text_parts.append(segment.text)
            segments_list.append(
                {
                    "start_time": segment.start,
                    "end_time": segment.end,
                    "text": segment.text,
                }
            )
            
            # Report progress
            if progress_callback and total_duration > 0:
                progress = (segment.end / total_duration) * 100
                # Clamp to 100
                progress = min(progress, 100.0)
                progress_callback(progress)

        full_text = " ".join(full_text_parts).strip()
        duration = int(total_duration)

        return full_text, segments_list, info.language, duration
