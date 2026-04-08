
"""Media upload endpoints for forum-service."""

from fastapi import APIRouter, Depends, File, UploadFile

from app.config import settings
from app.core.dependencies import get_current_user
from app.modules.media.exceptions import InvalidContentException, MediaUploadException
from app.modules.media.service import LocalMediaStorage

router = APIRouter(prefix="/media", tags=["Media"])


@router.post("/upload")
async def upload_media(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),  # noqa: ARG001 - used for auth side effects
):
    """Upload an image or video and return its public URL."""
    content_type = (file.content_type or "").lower()
    if content_type.startswith("image/"):
        kind = "image"
        max_mb = settings.MAX_IMAGE_MB
    elif content_type.startswith("video/"):
        kind = "video"
        max_mb = settings.MAX_VIDEO_MB
    else:
        raise InvalidContentException(
            message="Unsupported file type",
            details={"content_type": content_type},
        )

    storage = LocalMediaStorage()
    try:
        relative_path, size = await storage.save_upload(file, kind=kind, max_bytes=max_mb * 1024 * 1024)
    except ValueError as exc:
        raise MediaUploadException(message=str(exc), details={"kind": kind}) from exc

    url = f"/uploads/{relative_path}"

    return {
        "url": url,
        "kind": kind,
        "content_type": content_type,
        "size_bytes": size,
        "original_filename": file.filename,
    }

