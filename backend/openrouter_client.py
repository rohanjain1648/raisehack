# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — OpenRouter Client (OpenRouter bonus track)
#
#  NutriVision runs 100% locally by default via Ollama (see
#  ollama_client.py) — that never changes. This module adds one
#  OPTIONAL cloud path: on hardware with no local Ollama/GPU, the
#  exact same agent loop in agent.py can burst to a Gemma model
#  hosted on OpenRouter instead. The model is still Gemma — only
#  the compute moves off-device — so the "runs Gemma" claim holds
#  in both modes.
#
#  Selected via model_client.py, which prefers Ollama and only
#  falls back here (NUTRIVISION_BACKEND=auto, the default) when
#  Ollama is unreachable AND an OpenRouter API key is configured.
#  Force it explicitly with NUTRIVISION_BACKEND=openrouter.
#
#  Docs: https://openrouter.ai/docs
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
import os
import base64
import time
import requests

import net_monitor

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_HOST = os.environ.get("OPENROUTER_HOST", "https://openrouter.ai/api/v1")
# A Gemma model served on OpenRouter — keeps this a genuine "Gemma" backend,
# just cloud-hosted rather than local.
MODEL = os.environ.get("OPENROUTER_MODEL", "google/gemma-3-27b-it")

DEFAULT_OPTIONS = {"temperature": 1.0, "top_p": 0.95}


class OpenRouterError(RuntimeError):
    pass


def is_available() -> tuple[bool, str]:
    if not OPENROUTER_API_KEY:
        return False, "OPENROUTER_API_KEY not set"
    return True, f"OpenRouter cloud backend ready — model '{MODEL}'"


def footprint_mb():
    return None  # cloud-hosted; there is no on-device footprint to report


def encode_image(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


def build_vision_message(prompt: str, image_bytes: bytes) -> dict:
    """OpenAI-style multimodal message shape (OpenRouter is OpenAI-compatible)."""
    b64 = encode_image(image_bytes)
    return {
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ],
    }


def supports_tools() -> bool:
    return True  # google/gemma-3-* on OpenRouter supports OpenAI-style tool calling


# Running perf totals for the current agent turn, mirroring ollama_client's
# shape so the frontend's Edge Perf HUD works unmodified in cloud mode too.
# There's no real device-side eval_count/eval_duration from a cloud API, so
# tokens come from the API's `usage` block and timing is wall-clock.
_perf = {"calls": 0, "eval_tokens": 0, "eval_ns": 0, "total_ns": 0}


def reset_perf() -> None:
    _perf.update(calls=0, eval_tokens=0, eval_ns=0, total_ns=0)


def perf_snapshot() -> dict:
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
    One turn against OpenRouter's OpenAI-compatible /chat/completions endpoint.
    Returns a message dict shaped like Ollama's: {"role", "content", "tool_calls"?}
    so agent.py's tool-calling loops work against either backend unmodified.
    """
    if not OPENROUTER_API_KEY:
        raise OpenRouterError("OPENROUTER_API_KEY not set — cannot use the OpenRouter cloud backend")

    payload = {
        "model": MODEL,
        "messages": messages,
        **{**DEFAULT_OPTIONS, **(options or {})},
    }
    if tools:
        payload["tools"] = tools

    url = f"{OPENROUTER_HOST}/chat/completions"
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}
    start = time.perf_counter_ns()
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        r.raise_for_status()
        net_monitor.record(url, ok=True, purpose="cloud chat (OpenRouter/Gemma)")
    except requests.RequestException as e:
        net_monitor.record(url, ok=False, purpose="cloud chat (OpenRouter/Gemma)")
        raise OpenRouterError(f"OpenRouter chat failed: {e}") from e
    elapsed_ns = time.perf_counter_ns() - start

    data = r.json()
    choices = data.get("choices") or []
    if not choices:
        raise OpenRouterError(f"Unexpected OpenRouter response: {data}")
    message = choices[0].get("message", {})

    usage = data.get("usage", {}) or {}
    _perf["calls"] += 1
    _perf["eval_tokens"] += usage.get("completion_tokens", 0) or 0
    _perf["eval_ns"] += elapsed_ns
    _perf["total_ns"] += elapsed_ns

    return message
