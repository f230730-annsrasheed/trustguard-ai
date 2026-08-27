import struct
from pathlib import Path

from fastapi import UploadFile

ALLOWED_MIME_EXTENSIONS = {
    "image/png": {".png"},
    "image/jpeg": {".jpg", ".jpeg"},
    "image/webp": {".webp"},
}


class ImageValidationError(ValueError):
    pass


def detected_mime(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def image_dimensions(data: bytes, mime: str) -> tuple[int, int]:
    if mime == "image/png" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if mime == "image/jpeg":
        offset = 2
        while offset + 9 < len(data):
            if data[offset] != 0xFF:
                offset += 1
                continue
            marker = data[offset + 1]
            offset += 2
            if marker in {0xD8, 0xD9}:
                continue
            if offset + 2 > len(data):
                break
            length = int.from_bytes(data[offset:offset + 2], "big")
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF} and offset + 7 < len(data):
                return int.from_bytes(data[offset + 5:offset + 7], "big"), int.from_bytes(data[offset + 3:offset + 5], "big")
            if length < 2:
                break
            offset += length
    if mime == "image/webp" and len(data) >= 30:
        kind = data[12:16]
        if kind == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
            return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
        if kind == b"VP8L" and data[20] == 0x2F:
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ImageValidationError("Image dimensions could not be validated.")


async def validate_upload(upload: UploadFile, max_bytes: int, max_dimension: int) -> tuple[bytes, str, str]:
    content_type = (upload.content_type or "").lower()
    if content_type not in ALLOWED_MIME_EXTENSIONS:
        raise ImageValidationError("Only PNG, JPEG, and WebP screenshots are supported.")
    extension = Path(upload.filename or "").suffix.lower()
    if extension not in ALLOWED_MIME_EXTENSIONS[content_type]:
        raise ImageValidationError("The filename extension does not match the declared image type.")
    data = await upload.read(max_bytes + 1)
    if not data:
        raise ImageValidationError("Uploaded image is empty.")
    if len(data) > max_bytes:
        raise ImageValidationError("Uploaded image exceeds the configured size limit.")
    actual_mime = detected_mime(data)
    if actual_mime != content_type:
        raise ImageValidationError("Image content does not match its declared type.")
    width, height = image_dimensions(data, actual_mime)
    if width < 1 or height < 1 or width > max_dimension or height > max_dimension:
        raise ImageValidationError("Image dimensions exceed the configured safe limit.")
    return data, actual_mime, next(iter(ALLOWED_MIME_EXTENSIONS[actual_mime]))
