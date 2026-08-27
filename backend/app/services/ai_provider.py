import json
from typing import Any, Protocol

from pydantic import ValidationError

from app.config import Settings
from app.schemas.analysis import Message, ModelAnalysis, ModelSignal, ModelVisionExtraction


class AIProvider(Protocol):
    """Provider-neutral boundary for contextual analysis."""

    async def text_analysis(self, messages: list[Message], settings: Settings) -> ModelAnalysis | None: ...

    async def extract_messages_from_images(self, image_paths: list[str], mime_types: list[str], settings: Settings) -> ModelVisionExtraction | None: ...


def validate_analysis_payload(payload: str | dict[str, Any], messages: list[Message]) -> ModelAnalysis:
    """Validate findings individually so one unsafe finding cannot poison safe output."""
    raw = json.loads(payload) if isinstance(payload, str) else payload
    if not isinstance(raw, dict):
        raise ValueError("Model analysis must be an object")
    valid_ids = {message.id for message in messages}
    accepted: list = []
    seen_types: set[str] = set()
    used_evidence: dict[str, set[str]] = {}
    for candidate in raw.get("signals", []):
        try:
            signal = ModelSignal.model_validate(candidate)
        except (ValidationError, TypeError):
            continue
        evidence = signal.evidence_message_ids
        if signal.type in seen_types or len(evidence) != len(set(evidence)) or not set(evidence).issubset(valid_ids):
            continue
        # Same-type findings are duplicates; exact evidence overlap across types remains
        # available only when each independently names a supported taxonomy signal.
        if used_evidence.get(signal.type, set()).intersection(evidence):
            continue
        seen_types.add(signal.type)
        used_evidence[signal.type] = set(evidence)
        accepted.append(signal)
    envelope = {
        "overall_confidence": raw.get("overall_confidence"),
        "signals": accepted,
        "stage": raw.get("stage", "insufficient_evidence"),
        "uncertainties": raw.get("uncertainties", []),
    }
    return ModelAnalysis.model_validate(envelope)
