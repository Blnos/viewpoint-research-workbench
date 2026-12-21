"""Synthetic HTTP tests for the Tongyi (DashScope) API provider. No real network calls."""

import hashlib
import json
import time

import httpx
import pytest

from viewpoint_archive.provider import (
    CodexProvider,
    ModelFailure,
    TongyiProvider,
    build_provider,
    cache_model_id,
    make_prompt,
    normalize_model_options,
    provider_for_spec,
)

SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}}}
PNG = b"\x89PNG\r\n\x1a\n" + b"synthetic-chart-bytes"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in ("DASHSCOPE_API_KEY", "VIEWPOINT_TONGYI_MODEL", "VIEWPOINT_TONGYI_VISION_MODEL",
                "VIEWPOINT_TONGYI_BASE_URL", "VIEWPOINT_REASONING_EFFORT",
                "VIEWPOINT_CALL_TIMEOUT", "VIEWPOINT_CHART_TIMEOUT"):
        monkeypatch.delenv(key, raising=False)


def make_provider(handler, **kwargs):
    return TongyiProvider(api_key="test-key", transport=httpx.MockTransport(handler), **kwargs)


def ok_response(result):
    return httpx.Response(200, json={
        "choices": [{"message": {"content": json.dumps(result, ensure_ascii=False)}}],
        "usage": {"total_tokens": 5},
    })


def test_propose_success_writes_bounded_ledger(tmp_path):
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("Authorization")
        seen["body"] = json.loads(request.content)
        return ok_response({"answer": "ok"})

    provider = make_provider(handler)
    payload = {"text": "资料"}
    call_dir = tmp_path / "calls" / "000001"
    result = provider.propose("extract", payload, SCHEMA, call_dir,
                              time.monotonic() + 30, lambda: False)
    assert result == {"answer": "ok"}
    assert seen["url"].endswith("/compatible-mode/v1/chat/completions")
    assert seen["auth"] == "Bearer test-key"
    assert seen["body"]["model"] == "qwen-max"
    assert seen["body"]["response_format"] == {"type": "json_object"}
    wire_text = seen["body"]["messages"][0]["content"][-1]["text"]
    assert wire_text.startswith(make_prompt("extract", payload))
    assert "JSON Schema" in wire_text
    status = json.loads((call_dir / "status.json").read_text(encoding="utf-8"))
    assert status["status"] == "received" and status["provider"] == "tongyi"
    assert status["model"] == "qwen-max" and status["usage"] == {"total_tokens": 5}
    assert json.loads((call_dir / "result.json").read_text(encoding="utf-8")) == {"answer": "ok"}
    assert (call_dir / "input.txt").read_text(encoding="utf-8") == make_prompt("extract", payload)
    events = [json.loads(line) for line in
              (call_dir / "events.jsonl").read_text(encoding="utf-8").splitlines() if line]
    assert events[0]["type"] == "response" and events[0]["status_code"] == 200
    # The API key must never be persisted in call artifacts.
    for name in ("status.json", "events.jsonl", "input.txt", "schema.json", "result.json"):
        assert "test-key" not in (call_dir / name).read_text(encoding="utf-8")


def test_missing_api_key_is_unavailable(tmp_path, monkeypatch):
    monkeypatch.delenv("DASHSCOPE_API_KEY", raising=False)
    provider = TongyiProvider()
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "x"}, SCHEMA, tmp_path / "calls" / "c",
                         time.monotonic() + 5, lambda: False)
    assert failure.value.status == "unavailable"
    assert "DASHSCOPE_API_KEY" in str(failure.value)


def test_http_error_is_provider_error_and_recorded(tmp_path):
    def handler(request):
        return httpx.Response(429, json={"error": {"message": "rate limited"}})

    provider = make_provider(handler)
    call_dir = tmp_path / "calls" / "000002"
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "x"}, SCHEMA, call_dir,
                         time.monotonic() + 5, lambda: False)
    assert failure.value.status == "provider_error"
    assert "429" in str(failure.value)
    status = json.loads((call_dir / "status.json").read_text(encoding="utf-8"))
    assert status["status"] == "provider_error"


def test_non_json_content_is_invalid_output(tmp_path):
    def handler(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": "不是JSON"}}]})

    provider = make_provider(handler)
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "x"}, SCHEMA, tmp_path / "calls" / "c",
                         time.monotonic() + 5, lambda: False)
    assert failure.value.status == "invalid_output"


def test_transport_timeout_maps_to_timeout_status(tmp_path):
    def handler(request):
        raise httpx.ConnectTimeout("simulated connect timeout", request=request)

    provider = make_provider(handler)
    call_dir = tmp_path / "calls" / "000003"
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "x"}, SCHEMA, call_dir,
                         time.monotonic() + 5, lambda: False)
    assert failure.value.status == "timeout"
    status = json.loads((call_dir / "status.json").read_text(encoding="utf-8"))
    assert status["status"] == "timeout"


def test_cached_response_requires_identical_prompt_schema_and_model(tmp_path):
    def handler(request):
        return ok_response({"answer": "cached"})

    provider = make_provider(handler)
    payload = {"text": "资料"}
    calls_dir = tmp_path / "calls"
    provider.propose("extract", payload, SCHEMA, calls_dir / "000001",
                     time.monotonic() + 30, lambda: False)
    hit = provider.cached_response("extract", payload, SCHEMA, calls_dir)
    assert hit is not None and hit[0] == {"answer": "cached"} and hit[1] == "000001"
    assert provider.cached_response("extract", {"text": "变了"}, SCHEMA, calls_dir) is None
    assert provider.cached_response("extract", payload, {"type": "array"}, calls_dir) is None
    other = make_provider(handler, model="qwen-plus")
    assert other.cached_response("extract", payload, SCHEMA, calls_dir) is None


def test_chart_task_uses_vision_model_and_base64_image_parts(tmp_path):
    root = tmp_path
    previews = root / "chart-previews"
    previews.mkdir()
    image = previews / "chart-1.png"
    image.write_bytes(PNG)
    digest = hashlib.sha256(PNG).hexdigest()
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return ok_response({"schema_version": "chart-reading-v2", "observations": []})

    provider = make_provider(handler)
    payload = {
        "charts": [{"chart_id": "chart-1"}],
        "images": [{"image_sha256": digest}],
        "_images": [{"path": str(image), "sha256": digest}],
    }
    call_dir = root / "calls" / "000001"
    result = provider.propose("chart", payload, SCHEMA, call_dir,
                              time.monotonic() + 30, lambda: False)
    assert result["schema_version"] == "chart-reading-v2"
    assert seen["body"]["model"] == "qwen-vl-max"
    parts = seen["body"]["messages"][0]["content"]
    assert parts[0]["type"] == "image_url"
    assert parts[0]["image_url"]["url"].startswith("data:image/png;base64,")
    status = json.loads((call_dir / "status.json").read_text(encoding="utf-8"))
    assert status["model"] == "qwen-vl-max" and status["prompt_version"] == "chart-reading-v2"
    hit = provider.cached_response("chart", payload, SCHEMA, root / "calls")
    assert hit is not None and hit[1] == "000001"


def test_backend_registration_and_routing(monkeypatch):
    assert normalize_model_options({"model_provider": "tongyi"}) == {"model_provider": "tongyi"}
    with pytest.raises(ValueError):
        normalize_model_options({"model_provider": "unknown"})
    provider = build_provider("tongyi")
    assert isinstance(provider, TongyiProvider)
    assert cache_model_id(provider) == "tongyi:qwen-max"
    routed = provider_for_spec(CodexProvider(model="m", executable=None),
                               {"model_provider": "tongyi"})
    assert isinstance(routed, TongyiProvider)
    kept = provider_for_spec(CodexProvider(model="m", executable=None),
                             {"model_provider": "codex"})
    assert isinstance(kept, CodexProvider)
