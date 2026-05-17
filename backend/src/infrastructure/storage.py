import os
from src.domain.interfaces import IStorageService
from src.core.config import settings


class LocalFileSystemStorage(IStorageService):
    def save_upload(self, file_contents: bytes, filename: str) -> str:
        uploads_path = settings.get_uploads_path()
        file_path = os.path.join(uploads_path, filename)

        with open(file_path, "wb") as f:
            f.write(file_contents)

        return file_path

    def delete_file(self, path: str) -> bool:
        try:
            if os.path.exists(path):
                os.remove(path)
                return True
        except Exception:
            pass
        return False
