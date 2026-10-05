import os
from pathlib import Path
from typing import Protocol, runtime_checkable
from app.core.config import settings


@runtime_checkable
class StorageService(Protocol):
    """
    Storage service abstraction to support local filesystem in Phase 10
    and future cloud object storage (e.g. AWS S3 / GCS) without refactoring the resume domain.
    """
    def save_file(self, content: bytes, destination_name: str) -> str:
        ...

    def read_file(self, storage_path: str) -> bytes:
        ...

    def delete_file(self, storage_path: str) -> bool:
        ...

    def file_exists(self, storage_path: str) -> bool:
        ...

    def get_absolute_path(self, storage_path: str) -> Path:
        ...


class LocalStorageService:
    """
    Local filesystem storage implementation.
    Safely isolates uploaded documents outside public static web roots.
    """
    def __init__(self, base_path: str = None):
        if base_path:
            self.base_dir = Path(base_path).resolve()
        else:
            # Resolve relative to backend root directory
            backend_root = Path(__file__).resolve().parent.parent.parent
            self.base_dir = (backend_root / settings.RESUME_STORAGE_PATH).resolve()

        # Ensure base directory exists
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save_file(self, content: bytes, destination_name: str) -> str:
        """
        Write binary content to disk using a safe destination filename.
        Returns the relative storage path.
        """
        # Protect against path traversal in destination_name
        safe_name = os.path.basename(destination_name)
        file_path = self.base_dir / safe_name
        with open(file_path, "wb") as f:
            f.write(content)
        return str(safe_name)

    def read_file(self, storage_path: str) -> bytes:
        """Read binary content from disk."""
        target_path = self.get_absolute_path(storage_path)
        if not target_path.is_file():
            raise FileNotFoundError(f"Stored file not found: {storage_path}")
        with open(target_path, "rb") as f:
            return f.read()

    def delete_file(self, storage_path: str) -> bool:
        """Delete file from disk safely. Returns True if deleted or already absent."""
        try:
            target_path = self.get_absolute_path(storage_path)
            if target_path.is_file():
                target_path.unlink()
                return True
            return False
        except Exception:
            return False

    def file_exists(self, storage_path: str) -> bool:
        """Check if file exists on disk."""
        try:
            target_path = self.get_absolute_path(storage_path)
            return target_path.is_file()
        except Exception:
            return False

    def get_absolute_path(self, storage_path: str) -> Path:
        """
        Resolve absolute path while preventing directory traversal attacks.
        """
        safe_name = os.path.basename(storage_path)
        target_path = (self.base_dir / safe_name).resolve()
        if not str(target_path).startswith(str(self.base_dir)):
            raise ValueError("Path traversal attempt detected.")
        return target_path


# Global instance
local_storage_service = LocalStorageService()
