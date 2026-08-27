import pytest

from app.config import Settings
from app.schemas.analysis import ModelAnalysis
from app.services import analysis
from app.services.preprocessing import parse_messages


CONVERSATION = "A: You are my soulmate and I love you\nB: Can we video call?\nA: Can't video call, camera broken\nA: Do you have savings or crypto?\nA: I trade crypto with guaranteed profit\nA: Use my investment app today only"


@pytest.mark.asyncio
async def test_rule_fallback_preserves_deterministic_score(monkeypatch):
    messages = parse_messages(CONVERSATION)
    async def unavailable(*args): return None
    monkeypatch.setattr(analysis, "analyze_with_selected_provider", unavailable)
    fallback = await analysis.analyze(messages, Settings(ai_provider="gemini", gemini_api_key="test", gemini_text_model="test"), False)
    rules = await analysis.analyze(messages, Settings(ai_provider="rules"), False)
    assert fallback.risk_score == rules.risk_score
    assert fallback.risk_band == rules.risk_band
    assert fallback.metadata.analysis_mode == "rule-based"


@pytest.mark.asyncio
async def test_hybrid_requires_validated_model_contribution(monkeypatch):
    messages = parse_messages(CONVERSATION)
    async def empty(*args): return ModelAnalysis(overall_confidence=.8, signals=[], uncertainties=[])
    monkeypatch.setattr(analysis, "analyze_with_selected_provider", empty)
    result = await analysis.analyze(messages, Settings(ai_provider="gemini", gemini_api_key="test", gemini_text_model="test"), False)
    assert result.metadata.analysis_mode == "rule-based"
    assert result.metadata.model_version == "not-used"
