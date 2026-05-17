from src.domain.interfaces import ITranscriptionRepository
from src.domain.exceptions import TranscriptionNotFoundException


class ExportTranscriptionUseCase:
    def __init__(self, repository: ITranscriptionRepository):
        self.repository = repository

    def export(self, transcription_id: str, format_type: str) -> tuple[str, bytes, str]:
        """Returns tuple of (filename, file_bytes, mime_type)"""
        entity = self.repository.get_by_id(transcription_id)
        if not entity:
            raise TranscriptionNotFoundException(transcription_id)

        text = entity.generated_text or ""
        segments = sorted(entity.segments, key=lambda x: x.order_index)

        base_filename = entity.original_filename.rsplit(".", 1)[0]

        if format_type == "txt":
            content = text.encode("utf-8")
            return f"{base_filename}.txt", content, "text/plain"

        elif format_type == "srt":
            content = self._generate_srt(segments).encode("utf-8")
            return f"{base_filename}.srt", content, "text/plain"

        elif format_type == "vtt":
            content = self._generate_vtt(segments).encode("utf-8")
            return f"{base_filename}.vtt", content, "text/vtt"

        else:
            # DOCX y PDF requieren librerias extra, por ahora solo txt/srt/vtt
            # En un entorno real se usaria python-docx o reportlab
            raise ValueError(f"Format {format_type} not supported yet.")

    def _format_time_srt(self, seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def _generate_srt(self, segments) -> str:
        lines = []
        for i, seg in enumerate(segments, 1):
            start = self._format_time_srt(seg.start_time)
            end = self._format_time_srt(seg.end_time)
            lines.append(str(i))
            lines.append(f"{start} --> {end}")
            lines.append(seg.text.strip())
            lines.append("")
        return "\n".join(lines)

    def _format_time_vtt(self, seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
        return f"{minutes:02d}:{secs:02d}.{millis:03d}"

    def _generate_vtt(self, segments) -> str:
        lines = ["WEBVTT", ""]
        for seg in segments:
            start = self._format_time_vtt(seg.start_time)
            end = self._format_time_vtt(seg.end_time)
            lines.append(f"{start} --> {end}")
            lines.append(seg.text.strip())
            lines.append("")
        return "\n".join(lines)
