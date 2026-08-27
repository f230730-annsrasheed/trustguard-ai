from app.config import Settings
from app.schemas.analysis import Message, ModelAnalysis, ModelVisionExtraction
from app.services.gemini_client import analyze_with_gemini, extract_images_with_gemini
from app.services.qwen_client import analyze_with_qwen, extract_images_with_qwen


def provider_name(settings: Settings) -> str:
    return settings.ai_provider.strip().lower()


async def analyze_with_selected_provider(messages: list[Message], settings: Settings) -> ModelAnalysis | None:
    selected = provider_name(settings)
    if selected == "gemini":
        return await analyze_with_gemini(messages, settings)
    if selected == "qwen":
        return await analyze_with_qwen(messages, settings)
    return None


async def extract_with_selected_provider(image_paths: list[str], mime_types: list[str], settings: Settings) -> ModelVisionExtraction | None:
    selected = provider_name(settings)
    if selected == "gemini":
        return await extract_images_with_gemini(image_paths, mime_types, settings)
    if selected == "qwen":
        return await extract_images_with_qwen(image_paths, mime_types, settings)
    return None


def selected_text_model(settings: Settings) -> str:
    if provider_name(settings) == "gemini":
        return settings.gemini_text_model
    if provider_name(settings) == "qwen":
        return settings.qwen_text_model
    return "not-used"


def selected_vision_model(settings: Settings) -> str:
    if provider_name(settings) == "gemini":
        return settings.gemini_vision_model
    if provider_name(settings) == "qwen":
        return settings.qwen_vision_model
    return "not-used"
