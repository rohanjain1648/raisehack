# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — Ollama Client
#  Thin wrapper over Ollama's local HTTP API (default 11434).
#  Everything here runs on-device: no external network calls.
#  Every request is recorded in net_monitor so the app can prove
#  — not just claim — that it never leaves the machine.
#
#  Ollama endpoints used:
#    POST /api/chat   — chat with tools + images (vision)
#    GET  /api/tags   — health / model availability check
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
import os
import base64
import requests

import net_monitor

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
# The Gemma multimodal model tag served by Ollama. Point this at your
# fine-tuned GGUF (see Modelfile) or a stock Gemma multimodal build.
# For true resource-constrained edge devices, gemma3:1b trades some
# quality for a much smaller footprint (~1GB vs ~3.3GB for 4b).
MODEL = os.environ.get("NUTRIVISION_MODEL", "gemma4:e4b")

# Approximate on-device footprint, for the UI's "edge profile" readout.
# Not authoritative — just enough to make the resource trade-off visible.
MODEL_FOOTPRINT_MB = {
    "gemma3:1b": 1000,
    "gemma3:4b": 3300,
    "gemma3:12b": 8100,
    "gemma3:27b": 17000,
    "gemma4:e4b": 9600,
}

# Gemma recommended sampling
DEFAULT_OPTIONS = {
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 64,
    "num_ctx": 4096,
}


class OllamaError(RuntimeError):
    pass


def is_available() -> tuple[bool, str]:
    """Returns (ok, detail). Used by the /health endpoint."""
    url = f"{OLLAMA_HOST}/api/tags"
    try:
        r = requests.get(url, timeout=3)
        r.raise_for_status()
        net_monitor.record(url, ok=True, purpose="health check")
        tags = [m.get("name", "") for m in r.json().get("models", [])]
        has_model = any(MODEL.split(":")[0] in t for t in tags)
        detail = f"model '{MODEL}' present" if has_model else f"model '{MODEL}' NOT pulled (run: ollama pull {MODEL})"
        return True, detail
    except requests.RequestException as e:
        net_monitor.record(url, ok=False, purpose="health check")
        return False, f"Ollama not reachable at {OLLAMA_HOST} ({e}). Start it with: ollama serve"


def footprint_mb() -> int | None:
    """Approximate on-disk/RAM footprint of the active model tag, if known."""
    return MODEL_FOOTPRINT_MB.get(MODEL)


def encode_image(image_bytes: bytes) -> str:
    """Base64-encode raw image bytes for Ollama's `images` field."""
    return base64.b64encode(image_bytes).decode("utf-8")


def build_vision_message(prompt: str, image_bytes: bytes) -> dict:
    """Ollama's chat message shape: images as a sibling field, not inline content."""
    return {"role": "user", "content": prompt, "images": [encode_image(image_bytes)]}


_supports_tools: bool | None = None


def supports_tools() -> bool:
    """
    Probe (once, cached) whether the current Ollama model accepts the native
    `tools` API. Stock gemma3 builds return 400 'does not support tools', in
    which case the agent falls back to a prompt-based protocol.
    """
    global _supports_tools
    if _supports_tools is not None:
        return _supports_tools
    url = f"{OLLAMA_HOST}/api/chat"
    try:
        r = requests.post(
            url,
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": "ping"}],
                "tools": [{"type": "function", "function": {
                    "name": "noop", "description": "probe",
                    "parameters": {"type": "object", "properties": {}}}}],
                "stream": False,
            },
            timeout=30,
        )
        net_monitor.record(url, ok=True, purpose="tool-support probe")
        _supports_tools = r.status_code != 400 or "does not support tools" not in r.text
    except requests.RequestException:
        net_monitor.record(url, ok=False, purpose="tool-support probe")
        _supports_tools = False
    return _supports_tools


# Running perf totals for the CURRENT agent turn. agent.py resets this at the
# start of each run_agent() call and reads it back for the response payload.
_perf = {"calls": 0, "eval_tokens": 0, "eval_ns": 0, "total_ns": 0}


def reset_perf() -> None:
    _perf.update(calls=0, eval_tokens=0, eval_ns=0, total_ns=0)


def perf_snapshot() -> dict:
    """
    Genuine on-device inference metrics for this turn, straight from Ollama's
    response (eval_count / eval_duration are real token + timing counters —
    not estimated), so the UI can show real tok/s instead of a claim.
    """
    tok_per_sec = 0.0
    if _perf["eval_ns"] > 0:
        tok_per_sec = round(_perf["eval_tokens"] / (_perf["eval_ns"] / 1e9), 1)
    return {
        "model_calls": _perf["calls"],
        "tokens_generated": _perf["eval_tokens"],
        "tokens_per_sec": tok_per_sec,
        "total_inference_ms": round(_perf["total_ns"] / 1e6),
    }


def chat(messages: list[dict], tools: list[dict] | None = None,
         options: dict | None = None, timeout: int = 120) -> dict:
    """
    One turn of Ollama chat. Returns the `message` object, which may contain
    `content` (text) and/or `tool_calls` (list of function calls Gemma wants).
    """
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {**DEFAULT_OPTIONS, **(options or {})},
    }
    if tools:
        payload["tools"] = tools

    url = f"{OLLAMA_HOST}/api/chat"
    try:
        r = requests.post(url, json=payload, timeout=timeout)
        r.raise_for_status()
        net_monitor.record(url, ok=True, purpose="chat")
    except requests.RequestException as e:
        net_monitor.record(url, ok=False, purpose="chat")
        raise OllamaError(f"Ollama chat failed: {e}") from e

    data = r.json()
    if "message" not in data:
        raise OllamaError(f"Unexpected Ollama response: {data}")

    # Ollama returns real token/timing counters per call — accumulate them.
    _perf["calls"] += 1
    _perf["eval_tokens"] += data.get("eval_count", 0) or 0
    _perf["eval_ns"] += data.get("eval_duration", 0) or 0
    _perf["total_ns"] += data.get("total_duration", 0) or 0

    return data["message"]
