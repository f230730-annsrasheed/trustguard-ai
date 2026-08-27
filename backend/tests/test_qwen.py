import httpx
import pytest

from app.config import Settings
from app.services.preprocessing import parse_messages
from app.services.qwen_client import analyze_with_qwen


@pytest.mark.asyncio
async def test_missing_key_falls_back():
    assert await analyze_with_qwen(parse_messages("A: Hello\nB: Hi there"), Settings(qwen_api_key="")) is None


@pytest.mark.asyncio
async def test_malformed_qwen_json_retries_then_falls_back(monkeypatch):
    calls = 0
    async def fake_post(*args, **kwargs):
        nonlocal calls
        calls += 1
        return httpx.Response(200, json={"choices": [{"message": {"content": "not-json"}}]}, request=httpx.Request("POST", "https://example.test"))
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    result = await analyze_with_qwen(parse_messages("A: Hello\nB: Hi there"), Settings(qwen_api_key="safe-test-value", qwen_base_url="https://example.test"))
    assert result is None
    assert calls == 2


@pytest.mark.asyncio
async def test_invented_evidence_is_removed(monkeypatch):
    payload = '{"overall_confidence":0.8,"signals":[{"type":"isolation","severity":4,"confidence":0.9,"evidence_message_ids":["m99"],"reason":"Secrecy request"}],"stage":"rapport","uncertainties":[]}'
    async def fake_post(*args, **kwargs):
        return httpx.Response(200, json={"choices": [{"message": {"content": payload}}]}, request=httpx.Request("POST", "https://example.test"))
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    result = await analyze_with_qwen(parse_messages("A: Hello\nB: Hi there"), Settings(qwen_api_key="safe-test-value", qwen_base_url="https://example.test"))
    assert result is not None and result.signals == []
