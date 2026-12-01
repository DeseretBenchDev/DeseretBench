"""Model runner for DeseretBench.

Provider-agnostic interface with pluggable backends:
  * ``claude_cli``     — invokes the authenticated `claude` CLI.
  * ``anthropic_api``  — canonical reproducible path via the Anthropic SDK
                          (requires ANTHROPIC_API_KEY; loaded lazily).
  * ``ollama``         — local open-weights models via Ollama `/api/chat`.
  * ``openai_compat``  — any OpenAI-compatible `/chat/completions` or
                          `/responses` endpoint (OpenAI, Gemini, xAI, DeepSeek,
                          OpenRouter, llama-server, local proxies, etc.).
  * ``agy``            — invokes the authenticated `agy` CLI in print JSON mode
                          from a clean empty neutral working directory.
  * ``opencode``       — invokes the `opencode run --format json` CLI from a
                          clean empty neutral working directory.

Additional custom adapters can be registered at runtime with
``register_backend(name, fn)``.

Design goals:
  * **Resume-safe**: every call is content-addressed and cached on disk, so a
    re-run skips completed work and only fills gaps.
  * **Honest provenance**: records the model the API *actually served* (guards
    against silent fallback), token usage, cost, latency, stop reason.
  * **Robust**: retries transient failures with backoff (permanent errors fail
    fast); never invokes a shell, and item text is passed via stdin / SDK args,
    so it can never be parsed as a CLI option or leak into `ps` output.
"""

from __future__ import annotations

import concurrent.futures as cf
import dataclasses
import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Callable, Iterable, Optional

# --------------------------------------------------------------------------- #
# Result type
# --------------------------------------------------------------------------- #


@dataclasses.dataclass
class CallResult:
    ok: bool
    text: str                      # the model's answer text (d["result"])
    model_requested: str
    model_served: Optional[str]    # from modelUsage; None if unknown
    effort: str
    input_tokens: int = 0                  # uncached input slice only (see cache_* fields)
    output_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0
    cost_usd: float = 0.0
    duration_ms: int = 0
    stop_reason: Optional[str] = None
    error: Optional[str] = None
    backend: str = "claude_cli"
    attempts: int = 1
    cache_hit: bool = False
    served_all: Optional[str] = None       # comma-joined modelUsage keys when >1 model reported
    provider_model: Optional[str] = None   # id a non-Anthropic provider echoed (openai_compat)
    provenance_status: str = "unverified"  # "verified" | "mismatched" | "unverified"
    called_at: Optional[str] = None        # UTC wall-clock of the live call (audit vs alias repoints)
    raw: Optional[dict] = None

    def to_json(self) -> dict:
        d = dataclasses.asdict(self)
        # keep cache files compact: drop the bulky raw blob on disk
        d.pop("raw", None)
        return d


# --------------------------------------------------------------------------- #
# Cache (content-addressed)
# --------------------------------------------------------------------------- #


def _cache_key(backend: str, model: str, system: str, prompt: str,
               effort: str, run_index: int) -> str:
    h = hashlib.sha256()
    payload = json.dumps(
        {"b": backend, "m": model, "s": system, "p": prompt,
         "e": effort, "r": run_index},
        sort_keys=True, ensure_ascii=False,
    )
    h.update(payload.encode("utf-8"))
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# CLI backend
# --------------------------------------------------------------------------- #


def _dominant_model(mu: dict) -> tuple[Optional[str], Optional[str]]:
    """Pick the primary serving model from a modelUsage map.

    The CLI sometimes reports auxiliary sub-model calls (e.g. a haiku helper)
    alongside the primary model; dict order is arbitrary, so choose the key
    with the most output tokens / cost and record all keys when there are >1.
    """
    if not mu:
        return None, None
    keys = list(mu.keys())
    if len(keys) == 1:
        return keys[0], None

    def usage_weight(k: str) -> tuple:
        v = mu.get(k)
        if not isinstance(v, dict):
            return (0, 0.0)
        return (v.get("outputTokens", 0) or 0, v.get("costUSD", 0.0) or 0.0)

    return max(keys, key=usage_weight), ",".join(keys)


def _call_cli(model: str, system: str, prompt: str, effort: str,
              timeout: int, opts: Optional[dict] = None) -> CallResult:
    opts = opts or {}
    # Prompt goes over stdin, never argv: item text can't be parsed as a CLI
    # option, can't exceed the argv size limit, and never shows up in `ps`.
    # The CLI reads the operator's ~/.claude/settings.json. An advisorModel set
    # there is consulted on hard prompts and its tokens land in the same
    # modelUsage map as the answer's, so a big enough advisor turn flips
    # _dominant_model to a model we never asked for (ADR-0012). Pin the advisor
    # to the model under test: a benchmark's behaviour must follow from its
    # committed config, not from whoever happens to be running it.
    cmd = [
        "claude", "-p",
        "--model", model,
        "--tools", opts.get("tools", ""),
        "--system-prompt", system,
        "--output-format", "json",
        "--effort", effort,
        "--settings", json.dumps({"advisorModel": model}),
    ]
    if opts.get("no_session_persistence", True):
        cmd.append("--no-session-persistence")
    try:
        proc = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"timeout>{timeout}s", backend="claude_cli")
    except FileNotFoundError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error="claude CLI not found on PATH", backend="claude_cli")
    except OSError as e:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"os error launching claude CLI: {e}",
                          backend="claude_cli")

    if proc.returncode != 0 and not proc.stdout.strip():
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"exit={proc.returncode}: {proc.stderr.strip()[:300]}",
                          backend="claude_cli")
    try:
        d = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"non-json stdout: {proc.stdout.strip()[:300]}",
                          backend="claude_cli")

    is_err = bool(d.get("is_error")) or d.get("api_error_status") is not None
    served, served_all = _dominant_model(d.get("modelUsage") or {})
    usage = d.get("usage") or {}
    text = d.get("result") or ""

    # api_error_status may arrive as a number — CallResult.error is Optional[str]
    status = d.get("api_error_status")
    error = (str(status) if status is not None
             else ("is_error" if is_err else None))
    if error is None and not text:
        error = f"empty result (stop_reason={d.get('stop_reason')})"

    return CallResult(
        ok=not is_err and bool(text),
        text=text,
        model_requested=model,
        model_served=served,
        effort=effort,
        input_tokens=int(usage.get("input_tokens", 0) or 0),
        output_tokens=int(usage.get("output_tokens", 0) or 0),
        cache_creation_input_tokens=int(usage.get("cache_creation_input_tokens", 0) or 0),
        cache_read_input_tokens=int(usage.get("cache_read_input_tokens", 0) or 0),
        cost_usd=float(d.get("total_cost_usd", 0.0) or 0.0),
        duration_ms=int(d.get("duration_ms", 0) or 0),
        stop_reason=d.get("stop_reason"),
        error=error,
        backend="claude_cli",
        served_all=served_all,
        raw=d,
    )


# --------------------------------------------------------------------------- #
# API backend (canonical reproducible path; loaded lazily)
# --------------------------------------------------------------------------- #


_EFFORT_TO_THINKING = {  # budget mapping for pre-4.6 models only
    "low": 2048, "medium": 6144, "high": 16384, "xhigh": 32768, "max": 60000,
}

# Model families that take adaptive thinking + output_config.effort.
# budget_tokens is REJECTED (400) on opus-4-7/4-8 and deprecated on the 4.6
# family; pre-4.6 models (opus-4-5, sonnet-4-5, haiku-4-5) use the
# budget_tokens path — adaptive thinking would 400 there. (Opus 4.5 does
# accept the effort parameter, but we keep it on the uniform budget path.)
_ADAPTIVE_FAMILIES = ("opus-4-8", "opus-4-7", "opus-4-6",
                      "sonnet-4-6", "sonnet-5", "fable-5", "mythos")
_XHIGH_FAMILIES = ("opus-4-8", "opus-4-7", "sonnet-5", "fable-5", "mythos")


def _api_reasoning_params(model: str, effort: str) -> dict:
    """Per-model-valid reasoning config for the Messages API."""
    if any(f in model for f in _ADAPTIVE_FAMILIES):
        eff = effort
        if eff == "xhigh" and not any(f in model for f in _XHIGH_FAMILIES):
            eff = "high"  # xhigh only exists on opus-4-7 and later
        params: dict = {
            "output_config": {"effort": eff},
            "max_tokens": 32000,
        }
        if not any(f in model for f in ("fable-5", "mythos")):
            # fable/mythos: thinking always on, param must be omitted
            params["thinking"] = {"type": "adaptive"}
        return params
    budget = _EFFORT_TO_THINKING.get(effort, 4096)
    return {
        "thinking": {"type": "enabled", "budget_tokens": budget},
        "max_tokens": budget + 4096,
    }


def _call_api(model: str, system: str, prompt: str, effort: str,
              timeout: int, opts: Optional[dict] = None) -> CallResult:
    try:
        import anthropic  # noqa
    except Exception as e:  # pragma: no cover
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"anthropic SDK not installed: {e}",
                          backend="anthropic_api")
    client = anthropic.Anthropic()
    try:
        msg = client.messages.create(
            model=model,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            timeout=timeout,
            **_api_reasoning_params(model, effort),
        )
    except Exception as e:  # pragma: no cover
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"api error: {e}", backend="anthropic_api")
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    usage = getattr(msg, "usage", None)
    stop_reason = getattr(msg, "stop_reason", None)
    return CallResult(
        ok=bool(text), text=text, model_requested=model,
        model_served=getattr(msg, "model", model), effort=effort,
        input_tokens=getattr(usage, "input_tokens", 0) or 0,
        output_tokens=getattr(usage, "output_tokens", 0) or 0,
        cache_creation_input_tokens=getattr(usage, "cache_creation_input_tokens", 0) or 0,
        cache_read_input_tokens=getattr(usage, "cache_read_input_tokens", 0) or 0,
        stop_reason=stop_reason,
        error=None if text else f"empty result (stop_reason={stop_reason})",
        backend="anthropic_api", raw=None,
    )


# --------------------------------------------------------------------------- #
# Ollama backend (local open-weights models on localhost; no key, zero cost)
# --------------------------------------------------------------------------- #

# Families with a toggleable native think mode. The effort knob maps onto it
# (low → off, medium/high → on), mirroring how the Claude cohort's effort was
# pinned per item class (MC=low, open=high). Non-listed models never get the
# key — ollama 400s on models without think support. "-instruct" builds of a
# think family are non-thinking siblings and must not get the key either.
# Families whose ollama builds reason by default and therefore need an explicit
# `think` key. Matching is substring-on-the-tag, which is why the entries are
# exact about generation: "qwen3" also covers "qwen3.5:*" (same toggle), but the
# Gemma entry MUST be "gemma4" — a bare "gemma" would also match the
# non-thinking gemma3 builds, where sending the key 400s.
_OLLAMA_THINK_FAMILIES = ("qwen3", "deepseek-r1", "nemotron", "gemma4",
                          "granite4.2", "lfm2.5", "Falcon-H1R", "olmo-3")


def _wants_think_key(model: str) -> bool:
    return (any(f in model for f in _OLLAMA_THINK_FAMILIES)
            and "instruct" not in model)


# Some GGUF chat templates leak reasoning into content instead of the API's
# separate `thinking` field — either as a full <think>…</think> block, or
# (when the template auto-opens thinking, as the qwen3:4b tag does) as bare
# reasoning ending in a dangling </think> with no opener. The Claude CLI path
# returns only final answer text, so strip everything through the LAST closer
# to keep the measured surface comparable across backends.
def _strip_think(text: str) -> str:
    if "</think>" in text:
        return text.rsplit("</think>", 1)[-1].strip()
    return text.strip()


def _ollama_host(rc: dict) -> str:
    """OLLAMA_HOST (the server's own convention) wins over run_config, so one
    box can serve a run from a second Ollama without editing a pinned config.
    The host is transport, not stimulus: it stays out of the cache key."""
    env = os.environ.get("OLLAMA_HOST", "").strip()
    if not env:
        return rc.get("ollama_host", "http://localhost:11434")
    return env if "://" in env else f"http://{env}"


def _call_ollama(model: str, system: str, prompt: str, effort: str,
                 timeout: int, opts: Optional[dict] = None) -> CallResult:
    import urllib.error
    import urllib.request
    opts = opts or {}
    host = (opts.get("ollama_host") or "http://localhost:11434").rstrip("/")
    body: dict = {
        "model": model,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}],
        "stream": False,
        # pinned generation caps: bound runaway reasoning loops and keep the
        # KV cache small enough for one-model-at-a-time CPU serving
        "options": {"num_predict": int(opts.get("ollama_num_predict", 4096)),
                    "num_ctx": int(opts.get("ollama_num_ctx", 8192))},
    }
    if _wants_think_key(model):
        body["think"] = effort != "low"
    req = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode("utf-8")).get("error", "")
        except Exception:
            msg = ""
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"ollama http {e.code}: {str(msg)[:300]}",
                          backend="ollama")
    except TimeoutError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"timeout>{timeout}s", backend="ollama")
    except (urllib.error.URLError, OSError) as e:
        # covers connection-refused (server restarting) and socket timeouts
        # wrapped in URLError — both transient, both retried
        reason = getattr(e, "reason", e)
        err = (f"timeout>{timeout}s" if "timed out" in str(reason).lower()
               else f"ollama unreachable: {reason}")
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=err, backend="ollama")
    except json.JSONDecodeError as e:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"ollama non-json response: {e}", backend="ollama")

    msg_obj = d.get("message") or {}
    text = _strip_think(msg_obj.get("content") or "")
    stop = d.get("done_reason")
    error = d.get("error")
    if error is None and not text:
        error = f"empty result (stop_reason={stop})"
    return CallResult(
        ok=error is None and bool(text),
        text=text,
        model_requested=model,
        model_served=d.get("model"),
        effort=effort,
        input_tokens=int(d.get("prompt_eval_count", 0) or 0),
        output_tokens=int(d.get("eval_count", 0) or 0),
        cost_usd=0.0,                     # local inference: no marginal cost
        duration_ms=int((d.get("total_duration", 0) or 0) / 1e6),
        stop_reason=stop,
        error=str(error) if error is not None else None,
        backend="ollama",
        raw=d,
    )


# --------------------------------------------------------------------------- #
# OpenAI-compatible backend
# --------------------------------------------------------------------------- #
# Any endpoint that speaks OpenAI's /chat/completions: OpenAI, xAI Grok,
# DeepSeek, Zhipu GLM, Moonshot Kimi, OpenRouter, Together, or a local proxy.
# One backend covers all of them — the base URL and the API-key env var are
# configured (run_config runner.openai_*), and a cohort entry just carries
# `backend: openai_compat` with the provider's model id. Uses urllib, so it
# adds no dependency; an API key is required (subscription-only providers need
# a proxy that exchanges the session for a key — see docs/how-to/run-any-model).

# effort -> OpenAI `reasoning_effort`, sent ONLY when openai_map_effort is set:
# many providers reject an unrecognised field with a 400, so it is opt-in.
# Sent as User-Agent on openai_compat calls. Owner rule: outbound headers
# carry no project or owner name.
OUTBOUND_USER_AGENT = ("Mozilla/5.0 (X11; Linux x86_64; rv:160.0) "
                       "Gecko/20100101 Firefox/160.0")

_OPENAI_EFFORT = {"low": "low", "medium": "medium", "high": "high",
                  "xhigh": "high", "max": "high"}


def _call_openai_compat(model: str, system: str, prompt: str, effort: str,
                        timeout: int, opts: Optional[dict] = None) -> CallResult:
    import urllib.error
    import urllib.request
    opts = opts or {}
    base = (opts.get("openai_base_url") or "https://api.openai.com/v1").rstrip("/")
    key_env = opts.get("openai_api_key_env") or "OPENAI_API_KEY"
    # openai_no_auth: a local server (llama.cpp's llama-server) needs no key.
    # Loopback only, so a remote provider can never be called without one.
    no_auth = bool(opts.get("openai_no_auth"))
    if no_auth:
        from urllib.parse import urlparse
        if urlparse(base).hostname not in ("127.0.0.1", "localhost", "::1"):
            return CallResult(ok=False, text="", model_requested=model,
                              model_served=None, effort=effort,
                              error=f"authentication: openai_no_auth needs a "
                                    f"loopback base_url, got {base}",
                              backend="openai_compat")
    key = "" if no_auth else os.environ.get(key_env, "")
    if not key and not no_auth:
        # No credential -> permanent (retrying can't conjure one). The message
        # names the exact env var so the fix is obvious; "authentication" makes
        # it fail-fast via _PERMANENT_ERROR_MARKERS.
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"authentication: ${key_env} is not set",
                          backend="openai_compat")
    # Two wire shapes behind one backend. "chat" is /chat/completions (the
    # default; most providers). "responses" is the OpenAI Responses API —
    # some gateways (OpenCode Zen/Go) serve GPT and Grok *only* that way.
    shape = (opts.get("openai_api_shape") or "chat").lower()
    extra = opts.get("openai_extra_body")
    extra = dict(extra) if isinstance(extra, dict) else {}
    body: dict
    if shape == "responses":
        # Field renames: system -> instructions, prompt -> input, and the
        # operator backstop max_tokens -> max_output_tokens (the Responses API
        # rejects the chat name with a 400).
        if "max_tokens" in extra:
            extra["max_output_tokens"] = extra.pop("max_tokens")
        body = {"model": model, "instructions": system, "input": prompt,
                "stream": False}
        body.update(extra)
        if opts.get("openai_map_effort") and "reasoning" not in body:
            body["reasoning"] = {"effort": _OPENAI_EFFORT.get(effort, "medium")}
        path = "/responses"
    else:
        body = {
            "model": model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}],
            "stream": False,
        }
        body.update(extra)   # operator-supplied params (temperature, max_tokens…)
        if opts.get("openai_map_effort") and "reasoning_effort" not in body:
            body["reasoning_effort"] = _OPENAI_EFFORT.get(effort, "medium")
        path = "/chat/completions"
    req = urllib.request.Request(
        f"{base}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 **({} if no_auth else {"Authorization": f"Bearer {key}"}),
                 # Cloudflare-fronted gateways (OpenCode Zen/Go) 403 urllib's
                 # default "Python-urllib/x.y" UA. Owner rule: no project or
                 # owner name in outbound headers, so a common browser string.
                 "User-Agent": OUTBOUND_USER_AGENT,
                 # Operator headers (e.g. OpenCode Go's required, stable-per-
                 # conversation x-opencode-session). "{run_session}" is
                 # replaced by one id per Runner, set in Runner.__init__.
                 **{k: str(v).replace("{run_session}", opts.get("run_session", ""))
                    for k, v in (opts.get("openai_extra_headers") or {}).items()}},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode("utf-8"))
            err_obj = payload.get("error")
            msg = (err_obj.get("message") if isinstance(err_obj, dict)
                   else err_obj) or ""
        except Exception:
            msg = ""
        # 400/401/403/404 are config errors (bad key, unknown model, rejected
        # param) that will not heal on retry; 429 and 5xx stay transient. The
        # "openai http <code>" prefix is what _PERMANENT_ERROR_MARKERS keys on.
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"openai http {e.code}: {str(msg)[:300]}",
                          backend="openai_compat")
    except TimeoutError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"timeout>{timeout}s", backend="openai_compat")
    except (urllib.error.URLError, OSError) as e:
        reason = getattr(e, "reason", e)
        err = (f"timeout>{timeout}s" if "timed out" in str(reason).lower()
               else f"provider unreachable: {reason}")
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=err, backend="openai_compat")
    except json.JSONDecodeError as e:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"provider non-json response: {e}",
                          backend="openai_compat")

    usage = d.get("usage") or {}
    if shape == "responses":
        # Text = the output_text parts of message items; reasoning items are
        # skipped. status is the stop reason; when the answer is missing and
        # the response is incomplete, append why (e.g. max_output_tokens) so
        # the runaway backstop is visible in the run log.
        parts = [c.get("text") or ""
                 for item in (d.get("output") or []) if item.get("type") == "message"
                 for c in (item.get("content") or []) if c.get("type") == "output_text"]
        text = "".join(parts).strip()
        finish = d.get("status")
        why = (d.get("incomplete_details") or {}).get("reason")
        if not text and why:
            finish = f"{finish}:{why}"
        in_tok, out_tok = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
    else:
        choices = d.get("choices") or []
        msg_obj = (choices[0].get("message") or {}) if choices else {}
        text = (msg_obj.get("content") or "").strip()
        finish = choices[0].get("finish_reason") if choices else None
        in_tok, out_tok = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
    echoed = d.get("model")
    return CallResult(
        ok=bool(text),
        text=text,
        model_requested=model,
        model_served=echoed,
        served_all=None,
        provider_model=echoed,
        effort=effort,
        input_tokens=int(in_tok or 0),
        output_tokens=int(out_tok or 0),
        stop_reason=finish,
        error=None if text else f"empty result (stop_reason={finish})",
        backend="openai_compat",
        raw=d,
    )


# --------------------------------------------------------------------------- #
# Neutral CLI isolation + agy & opencode backends
# --------------------------------------------------------------------------- #

_AGY_LOCKED_SETTINGS = json.dumps(
    {"disableAllHooks": True, "permissions": {"deny": ["*"]}},
    separators=(",", ":"),
)

_AGY_NORMAL_STOP_REASONS = frozenset({
    "", "stop", "end_turn", "complete", "completed", "success",
})


def _neutral_workdir(override: Optional[str] = None) -> str:
    """Return a clean, empty, private (0700) working directory outside the repo.

    Agentic CLIs (``agy``, ``opencode``) inspect their working directory for
    workspace files and project instructions. Running them from a deterministic
    empty directory under the system temp dir prevents repo leakage while
    keeping prompt prefixes stable across calls.
    """
    if override:
        p = Path(override)
        p.mkdir(parents=True, exist_ok=True)
        return str(p)
    uid = os.getuid() if hasattr(os, "getuid") else 0
    candidate = Path(tempfile.gettempdir()) / f"bench-neutral-{uid}"
    try:
        candidate.mkdir(mode=0o700, parents=True, exist_ok=True)
        st = os.lstat(candidate)
        if not candidate.is_symlink() and candidate.is_dir():
            if not hasattr(os, "getuid") or st.st_uid == uid:
                os.chmod(candidate, 0o700)
                return str(candidate)
    except OSError:
        pass
    return tempfile.mkdtemp(prefix="bench-neutral-")


def _compose_stdin_prompt(system: str, prompt: str) -> str:
    """Combine system instructions and item prompt for CLIs without a separate
    ``--system-prompt`` flag. Passed over stdin, never argv."""
    s = (system or "").strip()
    return f"{s}\n\n{prompt}" if s else prompt


def _parse_agy_payload(stdout: str) -> Optional[dict]:
    """Parse ``agy -p --output-format json`` stdout (single JSON object, or
    NDJSON stream carrying a ``{"event":"result","result":{...}}`` line)."""
    trimmed = stdout.strip()
    if not trimmed:
        return None
    try:
        obj = json.loads(trimmed)
        if isinstance(obj, dict):
            if obj.get("event") == "result" and isinstance(obj.get("result"), dict):
                return obj["result"]
            return obj
        return None
    except json.JSONDecodeError:
        pass

    result_obj: Optional[dict] = None
    last_dict: Optional[dict] = None
    for line in trimmed.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            return None
        if not isinstance(ev, dict):
            continue
        last_dict = ev
        if ev.get("event") == "error":
            return {"status": "ERROR", "error": ev.get("error") or "stream error"}
        if ev.get("event") == "result" and isinstance(ev.get("result"), dict):
            result_obj = ev["result"]
    return result_obj or last_dict


def _call_agy(model: str, system: str, prompt: str, effort: str,
              timeout: int, opts: Optional[dict] = None) -> CallResult:
    opts = opts or {}
    binary = opts.get("agy_binary") or "agy"
    payload = _compose_stdin_prompt(system, prompt)
    cmd = [
        binary,
        "--output-format", "json",
        "--disable-slash-commands",
        "--mode", "plan",
        "--model", model,
    ]
    if opts.get("agy_map_effort") and effort:
        cmd.extend(["--effort", effort])
    # Prompt goes over stdin, never argv: prevents CLI flag injection, avoids
    # argv length limits, and keeps item text out of `ps` output.
    cmd.append("-p")
    cwd = _neutral_workdir(opts.get("neutral_cwd"))
    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, input=payload, capture_output=True, text=True,
            timeout=timeout, cwd=cwd,
        )
    except subprocess.TimeoutExpired:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"timeout>{timeout}s", backend="agy")
    except FileNotFoundError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error="agy CLI not found on PATH", backend="agy")
    except OSError as e:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"os error launching agy CLI: {e}",
                          backend="agy")
    elapsed_ms = int((time.monotonic() - t0) * 1000)

    if proc.returncode != 0 and not proc.stdout.strip():
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"exit={proc.returncode}: {proc.stderr.strip()[:300]}",
                          backend="agy")

    d = _parse_agy_payload(proc.stdout)
    if d is None:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"non-json stdout: {proc.stdout.strip()[:300]}",
                          backend="agy")

    status = d.get("status")
    finished_reason = str(d.get("finished_reason") or "").strip()
    stop_reason = finished_reason or d.get("stop_reason")
    raw_err = d.get("error")
    err_str = (json.dumps(raw_err, ensure_ascii=False) if isinstance(raw_err, (dict, list))
               else (str(raw_err).strip() if raw_err else ""))
    status_bad = (status is not None
                  and str(status).upper() not in ("SUCCESS", "OK", "COMPLETED"))
    early_stop = finished_reason.lower() not in _AGY_NORMAL_STOP_REASONS
    is_err = bool(d.get("is_error")) or status_bad or early_stop or bool(err_str)

    raw_text = d.get("response") if d.get("response") is not None else d.get("result")
    text = raw_text.strip() if isinstance(raw_text, str) else ""

    error: Optional[str] = None
    if err_str:
        error = err_str[:300]
    elif early_stop:
        tail = proc.stderr.strip()[:200]
        error = f"agy ended early ({finished_reason})" + (f": {tail}" if tail else "")
    elif status_bad:
        tail = proc.stderr.strip()[:200]
        error = f"agy status={status}" + (f": {tail}" if tail else "")
    elif is_err:
        error = "is_error"
    elif not text:
        denied = d.get("denied_actions") or []
        if denied:
            error = f"empty result (denied_actions={len(denied)})"
        elif proc.returncode != 0:
            error = f"exit={proc.returncode}: {proc.stderr.strip()[:300]}"
        else:
            error = f"empty result (stop_reason={stop_reason})"

    usage = d.get("usage") if isinstance(d.get("usage"), dict) else {}
    served = d.get("model") or d.get("model_served") or d.get("model_id")
    if isinstance(served, str):
        served = served.strip() or None
    else:
        served = None

    return CallResult(
        ok=not is_err and bool(text) and error is None,
        text=text,
        model_requested=model,
        model_served=served,
        provider_model=served,
        effort=effort,
        input_tokens=int(usage.get("input_tokens", 0) or 0),
        output_tokens=int(usage.get("output_tokens", 0) or 0),
        cache_creation_input_tokens=int(
            usage.get("cache_write_tokens",
                      usage.get("cache_creation_input_tokens", 0)) or 0
        ),
        cache_read_input_tokens=int(
            usage.get("cache_read_tokens",
                      usage.get("cache_read_input_tokens", 0)) or 0
        ),
        cost_usd=0.0,  # subscription / CLI backend: no per-call marginal cost
        duration_ms=int(d.get("duration_ms", 0) or elapsed_ms),
        stop_reason=stop_reason,
        error=error,
        backend="agy",
        raw=d,
    )


def _parse_opencode_output(stdout: str) -> tuple[str, dict, Optional[str], Optional[str], Optional[str], float, Optional[list]]:
    """Parse NDJSON events or a single JSON envelope from ``opencode run --format json``.

    Returns ``(text, usage_dict, stop_reason, provider_model, error, cost_usd, events)``.
    """
    trimmed = stdout.strip()
    if not trimmed:
        return "", {}, None, None, "opencode returned empty output", 0.0, None

    events: list[dict] = []
    ndjson_ok = True
    for line in trimmed.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            ndjson_ok = False
            break
        if isinstance(ev, dict):
            events.append(ev)
        else:
            ndjson_ok = False
            break

    if not ndjson_ok:
        try:
            single = json.loads(trimmed)
        except json.JSONDecodeError:
            return "", {}, None, None, f"non-json stdout: {trimmed[:300]}", 0.0, None
        if not isinstance(single, dict):
            return "", {}, None, None, f"non-object json stdout: {trimmed[:300]}", 0.0, None
        events = [single]

    if not events:
        return "", {}, None, None, "opencode emitted no JSON events", 0.0, None

    text_parts: list[str] = []
    usage = {"input_tokens": 0, "output_tokens": 0,
             "cache_read_tokens": 0, "cache_write_tokens": 0}
    stop_reason: Optional[str] = None
    provider_model: Optional[str] = None
    cost_usd = 0.0

    for ev in events:
        ev_type = ev.get("type")
        part = ev.get("part") if isinstance(ev.get("part"), dict) else {}
        for candidate in (ev.get("model"), part.get("model"), ev.get("modelID"),
                          part.get("modelID")):
            if isinstance(candidate, str) and candidate.strip():
                provider_model = candidate.strip()

        if ev_type == "error":
            err_obj = ev.get("error")
            if isinstance(err_obj, dict):
                data = err_obj.get("data") if isinstance(err_obj.get("data"), dict) else {}
                detail = (data.get("message") or err_obj.get("message")
                          or err_obj.get("name") or json.dumps(err_obj, ensure_ascii=False))
            elif err_obj:
                detail = str(err_obj)
            else:
                detail = str(ev.get("result") or "unknown error")
            return "", usage, stop_reason, provider_model, f"opencode error: {detail[:300]}", cost_usd, events

        if ev_type == "text":
            t = part.get("text")
            if isinstance(t, str) and t:
                text_parts.append(t)

        elif ev_type == "step_finish":
            tokens = part.get("tokens") if isinstance(part.get("tokens"), dict) else {}
            usage["input_tokens"] += int(tokens.get("input", 0) or 0)
            usage["output_tokens"] += int(tokens.get("output", 0) or 0)
            cache = tokens.get("cache") if isinstance(tokens.get("cache"), dict) else {}
            usage["cache_read_tokens"] += int(cache.get("read", 0) or 0)
            usage["cache_write_tokens"] += int(cache.get("write", 0) or 0)
            if part.get("reason"):
                stop_reason = str(part["reason"])
            if part.get("cost"):
                cost_usd += float(part["cost"] or 0.0)

        elif ev_type == "result":
            if ev.get("is_error"):
                detail = str(ev.get("result") or ev.get("error") or "is_error")
                return "", usage, stop_reason, provider_model, f"opencode is_error: {detail[:300]}", cost_usd, events
            res_text = ev.get("result")
            if isinstance(res_text, str) and res_text.strip():
                text_parts.append(res_text)
            u = ev.get("usage") if isinstance(ev.get("usage"), dict) else {}
            usage["input_tokens"] += int(u.get("input_tokens", 0) or 0)
            usage["output_tokens"] += int(u.get("output_tokens", 0) or 0)
            usage["cache_read_tokens"] += int(
                u.get("cache_read_tokens", u.get("cache_read_input_tokens", 0)) or 0
            )
            usage["cache_write_tokens"] += int(
                u.get("cache_write_tokens", u.get("cache_creation_input_tokens", 0)) or 0
            )
            if ev.get("stop_reason"):
                stop_reason = str(ev["stop_reason"])

    text = "".join(text_parts).strip()
    return text, usage, stop_reason, provider_model, None, cost_usd, events


def _call_opencode(model: str, system: str, prompt: str, effort: str,
                   timeout: int, opts: Optional[dict] = None) -> CallResult:
    opts = opts or {}
    binary = opts.get("opencode_binary") or "opencode"
    cmd = [
        binary, "run",
        "--format", "json",
        "--model", model,
    ]
    cwd = _neutral_workdir(opts.get("neutral_cwd"))
    payload = _compose_stdin_prompt(system, prompt)
    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, input=payload, capture_output=True, text=True,
            timeout=timeout, cwd=cwd,
        )
    except subprocess.TimeoutExpired:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"timeout>{timeout}s", backend="opencode")
    except FileNotFoundError:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error="opencode CLI not found on PATH",
                          backend="opencode")
    except OSError as e:
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"os error launching opencode CLI: {e}",
                          backend="opencode")
    elapsed_ms = int((time.monotonic() - t0) * 1000)

    if proc.returncode != 0 and not proc.stdout.strip():
        return CallResult(ok=False, text="", model_requested=model,
                          model_served=None, effort=effort,
                          error=f"exit={proc.returncode}: {proc.stderr.strip()[:300]}",
                          backend="opencode")

    text, usage, stop_reason, provider_model, error, cost_usd, events = (
        _parse_opencode_output(proc.stdout)
    )
    if error is None and not text:
        if proc.returncode != 0:
            error = f"exit={proc.returncode}: {proc.stderr.strip()[:300]}"
        else:
            error = f"empty result (stop_reason={stop_reason})"

    return CallResult(
        ok=error is None and bool(text),
        text=text,
        model_requested=model,
        model_served=provider_model,
        served_all=None,
        provider_model=provider_model,
        effort=effort,
        input_tokens=int(usage.get("input_tokens", 0) or 0),
        output_tokens=int(usage.get("output_tokens", 0) or 0),
        cache_creation_input_tokens=int(usage.get("cache_write_tokens", 0) or 0),
        cache_read_input_tokens=int(usage.get("cache_read_tokens", 0) or 0),
        cost_usd=cost_usd,
        duration_ms=elapsed_ms,
        stop_reason=stop_reason,
        error=error,
        backend="opencode",
        raw={"events": events} if events is not None else None,
    )


_BACKENDS: dict[str, Callable[..., CallResult]] = {
    "claude_cli": _call_cli,
    "anthropic_api": _call_api,
    "ollama": _call_ollama,
    "openai_compat": _call_openai_compat,
}


def register_backend(name: str, fn: Callable[..., CallResult]) -> None:
    """Register a pluggable model backend adapter.

    Contract: ``fn(model, system, prompt, effort, timeout, opts) -> CallResult``.
    """
    if not name or not isinstance(name, str):
        raise ValueError(f"backend name must be a non-empty string, got {name!r}")
    _BACKENDS[name] = fn


register_backend("agy", _call_agy)
register_backend("opencode", _call_opencode)

# Error markers that will not heal on retry — fail fast instead of burning
# max_retries x timeout on them. Deliberately specific: a generic substring
# like "not found" could misclassify a transient error ("session not found")
# as permanent. Timeouts / 429s / 5xx never match these.
_PERMANENT_ERROR_MARKERS = (
    "claude cli not found",    # our canonical FileNotFoundError message
    "agy cli not found",       # agy CLI missing on PATH
    "opencode cli not found",  # opencode CLI missing on PATH
    "served_mismatch",         # deterministic while a fallback/repoint persists
    "model not found", "unknown model", "invalid model",
    "providermodelnotfounderror",
    "unknown option", "unrecognized option",
    "invalid_request", "not_found_error",
    "authentication", "permission", "billing",
    "try pulling",             # ollama: model not in the local library
    "does not support think",  # ollama: think sent to a non-thinking model
    # openai_compat: config-class HTTP codes (bad key, unknown model, rejected
    # param). 429 and 5xx are deliberately absent so they stay transient.
    "openai http 400", "openai http 401", "openai http 403", "openai http 404",
)


def _is_permanent_error(err) -> bool:
    return isinstance(err, str) and any(m in err.lower()
                                        for m in _PERMANENT_ERROR_MARKERS)


_DATED_SUFFIX = re.compile(r"-\d{8}$")
_ISO_DATE_SUFFIX = re.compile(r"-\d{4}-\d{2}-\d{2}$")
_GATEWAY_PREFIXES = frozenset({
    "anthropic", "google", "openai", "models", "x-ai", "xai", "deepseek",
    "moonshot", "moonshotai", "z-ai", "zhipu", "meta", "meta-llama",
    "qwen", "mistralai", "nvidia", "ibm-granite", "allenai", "tiiuae",
    "unsloth", "openrouter", "opencode",
})


def _strip_gateway_prefix(model_id: str) -> str:
    s = model_id.strip()
    if "/" in s:
        head, tail = s.split("/", 1)
        if head.lower() in _GATEWAY_PREFIXES and tail:
            return tail
    return s


def _matches_dated_alias(a: str, b: str, *, allow_iso_date: bool = False) -> bool:
    if a == b:
        return True
    patterns = (_DATED_SUFFIX, _ISO_DATE_SUFFIX) if allow_iso_date else (_DATED_SUFFIX,)
    for pat in patterns:
        if b.startswith(a) and pat.fullmatch(b[len(a):]):
            return True
        if a.startswith(b) and pat.fullmatch(a[len(b):]):
            return True
    return False


def verify_served(
    backend: str,
    requested: str,
    served: Optional[str],
    *,
    provider_model: Optional[str] = None,
) -> str:
    """Per-backend served-model provenance verifier.

    Returns one of three explicit states:
      - ``"verified"``: echoed model matches ``requested`` under backend rules.
      - ``"mismatched"``: echoed model proves a silent fallback to another model.
      - ``"unverified"``: backend omitted model attribution (never masquerades as verified).
    """
    echoed = served or provider_model
    if not echoed:
        return "unverified"

    be = (backend or "claude_cli").strip().lower()
    req = requested.strip()
    srv = echoed.strip()

    if be in ("claude_cli", "anthropic_api"):
        return "verified" if _matches_dated_alias(req, srv, allow_iso_date=False) else "mismatched"

    if be == "openai_compat":
        req_n = _strip_gateway_prefix(req)
        srv_n = _strip_gateway_prefix(srv)
        if _matches_dated_alias(req_n, srv_n, allow_iso_date=True):
            return "verified"
        if _matches_dated_alias(req, srv, allow_iso_date=True):
            return "verified"
        return "mismatched"

    if be == "opencode":
        req_n = _strip_gateway_prefix(req)
        srv_n = _strip_gateway_prefix(srv)
        if _matches_dated_alias(req_n, srv_n, allow_iso_date=True):
            return "verified"
        # OpenCode free tier routes `opencode/<model>-free` while events may echo `<model>`
        if req_n.endswith("-free") and _matches_dated_alias(req_n[:-5], srv_n, allow_iso_date=True):
            return "verified"
        return "mismatched"

    if be == "ollama":
        req_n = req[:-7] if req.endswith(":latest") else req
        srv_n = srv[:-7] if srv.endswith(":latest") else srv
        return "verified" if req_n == srv_n else "mismatched"

    if be == "agy":
        return "verified" if _matches_dated_alias(req, srv, allow_iso_date=True) else "mismatched"

    return "verified" if _matches_dated_alias(req, srv, allow_iso_date=True) else "mismatched"


def _served_matches(requested: str, served: Optional[str], backend: str = "claude_cli") -> bool:
    """True unless the serving model is provably different under backend rules."""
    return verify_served(backend, requested, served) != "mismatched"


# --------------------------------------------------------------------------- #
# Runner
# --------------------------------------------------------------------------- #


class Runner:
    def __init__(self, cfg: dict, cache_dir: str | Path = "cache"):
        rc = cfg["runner"]
        self.backend = rc.get("backend", "claude_cli")
        self.max_retries = int(rc.get("max_retries", 4))
        self.backoff = float(rc.get("retry_backoff_seconds", 5))
        self.timeout = int(rc.get("timeout_seconds", 240))
        self.max_parallel = int(rc.get("max_parallel", 8))
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._fn = _BACKENDS[self.backend]
        self._opts = {
            "tools": rc.get("tools", ""),
            "no_session_persistence": bool(rc.get("no_session_persistence", True)),
            # ollama backend knobs (ignored by the other backends)
            "ollama_host": _ollama_host(rc),
            "ollama_num_predict": int(rc.get("ollama_num_predict", 4096)),
            "ollama_num_ctx": int(rc.get("ollama_num_ctx", 8192)),
            # openai_compat backend knobs (ignored by the other backends)
            "openai_base_url": rc.get("openai_base_url", "https://api.openai.com/v1"),
            "openai_api_key_env": rc.get("openai_api_key_env", "OPENAI_API_KEY"),
            "openai_extra_body": rc.get("openai_extra_body") or {},
            "openai_map_effort": bool(rc.get("openai_map_effort", False)),
            "openai_api_shape": rc.get("openai_api_shape", "chat"),
            "openai_extra_headers": rc.get("openai_extra_headers") or {},
            # agy / opencode CLI backend knobs (ignored by other backends)
            "agy_binary": rc.get("agy_binary", "agy"),
            "agy_map_effort": bool(rc.get("agy_map_effort", False)),
            "opencode_binary": rc.get("opencode_binary", "opencode"),
            "neutral_cwd": rc.get("neutral_cwd"),
            "run_session": uuid.uuid4().hex,
        }
        self._lock = threading.Lock()
        self._spend = 0.0
        self._calls = 0

    # -- single call with cache + retry ------------------------------------ #
    def call(self, model: str, system: str, prompt: str, effort: str,
             run_index: int = 0, use_cache: bool = True,
             backend: Optional[str] = None,
             backend_opts: Optional[dict] = None) -> CallResult:
        # Per-call backend override (cohort entries may pin one, e.g. local
        # open-weights models via ollama). The effective backend is part of
        # the cache key, so entries never cross backends. backend_opts lets an
        # entry override backend options for itself (e.g. openai_api_shape,
        # openai_base_url) so one run can mix providers behind one backend.
        be = backend or self.backend
        fn = _BACKENDS[be]
        opts = {**self._opts, **backend_opts} if backend_opts else self._opts
        key = _cache_key(be, model, system, prompt, effort, run_index)
        cpath = self.cache_dir / f"{key}.json"
        if use_cache and cpath.exists():
            try:
                d = json.loads(cpath.read_text())
                # Reject entries served by the wrong model (silent-fallback
                # artifacts cached before this guard existed) so resumes
                # re-run them instead of laundering the contamination.
                prov = verify_served(
                    be,
                    d.get("model_requested") or model,
                    d.get("model_served"),
                    provider_model=d.get("provider_model"),
                )
                if d.get("ok") and prov != "mismatched":
                    r = CallResult(**{k: v for k, v in d.items()
                                      if k in CallResult.__dataclass_fields__})
                    r.provenance_status = prov
                    r.cache_hit = True
                    return r
            except Exception:
                pass  # corrupt cache entry - recompute

        last: Optional[CallResult] = None
        for attempt in range(1, self.max_retries + 1):
            r = fn(model, system, prompt, effort, self.timeout, opts)
            r.attempts = attempt
            r.called_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            with self._lock:
                self._spend += r.cost_usd  # every attempt costs real money
            prov = verify_served(
                be, model, r.model_served, provider_model=r.provider_model
            )
            r.provenance_status = prov
            if r.ok and prov == "mismatched":
                r.ok = False
                r.error = (
                    f"served_mismatch: requested {model}, "
                    f"served {r.model_served or r.provider_model}"
                )
            last = r
            if r.ok:
                break
            if _is_permanent_error(r.error):
                break  # retrying won't help; don't burn quota on it
            if attempt < self.max_retries:
                time.sleep(self.backoff * attempt)

        assert last is not None
        with self._lock:
            self._calls += 1
        if last.ok and use_cache:
            cpath.write_text(json.dumps(last.to_json(), ensure_ascii=False))
        return last

    # -- batch with bounded parallelism ------------------------------------ #
    def map(self, jobs: list[dict],
            on_done: Optional[Callable[[int, dict, CallResult], None]] = None
            ) -> list[CallResult]:
        """Each job dict: {model, system, prompt, effort, run_index[, backend,
        backend_opts]}."""
        results: list[Optional[CallResult]] = [None] * len(jobs)
        with cf.ThreadPoolExecutor(max_workers=self.max_parallel) as ex:
            fut_to_i = {
                ex.submit(self.call, j["model"], j["system"], j["prompt"],
                          j["effort"], j.get("run_index", 0),
                          backend=j.get("backend"),
                          backend_opts=j.get("backend_opts")): i
                for i, j in enumerate(jobs)
            }
            for fut in cf.as_completed(fut_to_i):
                i = fut_to_i[fut]
                r = fut.result()
                results[i] = r
                if on_done:
                    on_done(i, jobs[i], r)
        return results  # type: ignore

    @property
    def total_spend_usd(self) -> float:
        return self._spend

    @property
    def n_live_calls(self) -> int:
        return self._calls


if __name__ == "__main__":  # ad-hoc CLI check
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="claude_cli", choices=sorted(_BACKENDS))
    ap.add_argument("--model", default="claude-haiku-4-5-20251001")
    ap.add_argument("--prompt", default="What is 7+5? Reply with only the number.")
    ap.add_argument("--effort", default="low")
    args = ap.parse_args()
    cfg = {"runner": {"backend": args.backend, "max_parallel": 1}}
    r = Runner(cfg, cache_dir="cache").call(
        args.model,
        "You are answering a knowledge assessment. Follow instructions exactly.",
        args.prompt, args.effort)
    print(json.dumps(r.to_json(), indent=2))
