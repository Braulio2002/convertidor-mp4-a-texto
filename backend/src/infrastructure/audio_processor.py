import os
import subprocess
from src.domain.interfaces import IAudioProcessor
from src.core.config import settings
import uuid


class FFmpegAudioProcessor(IAudioProcessor):
    def extract_audio(self, video_path: str, output_path: str | None = None) -> str:
        if not output_path:
            filename = f"{uuid.uuid4()}.wav"
            output_path = os.path.join(settings.get_audio_path(), filename)

        # Extract audio using FFmpeg
        # -y: overwrite output files without asking
        # -vn: disable video recording
        # -acodec pcm_s16le: set audio codec to PCM 16-bit little-endian (WAV)
        # -ar 16000: set audio sampling rate to 16kHz
        # -ac 1: set number of audio channels to 1 (mono)
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-vn",
            "-acodec",
            "pcm_s16le",
            "-ar",
            "16000",
            "-ac",
            "1",
            output_path,
        ]

        try:
            # We don't use shell=True for security reasons (prevents injection)
            subprocess.run(
                cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
        except subprocess.CalledProcessError as e:
            # Log error internally and raise exception
            error_message = e.stderr.decode("utf-8", errors="ignore")
            raise RuntimeError(f"FFmpeg failed to extract audio: {error_message}")

        return output_path
