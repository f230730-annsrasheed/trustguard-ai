from pathlib import Path

from fastapi.testclient import TestClient

from app.api import routes
from app.config import Settings, get_settings
from app.main import app
from app.schemas.analysis import ModelVisionExtraction, VisionMessage


def png_bytes(width: int = 320, height: int = 640) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00" * 8 + width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"test"


def enabled_settings() -> Settings:
    return Settings(ai_provider="gemini", gemini_api_key="test-placeholder", gemini_vision_model="test-vision", enable_screenshot_analysis=True)


def test_screenshot_mode_is_honestly_unavailable_without_configuration():
    client = TestClient(app)
    response = client.post("/api/v1/extract/images", files=[("files", ("chat.png", png_bytes(), "image/png"))])
    assert response.status_code == 503


def test_valid_image_extraction_and_temporary_cleanup(monkeypatch):
    observed_paths: list[str] = []

    async def fake_extract(paths, mime_types, settings):
        observed_paths.extend(paths)
        assert all(Path(path).exists() for path in paths)
        assert mime_types == ["image/png"]
        return ModelVisionExtraction(messages=[VisionMessage(speaker="A", text="Hello"), VisionMessage(speaker="B", text="Hi")], extraction_confidence=.91, uncertainties=[])

    monkeypatch.setattr(routes, "extract_with_selected_provider", fake_extract)
    app.dependency_overrides[get_settings] = enabled_settings
    try:
        response = TestClient(app).post("/api/v1/extract/images", files=[("files", ("../../private-chat.png", png_bytes(), "image/png"))])
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["messages"]] == ["m1", "m2"]
    assert response.json()["temporary_files_deleted"] is True
    assert observed_paths and all(not Path(path).exists() for path in observed_paths)
    assert all("private-chat" not in path for path in observed_paths)


def test_fake_mime_and_extension_are_rejected(monkeypatch):
    async def should_not_run(*args, **kwargs):
        raise AssertionError("vision provider must not receive an invalid file")

    monkeypatch.setattr(routes, "extract_with_selected_provider", should_not_run)
    app.dependency_overrides[get_settings] = enabled_settings
    try:
        client = TestClient(app)
        fake_mime = client.post("/api/v1/extract/images", files=[("files", ("chat.png", b"not an image", "image/png"))])
        bad_extension = client.post("/api/v1/extract/images", files=[("files", ("chat.txt", png_bytes(), "image/png"))])
    finally:
        app.dependency_overrides.clear()
    assert fake_mime.status_code == 422
    assert bad_extension.status_code == 422


def test_excessive_dimensions_are_rejected(monkeypatch):
    app.dependency_overrides[get_settings] = enabled_settings
    try:
        response = TestClient(app).post("/api/v1/extract/images", files=[("files", ("chat.png", png_bytes(9000, 640), "image/png"))])
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 422


def test_vision_failure_still_cleans_temporary_files(monkeypatch):
    observed_paths: list[str] = []

    async def failed_extract(paths, mime_types, settings):
        observed_paths.extend(paths)
        assert all(Path(path).exists() for path in paths)
        return None

    monkeypatch.setattr(routes, "extract_with_selected_provider", failed_extract)
    app.dependency_overrides[get_settings] = enabled_settings
    try:
        response = TestClient(app).post("/api/v1/extract/images", files=[("files", ("chat.png", png_bytes(), "image/png"))])
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 502
    assert observed_paths and all(not Path(path).exists() for path in observed_paths)
