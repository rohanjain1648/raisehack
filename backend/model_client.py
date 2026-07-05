# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — Model Backend Selector
#
#  Default behaviour is UNCHANGED: Gemma served locally via Ollama,
#  fully offline (ollama_client.py). This module adds one optional
#  cloud path — OpenRouter (openrouter_client.py), also serving
#  Gemma — so agent.py can talk to "the model" without caring which
#  engine is actually running it. Nobody who leaves the defaults
#  alone sees any behaviour change: NUTRIVISION_BACKEND defaults to
#  "auto", which only reaches for OpenRouter if Ollama is genuinely
#  unreachable and an OpenRouter API key is configured.
#
#  NUTRIVISION_BACKEND:
#    auto        (default) prefer local Ollama; fall back to the
#                OpenRouter cloud Gemma backend only if Ollama is
#                unreachable.
#    ollama      force local-only — identical to the original,
#                single-backend behaviour.
#    openrouter  force the cloud Gemma backend.
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
import os

import ollama_client as _ollama
import openrouter_client as _openrouter

BACKEND = os.environ.get("NUTRIVISION_BACKEND", "auto")


class ModelError(RuntimeError):
    pass


_active = None


def _pick():
    global _active
    if _active is not None:
        return _active
    if BACKEND == "openrouter":
        _active = _openrouter
    elif BACKEND == "ollama":
        _active = _ollama
    else:  # auto
        ok, _ = _ollama.is_available()
        _active = _ollama if ok else _openrouter
    return _active


def active_backend_name() -> str:
    return "ollama (local, offline)" if _pick() is _ollama else "openrouter (cloud, Gemma)"


def is_available() -> tuple[bool, str]:
    return _pick().is_available()


def model_name() -> str:
    return _pick().MODEL


def footprint_mb():
    return _pick().footprint_mb()


def supports_tools() -> bool:
    return _pick().supports_tools()


def build_vision_message(prompt: str, image_bytes: bytes) -> dict:
    return _pick().build_vision_message(prompt, image_bytes)


def reset_perf() -> None:
    _pick().reset_perf()


def perf_snapshot() -> dict:
    return _pick().perf_snapshot()


def chat(messages: list[dict], tools: list[dict] | None = None,
         options: dict | None = None, timeout: int = 120) -> dict:
    backend = _pick()
    try:
        return backend.chat(messages, tools=tools, options=options, timeout=timeout)
    except (_ollama.OllamaError, _openrouter.OpenRouterError) as e:
        raise ModelError(str(e)) from e
