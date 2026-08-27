from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.taxonomy import TAXONOMY


class TextAnalysisRequest(BaseModel):
    conversation: str
    consent_confirmed: bool
    save_result: bool = False


class Message(BaseModel):
    id: str
    speaker: str
    timestamp: str | None = None
    text: str
    redacted_text: str


class ModelSignal(BaseModel):
    type: str
    severity: int = Field(ge=1, le=5)
    confidence: float = Field(ge=0, le=1)
    evidence_message_ids: list[str] = Field(min_length=1)
    reason: str = Field(min_length=3, max_length=500)
    alternative_explanation: str = Field(default="Context may be incomplete.", max_length=500)

    @field_validator("type")
    @classmethod
    def known_signal(cls, value: str) -> str:
        if value not in TAXONOMY:
            raise ValueError("Unknown signal type")
        return value


class ModelAnalysis(BaseModel):
    overall_confidence: float = Field(ge=0, le=1)
    signals: list[ModelSignal] = Field(default_factory=list)
    stage: str = "insufficient_evidence"
    uncertainties: list[str] = Field(default_factory=list)


class VisionMessage(BaseModel):
    speaker: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=1, max_length=5000)


class ModelVisionExtraction(BaseModel):
    messages: list[VisionMessage] = Field(min_length=1)
    extraction_confidence: float = Field(ge=0, le=1)
    uncertainties: list[str] = Field(default_factory=list)


class ExtractedMessage(BaseModel):
    id: str
    speaker: str
    text: str


class ImageExtractionResponse(BaseModel):
    messages: list[ExtractedMessage]
    extraction_confidence: float
    uncertainties: list[str]
    temporary_files_deleted: bool = True
    model_version: str


class FeedbackRequest(BaseModel):
    analysis_id: UUID
    usefulness: Literal["yes", "no"]
    expected_risk: Literal["too_low", "reasonable", "too_high"]
    current_risk_band: Literal["Low", "Medium", "High", "Critical"]
    comment: str = Field(default="", max_length=500)

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, value: str) -> str:
        value = value.strip()
        if any(ord(character) < 32 and character not in "\n\t" for character in value):
            raise ValueError("Comment contains unsupported control characters")
        return value


class FeedbackResponse(BaseModel):
    accepted: bool
    timestamp: datetime


class SignalResult(ModelSignal):
    title: str
    description: str
    why_it_matters: str
    sources: list[Literal["rules", "gemini", "qwen"]]


class TimelineEvent(BaseModel):
    stage: str
    title: str
    message_id: str
    summary: str


class AnalysisMetadata(BaseModel):
    analysis_mode: Literal["hybrid", "rule-based"]
    model_version: str
    prompt_version: str
    retention_status: str
    processed_message_count: int
    model_attempted: bool = False


class AnalysisResponse(BaseModel):
    analysis_id: str
    risk_score: int
    risk_band: Literal["Low", "Medium", "High", "Critical"]
    overall_confidence: float
    top_concerns: list[str]
    signals: list[SignalResult]
    evidence_messages: list[Message]
    timeline: list[TimelineEvent]
    uncertainties: list[str]
    recommended_actions: list[str]
    scoring_factors: list[str]
    disclaimer: str
    metadata: AnalysisMetadata
