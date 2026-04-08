
"""Media upload service helpers for forum-service.

The service coordinates validation and storage for uploaded media files so the
router only needs to hand off the request payload.
"""

from pathlib import Path

import aiofiles
from fastapi import UploadFile

from app.config import settings


class LocalMediaStorage:
    """Store uploaded media files on the local filesystem.

The implementation keeps the upload directory layout consistent between image
and video files while enforcing a size limit on each upload.
"""

    def __init__(self, base_dir: Path | None = None) -> None:
        """Initialize the storage root and ensure the media folders exist."""
        self.base_dir = base_dir or Path(settings.UPLOAD_DIR)
        (self.base_dir / "images").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "videos").mkdir(parents=True, exist_ok=True)

    async def save_upload(self, upload: UploadFile, kind: str, max_bytes: int) -> tuple[str, int]:
        """Persist an uploaded file and return its relative path and size.

The method streams the file to disk in chunks so large uploads do not need to
be buffered entirely in memory.
"""
        import mimetypes
        import secrets

        if kind not in {"image", "video"}:
            raise ValueError("Unsupported media kind")

        # Infer extension from content type or filename.
        ext = ""
        if upload.content_type:
            guess = mimetypes.guess_extension(upload.content_type)
            if guess:
                ext = guess
        if not ext and upload.filename and "." in upload.filename:
            ext = "." + upload.filename.rsplit(".", 1)[1]

        folder = "images" if kind == "image" else "videos"
        name = secrets.token_hex(16) + ext
        relative_path = f"{folder}/{name}"
        absolute_path = self.base_dir / relative_path

        size = 0
        chunk_size = 1024 * 1024  # 1MB

        try:
            async with aiofiles.open(str(absolute_path), "wb") as out_file:
                while True:
                    chunk = await upload.read(chunk_size)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > max_bytes:
                        try:
                            absolute_path.unlink(missing_ok=True)
                        except TypeError:
                            # Python <3.8 compatibility; ignore if file missing.
                            if absolute_path.exists():
                                absolute_path.unlink()
                        raise ValueError("File too large")
                    await out_file.write(chunk)
        except ValueError:
            raise
        except Exception as exc:
            # Clean up partial file on any other error
            try:
                absolute_path.unlink(missing_ok=True)
            except Exception:
                pass
            raise ValueError(f"Failed to save upload: {str(exc)}") from exc
        finally:
            await upload.close()

        return relative_path, size

