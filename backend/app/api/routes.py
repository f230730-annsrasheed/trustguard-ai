import tempfile
import sqlite3
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status

from app.config import Settings, get_settings
from app.schemas.analysis import AnalysisResponse, ExtractedMessage, FeedbackRequest, FeedbackResponse, ImageExtractionResponse, TextAnalysisRequest
from app.services.analysis import analyze
from app.services.image_service import ImageValidationError, validate_upload
from app.services.feedback_store import store_feedback
from app.services.preprocessing import normalize_text, parse_messages
from app.services.provider_router import extract_with_selected_provider, provider_name, selected_vision_model

router = APIRouter()


@router.post("/api/v1/analyze/extracted", response_model=AnalysisResponse)
@router.post("/api/v1/analyze/text", response_model=AnalysisResponse)
async def analyze_text(payload: TextAnalysisRequest, request: Request, settings: Settings = Depends(get_settings)) -> AnalysisResponse:
    if not payload.consent_confirmed:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Explicit consent is required.")
    normalized = normalize_text(payload.conversation)
    if len(normalized) < 20:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Conversation is too short to analyze.")
    if len(payload.conversation) > settings.max_conversation_characters:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Conversation exceeds the configured size limit.")
    messages = parse_messages(normalized)
    if len(messages) < 2:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Provide at least two speaker-separated messages.")
    return await analyze(messages, settings, payload.save_result)


@router.post("/api/v1/extract/images", response_model=ImageExtractionResponse)
async def extract_images(files: list[UploadFile] = File(...), settings: Settings = Depends(get_settings)) -> ImageExtractionResponse:
    selected = provider_name(settings)
    configured = (selected == "gemini" and settings.gemini_api_key and settings.gemini_vision_model) or (selected == "qwen" and settings.qwen_api_key and settings.qwen_vision_model)
    if not settings.enable_screenshot_analysis or not configured:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Screenshot extraction requires an enabled, configured vision model. You can paste the conversation manually instead.")
    if not files or len(files) > settings.max_image_count:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"Upload between 1 and {settings.max_image_count} screenshots.")
    max_bytes = settings.max_image_size_mb * 1024 * 1024
    try:
        with tempfile.TemporaryDirectory(prefix="trustguard-images-") as temporary_directory:
            paths: list[str] = []
            mime_types: list[str] = []
            for upload in files:
                data, mime, safe_extension = await validate_upload(upload, max_bytes, settings.max_image_dimension)
                generated_path = Path(temporary_directory) / f"{uuid4().hex}{safe_extension}"
                generated_path.write_bytes(data)
                paths.append(str(generated_path))
                mime_types.append(mime)
            extraction = await extract_with_selected_provider(paths, mime_types, settings)
            if extraction is None:
                raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Vision extraction failed. No text was fabricated; retry or paste the conversation manually.")
            messages = [ExtractedMessage(id=f"m{index}", speaker=message.speaker, text=message.text) for index, message in enumerate(extraction.messages, 1)]
            return ImageExtractionResponse(messages=messages, extraction_confidence=extraction.extraction_confidence, uncertainties=extraction.uncertainties, model_version=selected_vision_model(settings))
    except ImageValidationError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc


@router.post("/api/v1/feedback", response_model=FeedbackResponse)
async def submit_feedback(payload: FeedbackRequest, settings: Settings = Depends(get_settings)) -> FeedbackResponse:
    try:
        timestamp = store_feedback(payload, settings.feedback_database_path)
        return FeedbackResponse(accepted=True, timestamp=timestamp)
    except (OSError, sqlite3.Error) as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Feedback could not be stored; analysis remains unaffected.") from exc
