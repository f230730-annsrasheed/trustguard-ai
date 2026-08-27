import json
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TrustGuard AI"
    ai_provider: str = "gemini"
    ai_fallback_provider: str = "rules"
    gemini_api_key: str = ""
    gemini_text_model: str = ""
    gemini_vision_model: str = ""
    qwen_api_key: str = ""
    qwen_base_url: str = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    qwen_text_model: str = "qwen-plus"
    qwen_vision_model: str = "qwen-vl-plus"
    model_timeout_seconds: int = Field(30, ge=5, le=120)
    max_conversation_characters: int = Field(50_000, ge=1_000, le=200_000)
    max_image_size_mb: int = Field(8, ge=1, le=20)
    max_image_count: int = Field(5, ge=1, le=10)
    max_image_dimension: int = Field(8000, ge=256, le=20000)
    cors_origins: str = "http://localhost:5173"
    enable_screenshot_analysis: bool = False
    data_retention_minutes: int = 0
    feedback_database_path: str = "feedback.db"
    rate_limit_requests: int = Field(20, ge=1, le=1000)
    rate_limit_window_seconds: int = Field(60, ge=1, le=3600)
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        value = self.cors_origins.strip()
        if value.startswith("["):
            try:
                return [str(item).strip() for item in json.loads(value)]
            except json.JSONDecodeError:
                value = value.strip("[]")
        return [item.strip() for item in value.split(",") if item.strip()]

    @property
    def selected_provider_key_present(self) -> bool:
        if self.ai_provider == "gemini":
            return bool(self.gemini_api_key and self.gemini_text_model)
        if self.ai_provider == "qwen":
            return bool(self.qwen_api_key and self.qwen_text_model)
        return False


@lru_cache
def get_settings() -> Settings:
    return Settings()
