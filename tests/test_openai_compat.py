"""OpenAI-compatible backend tests — urllib is always monkeypatched; no live calls.

The ``openai_compat`` backend runs any model behind an OpenAI-shaped
``/chat/completions`` endpoint: OpenAI itself, xAI Grok, DeepSeek, Zhipu GLM,
Moonshot Kimi, OpenRouter, Together, or a local proxy. One backend, many
providers — the base URL and the API-key env var are configured, the cohort
just lists that provider's model ids with ``backend: openai_compat``.

These pin the request shape (endpoint, bearer auth, message roles, effort and
extra-body passthrough), the response parse, and fail-fast vs retry semantics.
"""

import io
import json
import urllib.error
import urllib.request

import pytest

import deseretbench.runner as R


def _oai_json(**over):
    d = {
        "id": "chatcmpl-abc",
        "object": "chat.completion",
        "model": "gpt-5-2026-01-15",     # providers often echo a dated snapshot
        "choices": [{"index": 0,
                     "message": {"role": "assistant", "content": "ANSWER: B"},
                     "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 120, "completion_tokens": 9,
                  "total_tokens": 129},
    }
    d.update(over)
    return d


class _Resp:
    def __init__(self, payload: dict):
        self._body = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _patch_http(monkeypatch, payloads, capture=None):
    calls = {"n": 0}

    def fake_urlopen(req, timeout=None):
        if capture is not None:
            capture["req"] = req
            capture["url"] = req.full_url
            capture["headers"] = dict(req.header_items())
            capture["body"] = json.loads(req.data.decode("utf-8"))
            capture["timeout"] = timeout
        i = min(calls["n"], len(payloads) - 1)
        calls["n"] += 1
        p = payloads[i]
        if isinstance(p, Exception):
            raise p
        return _Resp(p)

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(R.time, "sleep", lambda s: None)
    return calls


def _runner(tmp_path, **rc):
    cfg = {"runner": {"backend": "claude_cli", "max_retries": 3,
                      "retry_backoff_seconds": 0, **rc}}
    return R.Runner(cfg, cache_dir=tmp_path)


def _http_error(code, msg):
    return urllib.error.HTTPError(
        "https://api.openai.com/v1/chat/completions", code, "err", {},
        io.BytesIO(json.dumps({"error": {"message": msg}}).encode("utf-8")))


# --------------------------------------------------------------------------- #
# Response parsing
# --------------------------------------------------------------------------- #


def test_success_parses_fields(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    r = _runner(tmp_path).call("gpt-5", "sys", "prompt", "low",
                               backend="openai_compat")
    assert r.ok
    assert r.text == "ANSWER: B"
    assert r.backend == "openai_compat"
    assert r.input_tokens == 120 and r.output_tokens == 9
    assert r.stop_reason == "stop"
    assert cap["url"].endswith("/chat/completions")


def test_empty_content_is_error(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    _patch_http(monkeypatch, [_oai_json(choices=[{"index": 0, "message": {
        "role": "assistant", "content": ""}, "finish_reason": "stop"}])])
    r = _runner(tmp_path).call("gpt-5", "sys", "p", "low",
                               backend="openai_compat")
    assert not r.ok
    assert "empty result" in r.error


def test_served_provenance_verifies_dated_snapshot_and_rejects_fallback(monkeypatch, tmp_path):
    """Per-backend provenance verifier accepts OpenAI dated snapshots
    (gpt-5 -> gpt-5-2026-01-15) as 'verified', surfaces missing echoes as
    'unverified', and rejects genuine silent fallbacks (gpt-5 -> gpt-4o-mini)."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    r = _runner(tmp_path)
    _patch_http(monkeypatch, [_oai_json(model="gpt-5-2026-01-15")])
    res = r.call("gpt-5", "s", "p", "low", backend="openai_compat", use_cache=False)
    assert res.ok
    assert res.model_served == "gpt-5-2026-01-15"
    assert res.provider_model == "gpt-5-2026-01-15"
    assert res.provenance_status == "verified"
    assert res.served_all is None

    # Genuine silent fallback must be caught and rejected
    _patch_http(monkeypatch, [_oai_json(model="gpt-4o-mini")])
    bad = r.call("gpt-5", "s", "p", "low", backend="openai_compat", use_cache=False)
    assert not bad.ok
    assert bad.provenance_status == "mismatched"
    assert "served_mismatch" in (bad.error or "")

    # Missing model echo must surface as 'unverified', never masquerading as verified
    _patch_http(monkeypatch, [_oai_json(model=None)])
    unv = r.call("gpt-5", "s", "p", "low", backend="openai_compat", use_cache=False)
    assert unv.ok
    assert unv.provenance_status == "unverified"


# --------------------------------------------------------------------------- #
# Request shape: endpoint, auth, roles, effort + extra-body passthrough
# --------------------------------------------------------------------------- #


def test_request_shape_and_bearer_auth(monkeypatch, tmp_path):
    monkeypatch.setenv("MY_KEY", "sk-secret")
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    _runner(tmp_path, openai_base_url="https://api.x.ai/v1",
            openai_api_key_env="MY_KEY").call(
        "grok-5", "SYS", "USER PROMPT", "low", backend="openai_compat")
    assert cap["url"] == "https://api.x.ai/v1/chat/completions"
    # urllib title-cases header keys
    assert cap["headers"]["Authorization"] == "Bearer sk-secret"
    body = cap["body"]
    assert body["model"] == "grok-5"
    assert body["stream"] is False
    assert body["messages"][0] == {"role": "system", "content": "SYS"}
    assert body["messages"][1] == {"role": "user", "content": "USER PROMPT"}
    assert len(body["messages"]) == 2      # nothing beyond system + item reaches the model


def test_reasoning_effort_sent_only_when_enabled(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    # off by default: many providers 400 on an unknown reasoning_effort field.
    # use_cache=False so the two request shapes don't share a cache entry (the
    # effort-mapping toggle is run-level config, not part of the cache key).
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    _runner(tmp_path).call("gpt-5", "s", "p", "high", backend="openai_compat",
                           use_cache=False)
    assert "reasoning_effort" not in cap["body"]
    # on when the operator opts in
    cap2 = {}
    _patch_http(monkeypatch, [_oai_json(model="kimi-k3")], cap2)
    _runner(tmp_path, openai_map_effort=True).call(
        "gpt-5", "s", "p", "high", backend="openai_compat", use_cache=False)
    assert cap2["body"]["reasoning_effort"] == "high"


def test_extra_body_merged(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    _runner(tmp_path, openai_extra_body={"temperature": 0, "max_tokens": 2048}
            ).call("gpt-5", "s", "p", "low", backend="openai_compat")
    assert cap["body"]["temperature"] == 0
    assert cap["body"]["max_tokens"] == 2048


def test_missing_api_key_fails_fast(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    calls = _patch_http(monkeypatch, [_oai_json()])
    r = _runner(tmp_path).call("gpt-5", "s", "p", "low", backend="openai_compat")
    assert not r.ok
    assert R._is_permanent_error(r.error)
    assert calls["n"] == 0            # never even attempted the HTTP call


# --------------------------------------------------------------------------- #
# Errors: permanent vs transient
# --------------------------------------------------------------------------- #


def test_bad_key_fails_fast(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-bad")
    calls = _patch_http(monkeypatch, [_http_error(401, "Incorrect API key provided")])
    r = _runner(tmp_path).call("gpt-5", "s", "p", "low", backend="openai_compat")
    assert not r.ok
    assert R._is_permanent_error(r.error)
    assert calls["n"] == 1            # permanent — no retries burned


def test_unknown_model_fails_fast(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    calls = _patch_http(monkeypatch, [_http_error(404, "The model does not exist")])
    r = _runner(tmp_path).call("nope", "s", "p", "low", backend="openai_compat")
    assert not r.ok
    assert R._is_permanent_error(r.error)
    assert calls["n"] == 1


def test_rate_limit_is_transient(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    calls = _patch_http(monkeypatch, [_http_error(429, "Rate limit reached")])
    r = _runner(tmp_path, max_retries=3).call("gpt-5", "s", "p", "low",
                                              backend="openai_compat")
    assert not r.ok
    assert not R._is_permanent_error(r.error)
    assert calls["n"] == 3            # retried to exhaustion


# --------------------------------------------------------------------------- #
# Registration + cache separation
# --------------------------------------------------------------------------- #


def test_registered_and_cache_key_separated(monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    assert "openai_compat" in R._BACKENDS
    _patch_http(monkeypatch, [_oai_json(model="m")])
    rn = _runner(tmp_path)
    r1 = rn.call("m", "s", "p", "low", backend="openai_compat")
    assert r1.ok
    k_oai = R._cache_key("openai_compat", "m", "s", "p", "low", 0)
    k_cli = R._cache_key("claude_cli", "m", "s", "p", "low", 0)
    assert k_oai != k_cli
    assert (tmp_path / f"{k_oai}.json").exists()
    # replay from cache; no second HTTP call
    calls = _patch_http(monkeypatch, [AssertionError("must not be called")])
    r2 = rn.call("m", "s", "p", "low", backend="openai_compat")
    assert r2.cache_hit and r2.text == r1.text
    assert calls["n"] == 0


def test_outbound_headers_carry_no_project_name(monkeypatch, tmp_path):
    """Cloudflare-fronted gateways (OpenCode Zen/Go, others) answer 403 to
    urllib's default ``Python-urllib/x.y`` User-Agent, so a User-Agent is sent.
    Owner rule: no project or owner name in an outbound header, so it is a
    common browser string, and the run-session id is bare hex."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    _runner(tmp_path, openai_extra_headers={"x-opencode-session": "{run_session}"}).call(
        "gpt-5", "s", "p", "low", backend="openai_compat")
    ua = cap["headers"].get("User-agent") or cap["headers"].get("User-Agent")
    assert ua == R.OUTBOUND_USER_AGENT
    assert ua.startswith("Mozilla/5.0")
    for k, v in cap["headers"].items():
        assert "deseret" not in f"{k}: {v}".lower(), (k, v)

# --------------------------------------------------------------------------- #
# Responses API shape (GPT / Grok behind gateways that don't serve chat/completions)
# --------------------------------------------------------------------------- #


def _responses_json(**over):
    d = {
        "id": "resp_abc",
        "object": "response",
        "model": "grok-4.6-2026-06-01",
        "status": "completed",
        "output": [
            {"type": "reasoning", "id": "rs_1", "summary": []},
            {"type": "message", "id": "msg_1", "role": "assistant",
             "content": [{"type": "output_text", "text": "ANSWER: C"}]},
        ],
        "usage": {"input_tokens": 88, "output_tokens": 41, "total_tokens": 129},
    }
    d.update(over)
    return d


def test_responses_shape_request(monkeypatch, tmp_path):
    """openai_api_shape=responses posts to /responses with the Responses-API
    field names: system -> instructions, prompt -> input, and the extra-body
    backstop max_tokens -> max_output_tokens (the Responses API 400s on the
    chat name). No `messages` key."""
    monkeypatch.setenv("OPENCODE_KEY", "sk-go")
    cap = {}
    _patch_http(monkeypatch, [_responses_json()], cap)
    _runner(tmp_path, openai_base_url="https://opencode.ai/zen/go/v1",
            openai_api_key_env="OPENCODE_KEY", openai_api_shape="responses",
            openai_extra_body={"max_tokens": 16000}).call(
        "grok-4.6", "SYS", "USER PROMPT", "low", backend="openai_compat")
    assert cap["url"] == "https://opencode.ai/zen/go/v1/responses"
    body = cap["body"]
    assert body["model"] == "grok-4.6"
    assert body["instructions"] == "SYS"
    assert body["input"] == "USER PROMPT"
    assert "messages" not in body
    assert body["max_output_tokens"] == 16000 and "max_tokens" not in body


def test_responses_shape_parse(monkeypatch, tmp_path):
    """Text is the concatenated output_text parts of message items (reasoning
    items are skipped); tokens come from usage.input/output_tokens; the echoed
    model id lands in provider_model; status maps to stop_reason."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    _patch_http(monkeypatch, [_responses_json()])
    r = _runner(tmp_path, openai_api_shape="responses").call(
        "grok-4.6", "s", "p", "low", backend="openai_compat")
    assert r.ok and r.text == "ANSWER: C"
    assert r.input_tokens == 88 and r.output_tokens == 41
    assert r.provider_model == "grok-4.6-2026-06-01"
    assert r.stop_reason == "completed"
    assert r.model_served == "grok-4.6-2026-06-01" and r.served_all is None
    assert r.provenance_status == "verified"


def test_responses_shape_truncated_is_empty_error(monkeypatch, tmp_path):
    """An `incomplete` response with no message text is an empty result whose
    error names the reason, so the runaway-backstop is visible in the log."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    _patch_http(monkeypatch, [_responses_json(
        status="incomplete", incomplete_details={"reason": "max_output_tokens"},
        output=[{"type": "reasoning", "id": "rs_1", "summary": []}])])
    r = _runner(tmp_path, openai_api_shape="responses").call(
        "grok-4.6", "s", "p", "low", backend="openai_compat")
    assert not r.ok
    assert "max_output_tokens" in r.error


def test_per_call_backend_opts_override_global(monkeypatch, tmp_path):
    """A cohort entry can pin backend options for itself (shape, base_url) so
    Grok (Responses) and Kimi (chat) share one run against one run_config."""
    monkeypatch.setenv("OPENCODE_KEY", "sk-go")
    cap = {}
    _patch_http(monkeypatch, [_responses_json()], cap)
    r = _runner(tmp_path, openai_base_url="https://opencode.ai/zen/go/v1",
                openai_api_key_env="OPENCODE_KEY")
    res = r.call("grok-4.6", "s", "p", "low", backend="openai_compat",
                 backend_opts={"openai_api_shape": "responses"})
    assert res.ok and cap["url"].endswith("/responses")
    # the global default is untouched for the next call
    cap2 = {}
    _patch_http(monkeypatch, [_oai_json(model="kimi-k3")], cap2)
    res2 = r.call("kimi-k3", "s", "p", "low", backend="openai_compat")
    assert res2.ok and cap2["url"].endswith("/chat/completions")


def test_map_forwards_backend_opts(monkeypatch, tmp_path):
    """Jobs built from cohort entries carry `backend_opts`; map() must hand
    them to call() or the per-entry shape/base_url pin silently no-ops."""
    monkeypatch.setenv("OPENCODE_KEY", "sk-go")
    cap = {}
    _patch_http(monkeypatch, [_responses_json()], cap)
    r = _runner(tmp_path, openai_base_url="https://opencode.ai/zen/go/v1",
                openai_api_key_env="OPENCODE_KEY")
    out = r.map([{"model": "grok-4.6", "system": "s", "prompt": "p",
                  "effort": "low", "run_index": 0, "backend": "openai_compat",
                  "backend_opts": {"openai_api_shape": "responses"}}])
    assert out[0].ok and cap["url"].endswith("/responses")


def test_extra_headers_sent_with_stable_run_session(monkeypatch, tmp_path):
    """openai_extra_headers are sent on every request. The placeholder
    {run_session} becomes one id per Runner, the same on every call in a run,
    because OpenCode Go asks for a stable x-opencode-session per conversation
    and rejects requests without one (HTTP 400 MissingSessionID)."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    r = _runner(tmp_path, openai_extra_headers={"x-opencode-session": "{run_session}"})
    seen = []
    for q in ("p1", "p2"):
        cap = {}
        _patch_http(monkeypatch, [_oai_json()], cap)
        r.call("kimi-k3", "s", q, "low", backend="openai_compat")
        seen.append(cap["headers"].get("X-opencode-session"))
    assert seen[0] and seen[0] == seen[1] and seen[0] != "{run_session}"
    other = _runner(tmp_path, openai_extra_headers={"x-opencode-session": "{run_session}"})
    cap = {}
    _patch_http(monkeypatch, [_oai_json()], cap)
    other.call("kimi-k3", "s", "p3", "low", backend="openai_compat")
    assert cap["headers"].get("X-opencode-session") != seen[0]


# --------------------------------------------------------------------------- #
# Local servers without auth (llama.cpp's llama-server on loopback)
# --------------------------------------------------------------------------- #


def test_no_auth_local_server_sends_no_key(monkeypatch, tmp_path):
    # A local llama-server needs no credential. openai_no_auth lets a cohort
    # entry reach it without any key in the environment, and the request
    # carries no Authorization header at all.
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    cap = {}
    _patch_http(monkeypatch, [_oai_json(model="inkling-2-mini")], cap)
    r = _runner(tmp_path).call(
        "inkling-2-mini", "SYS", "Q", "low", backend="openai_compat",
        backend_opts={"openai_base_url": "http://127.0.0.1:8091/v1",
                      "openai_no_auth": True})
    assert r.ok and r.text == "ANSWER: B"
    assert cap["url"] == "http://127.0.0.1:8091/v1/chat/completions"
    assert "Authorization" not in cap["headers"]


def test_no_auth_refused_for_a_remote_host(monkeypatch, tmp_path):
    # No-auth is for loopback only: a remote provider without a key is a
    # config error, failed fast before any request leaves the machine.
    cap = {}
    calls = _patch_http(monkeypatch, [_oai_json()], cap)
    r = _runner(tmp_path).call(
        "some-model", "SYS", "Q", "low", backend="openai_compat",
        backend_opts={"openai_base_url": "https://api.example.com/v1",
                      "openai_no_auth": True})
    assert not r.ok
    assert "loopback" in r.error
    assert calls["n"] == 0
