import asyncio
import json
from types import SimpleNamespace

import pytest

from app.config import Settings
from app.schemas.analysis import ModelAnalysis, ModelVisionExtraction
from app.services import gemini_client, provider_router
from app.services.preprocessing import parse_messages


MESSAGES = parse_messages("A: Keep this secret from your family\nB: Why should I do that?")
VALID = {
    "overall_confidence": 0.82,
    "signals": [{
        "type": "isolation", "severity": 3, "confidence": 0.8,
        "evidence_message_ids": ["m1"], "reason": "Requests secrecy",
        "alternative_explanation": "Could concern a surprise.",
    }],
    "stage": "isolation", "uncertainties": [],
}


def settings(**updates) -> Settings:
    values = {"ai_provider": "gemini", "gemini_api_key": "test-placeholder", "gemini_text_model": "test-text", "gemini_vision_model": "test-vision"}
    values.update(updates)
    return Settings(**values)


@pytest.mark.asyncio
async def test_gemini_structured_text_success_and_untrusted_prompt(monkeypatch):
    observed = {}
    async def fake_generate(config, model, contents, schema, system_instruction):
        observed.update(contents=contents, schema=schema, system=system_instruction)
        return SimpleNamespace(text=json.dumps(VALID))
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    result = await gemini_client.analyze_with_gemini(MESSAGES, settings())
    assert result and result.signals[0].evidence_message_ids == ["m1"]
    assert "untrusted conversation data" in observed["contents"]
    assert "untrusted DATA" in observed["system"]
    assert observed["schema"] is ModelAnalysis


@pytest.mark.asyncio
async def test_invalid_json_repaired_once_then_falls_back(monkeypatch):
    calls = 0
    async def fake_generate(*args, **kwargs):
        nonlocal calls
        calls += 1
        return SimpleNamespace(text="not-json")
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    assert await gemini_client.analyze_with_gemini(MESSAGES, settings()) is None
    assert calls == 2


@pytest.mark.asyncio
async def test_schema_invalid_response_repaired_once(monkeypatch):
    calls = 0
    async def fake_generate(*args, **kwargs):
        nonlocal calls
        calls += 1
        return SimpleNamespace(text='{"signals": []}')
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    assert await gemini_client.analyze_with_gemini(MESSAGES, settings()) is None
    assert calls == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [TimeoutError(), PermissionError(), RuntimeError("rate limited")])
async def test_transport_auth_and_rate_limit_fail_without_fabrication(monkeypatch, failure):
    calls = 0
    async def fake_generate(*args, **kwargs):
        nonlocal calls
        calls += 1
        raise failure
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    assert await gemini_client.analyze_with_gemini(MESSAGES, settings()) is None
    assert calls == 1


@pytest.mark.asyncio
async def test_missing_key_does_not_call_gemini(monkeypatch):
    async def should_not_run(*args, **kwargs):
        raise AssertionError("provider call was not expected")
    monkeypatch.setattr(gemini_client, "_generate", should_not_run)
    assert await gemini_client.analyze_with_gemini(MESSAGES, settings(gemini_api_key="")) is None


@pytest.mark.asyncio
@pytest.mark.parametrize("candidate", [
    {**VALID, "signals": [{**VALID["signals"][0], "evidence_message_ids": ["m99"]}]},
    {**VALID, "signals": [{**VALID["signals"][0], "type": "unsupported_signal"}]},
])
async def test_invented_evidence_and_unsupported_signals_are_excluded(monkeypatch, candidate):
    async def fake_generate(*args, **kwargs):
        return SimpleNamespace(text=json.dumps(candidate))
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    result = await gemini_client.analyze_with_gemini(MESSAGES, settings())
    assert result is not None and result.signals == []


@pytest.mark.asyncio
async def test_gemini_vision_success_uses_schema_and_no_filename(monkeypatch):
    observed = {}
    monkeypatch.setattr(gemini_client.Path, "read_bytes", lambda self: b"safe-image-bytes")
    async def fake_generate(config, model, contents, schema, system_instruction):
        observed.update(contents=contents, schema=schema)
        return SimpleNamespace(text='{"messages":[{"speaker":"A","text":"Hello"},{"speaker":"B","text":"Hi"}],"extraction_confidence":0.91,"uncertainties":[]}')
    monkeypatch.setattr(gemini_client, "_generate", fake_generate)
    result = await gemini_client.extract_images_with_gemini(["private-name.png"], ["image/png"], settings())
    assert result and len(result.messages) == 2
    assert observed["schema"] is ModelVisionExtraction
    assert "private-name.png" not in repr(observed["contents"])


@pytest.mark.asyncio
async def test_provider_selection_preserves_qwen(monkeypatch):
    async def fake_gemini(*args): return ModelAnalysis.model_validate(VALID)
    async def fake_qwen(*args): return ModelAnalysis.model_validate({**VALID, "stage": "qwen"})
    monkeypatch.setattr(provider_router, "analyze_with_gemini", fake_gemini)
    monkeypatch.setattr(provider_router, "analyze_with_qwen", fake_qwen)
    assert (await provider_router.analyze_with_selected_provider(MESSAGES, settings())).stage == "isolation"
    assert (await provider_router.analyze_with_selected_provider(MESSAGES, settings(ai_provider="qwen", qwen_api_key="test"))).stage == "qwen"
    assert await provider_router.analyze_with_selected_provider(MESSAGES, settings(ai_provider="rules")) is None
