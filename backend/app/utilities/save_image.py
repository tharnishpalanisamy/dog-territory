from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile

UPLOAD_DIR = Path("uploads/images")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024


async def save_image(file: UploadFile) -> str:
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid format . Allowed format = {ALLOWED_EXTENSIONS}",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="image size must be below 5 MB")

    signatures = {
        ".jpg": content.startswith(b"\xff\xd8\xff"),
        ".jpeg": content.startswith(b"\xff\xd8\xff"),
        ".png": content.startswith(b"\x89PNG\r\n\x1a\n"),
        ".webp": len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP",
    }
    if not content or not signatures.get(extension, False):
        raise HTTPException(status_code=400, detail="Image content does not match its file type")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4()}.{extension}"
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(content)

    await file.seek(0)

    return str(file_path)
