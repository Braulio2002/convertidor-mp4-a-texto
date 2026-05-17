class DomainException(Exception):
    """Base exception for domain layer"""

    pass


class VideoTooLargeException(DomainException):
    def __init__(self, size_mb: float, max_mb: float):
        self.message = (
            f"File size ({size_mb:.2f} MB) exceeds maximum allowed ({max_mb} MB)."
        )
        super().__init__(self.message)


class InvalidAudioFormatException(DomainException):
    def __init__(self, detected_mime: str):
        self.message = (
            f"Invalid file format: {detected_mime}. Only video/mp4 is allowed."
        )
        super().__init__(self.message)


class TranscriptionNotFoundException(DomainException):
    def __init__(self, transcription_id: str):
        self.message = f"Transcription with id {transcription_id} not found."
        super().__init__(self.message)
