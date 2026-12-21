import json
import os
import subprocess
import sys
import time

import pytest

from viewpoint_archive.provider import CodexProvider, ModelFailure, _stop_process, make_prompt


def test_strict_output_schema_requires_nested_default_fields_without_mutating_python_model():
    from viewpoint_archive.analysis_planning import SelectedExtraction
    from viewpoint_archive.provider import _strict_schema

    original = SelectedExtraction.model_json_schema()
    strict = _strict_schema(original)
    point = strict["$defs"]["SelectedPoint"]
    assert set(point["required"]) == set(point["properties"])
    assert "rationale" in point["required"]
    assert "default" not in point["properties"]["rationale"]
    assert "rationale" not in original["$defs"]["SelectedPoint"]["required"]
    assert _strict_schema(strict) == strict
    literal = {"type": "object", "properties": {"default": {"type": "string", "default": "x"}}}
    assert _strict_schema(literal)["required"] == ["default"]


def test_model_failure_surfaces_json_event_error_when_stderr_is_empty():
    from viewpoint_archive.provider import _failure_message

    message = json.dumps({"error": {"code": "invalid_json_schema", "message": "required must include rationale"}})
    events = [{"type": "turn.failed", "error": {"message": message}}]
    assert "required must include rationale" in _failure_message(events)
    assert "events.jsonl" in _failure_message([])


def test_every_model_task_has_closed_objects_and_all_declared_fields_are_required():
    from viewpoint_archive import archive
    from viewpoint_archive.provider import _strict_schema

    def check(node):
        if isinstance(node, list):
            for item in node:
                check(item)
        elif isinstance(node, dict):
            if node.get("type") == "object":
                assert node.get("additionalProperties") is False
                assert set(node.get("required", [])) == set(node.get("properties", {}))
            for value in node.values():
                check(value)

    for model in (archive.SelectedExtraction, archive.Extraction, archive.Alignment,
                  archive.ChartReview, archive.Revision, archive.Assessments):
        check(_strict_schema(model.model_json_schema()))


def test_cached_extraction_requires_identical_model_prompt_schema_and_input(tmp_path):
    folder = tmp_path / "000001"
    folder.mkdir()
    payload, schema = {"text": "original source"}, {"type": "object"}
    (folder / "status.json").write_text(json.dumps({"status": "received", "model": "test", "task": "extract"}))
    (folder / "schema.json").write_text(json.dumps(schema))
    (folder / "input.txt").write_text(make_prompt("extract", payload), encoding="utf-8")
    (folder / "result.json").write_text('{"viewpoints": [], "limitations": []}')
    provider = CodexProvider(model="test", executable="unavailable")
    assert provider.cached_extraction(payload, schema, tmp_path)[1] == "000001"
    assert provider.cached_extraction({"text": "changed"}, schema, tmp_path) is None
    assert provider.cached_extraction(payload, {"type": "array"}, tmp_path) is None
    assert CodexProvider(model="other").cached_extraction(payload, schema, tmp_path) is None
    (folder / "input.txt").write_text("different instructions", encoding="utf-8")
    assert provider.cached_extraction(payload, schema, tmp_path) is None


def test_deadline_includes_large_prompt_delivery(tmp_path, monkeypatch):
    original = subprocess.Popen

    def sleeping_process(command, **kwargs):
        return original([sys.executable, "-c", "import time; time.sleep(30)"], **kwargs)

    monkeypatch.setattr(subprocess, "Popen", sleeping_process)
    provider = CodexProvider(executable=sys.executable)
    started = time.monotonic()
    # Mock only process-tree termination so taskkill itself is not replaced by the factory above.
    monkeypatch.setattr("viewpoint_archive.provider._stop_process", lambda p: (p.kill(), p.wait(timeout=3)))
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "资料" * 250_000}, {}, tmp_path / "call",
                         time.monotonic() + 0.1, lambda: False)
    assert failure.value.status == "timeout"
    assert time.monotonic() - started < 3
    assert (tmp_path / "call" / "status.json").exists()


def test_locked_stdout_cleanup_preserves_timeout_status_and_diagnostics(tmp_path, monkeypatch):
    from pathlib import Path

    original_popen, original_unlink = subprocess.Popen, Path.unlink

    def sleeping_process(command, **kwargs):
        return original_popen([sys.executable, "-c", "import time; time.sleep(30)"], **kwargs)

    def locked_stdout(path, *args, **kwargs):
        if path.name == "stdout.tmp":
            raise PermissionError("simulated Windows file handle still open")
        return original_unlink(path, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", sleeping_process)
    monkeypatch.setattr(Path, "unlink", locked_stdout)
    monkeypatch.setattr("viewpoint_archive.provider._stop_process", lambda p: (p.kill(), p.wait(timeout=3)))
    provider = CodexProvider(executable=sys.executable)
    with pytest.raises(ModelFailure) as failure:
        provider.propose("extract", {"text": "test"}, {}, tmp_path / "locked-call",
                         time.monotonic() + 0.15, lambda: False)
    assert failure.value.status == "timeout"
    status = json.loads((tmp_path / "locked-call/status.json").read_text(encoding="utf-8"))
    assert status["status"] == "timeout" and status["cleanup_warning"]
    assert (tmp_path / "locked-call/stdout.tmp").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows process-tree behavior")
def test_windows_cancel_terminates_child_process(tmp_path):
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    marker = tmp_path / "child.pid"
    script = tmp_path / "parent.py"
    script.write_text("import subprocess,sys,time\nfrom pathlib import Path\n"
        f"p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])\n"
        f"Path({str(marker)!r}).write_text(str(p.pid))\ntime.sleep(30)\n", encoding="utf-8")
    parent = subprocess.Popen([sys.executable, str(script)], creationflags=subprocess.CREATE_NO_WINDOW)
    handle = None
    try:
        deadline = time.monotonic() + 5
        while not marker.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        assert marker.exists()
        handle = kernel.OpenProcess(0x1000, False, int(marker.read_text()))
        assert handle
        _stop_process(parent)
        assert parent.poll() is not None
        code = wintypes.DWORD()
        assert kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        assert code.value != 259  # STILL_ACTIVE
    finally:
        if parent.poll() is None:
            _stop_process(parent)
        if handle:
            kernel.CloseHandle(handle)


def test_codex_relay_overrides_opt_in_key_guard_and_no_key_on_command_line(monkeypatch):
    import pytest

    from viewpoint_archive.provider import codex_relay_overrides

    monkeypatch.delenv("VIEWPOINT_CODEX_BASE_URL", raising=False)
    assert codex_relay_overrides() == []
    monkeypatch.setenv("VIEWPOINT_CODEX_BASE_URL", "https://relay.example/v1")
    monkeypatch.delenv("VIEWPOINT_CODEX_API_KEY", raising=False)
    with pytest.raises(ModelFailure):
        codex_relay_overrides()
    monkeypatch.setenv("VIEWPOINT_CODEX_API_KEY", "sk-secret")
    args = codex_relay_overrides()
    joined = " ".join(args)
    assert args[0] == "-c" and 'model_provider="viewpoint-relay"' in args[1]
    assert 'base_url = "https://relay.example/v1"' in joined
    assert 'wire_api = "responses"' in joined
    assert 'env_key = "VIEWPOINT_CODEX_API_KEY"' in joined
    assert "sk-secret" not in joined


def test_native_codex_preferred_over_npm_cmd_shim(tmp_path, monkeypatch):
    from viewpoint_archive.provider import _native_codex_beside_shim, resolve_codex_executable

    shim = tmp_path / "codex.cmd"
    shim.write_text("@echo off", encoding="utf-8")
    native = (tmp_path / "node_modules" / "@openai" / "codex" / "node_modules"
              / "@openai" / "codex-win32-x64" / "vendor" / "x86_64-pc-windows-msvc"
              / "bin" / "codex.exe")
    native.parent.mkdir(parents=True)
    native.write_bytes(b"MZ")
    assert _native_codex_beside_shim(str(shim)) == str(native.resolve())
    assert _native_codex_beside_shim(str(native)) is None
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.delenv("VIEWPOINT_CODEX_EXECUTABLE", raising=False)
    assert resolve_codex_executable() == str(native.resolve())


def test_codex_timeout_scale_and_relay_aware_defaults(monkeypatch):
    for var in ("VIEWPOINT_CODEX_TIMEOUT_SCALE", "VIEWPOINT_CALL_TIMEOUT",
                "VIEWPOINT_CHART_TIMEOUT", "VIEWPOINT_CODEX_BASE_URL"):
        monkeypatch.delenv(var, raising=False)
    provider = CodexProvider(model="test", executable="fake")
    assert provider.timeout_scale == 2.0
    assert (provider.call_timeout, provider.chart_timeout) == (75.0, 180.0)
    monkeypatch.setenv("VIEWPOINT_CODEX_BASE_URL", "https://relay.example/v1")
    relay_provider = CodexProvider(model="test", executable="fake")
    assert (relay_provider.call_timeout, relay_provider.chart_timeout) == (300.0, 300.0)
    monkeypatch.setenv("VIEWPOINT_CALL_TIMEOUT", "120")
    assert CodexProvider(model="test", executable="fake").call_timeout == 120.0
    monkeypatch.setenv("VIEWPOINT_CODEX_TIMEOUT_SCALE", "0.5")
    with pytest.raises(ValueError):
        CodexProvider(model="test", executable="fake")


def test_call_deadline_scales_with_provider_timeout_scale(tmp_path, monkeypatch):
    from viewpoint_archive.archive import RunArchive
    from viewpoint_archive.domain import Record

    monkeypatch.delenv("VIEWPOINT_CODEX_BASE_URL", raising=False)
    monkeypatch.delenv("VIEWPOINT_CALL_TIMEOUT", raising=False)

    class _Out(Record):
        tag: str

    class _RecordingCodex(CodexProvider):
        def __init__(self):
            super().__init__(model="test", executable="fake", reasoning_effort="low")
            self.windows: list[float] = []

        def propose(self, task, payload, schema, output_dir, deadline, cancelled, *, reasoning_effort=None):
            self.windows.append(deadline - time.monotonic())
            return {"tag": task}

    provider = _RecordingCodex()
    provider.timeout_scale = 2.0
    archive = RunArchive(tmp_path / "archive", provider=provider)
    with archive._db() as db:
        db.execute("INSERT INTO runs(id,request_id,spec,budget_root,status) VALUES(?,?,?,?,?)",
                   ("run-1", "req-1", json.dumps({"mode": "research"}), "run-1", "running"))
    snap = {"id": "run-1", "status": "running", "analysis_spec": {"mode": "research"}}
    archive._call(snap, "extract", {"text": "A"}, _Out, time.monotonic() + 3600)
    assert 230 <= provider.windows[-1] <= 240
    provider.timeout_scale = 1.0
    archive._call(snap, "extract", {"text": "B"}, _Out, time.monotonic() + 3600)
    assert 110 <= provider.windows[-1] <= 120
