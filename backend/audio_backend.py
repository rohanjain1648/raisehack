# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — Audio Backend (faster-whisper, on-device)
#
#  Voice meal logs are transcribed on-device with Whisper-tiny via
#  faster-whisper — genuinely edge-capable, GPU not required. The
#  transcript (plain natural language, e.g. "I had two chapatis and
#  dal for lunch") is fed straight into the SAME Gemma tool-calling
#  loop as typed text — Gemma does all the food-extraction
#  reasoning, Whisper only does speech-to-text.
#
#  NVIDIA bonus track: on a device with an NVIDIA GPU, faster-whisper
#  (built on CTranslate2 + cuBLAS/cuDNN) runs the SAME model on CUDA
#  instead of CPU int8 — same edge deployment, real inference speedup
#  on NVIDIA hardware. Devices without an NVIDIA GPU transparently
#  fall back to the original CPU/int8 path, so nothing changes for
#  CPU-only "edge" demos. Force a specific device with
#  NUTRIVISION_WHISPER_DEVICE=cpu|cuda (default: auto-detect).
#
#  Model is loaded LAZILY on first request and cached. First run
#  downloads the ~75MB tiny model once; every run after that is
#  fully offline.
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
import os
import tempfile

MODEL_SIZE = os.environ.get("NUTRIVISION_WHISPER_MODEL", "tiny")  # tiny ~75MB, CPU-friendly
DEVICE_PREF = os.environ.get("NUTRIVISION_WHISPER_DEVICE", "auto")  # auto | cpu | cuda

_model = None
_resolved_device: tuple[str, str] | None = None  # cached (device, compute_type)


def _cuda_available() -> bool:
    """True if an NVIDIA GPU is visible to CTranslate2 (faster-whisper's backend)."""
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False


def _resolve_device() -> tuple[str, str]:
    """Returns (device, compute_type), caching the NVIDIA GPU probe."""
    global _resolved_device
    if _resolved_device is not None:
        return _resolved_device
    if DEVICE_PREF == "cpu":
        _resolved_device = ("cpu", "int8")
    elif DEVICE_PREF == "cuda":
        _resolved_device = ("cuda", "float16")
    else:  # auto
        _resolved_device = ("cuda", "float16") if _cuda_available() else ("cpu", "int8")
    return _resolved_device


def is_available() -> tuple[bool, str]:
    """Report whether the on-device speech-to-text path can run."""
    import importlib.util
    if importlib.util.find_spec("faster_whisper") is None:
        return False, "faster-whisper not installed (pip install faster-whisper)"
    device, compute_type = _resolve_device()
    if device == "cuda":
        return True, f"ready — whisper-{MODEL_SIZE} on NVIDIA GPU (CUDA, {compute_type}, offline)"
    return True, f"ready — whisper-{MODEL_SIZE} on CPU ({compute_type}, offline)"


def _get_model():
    """Lazy-load the Whisper model on whichever device was resolved (NVIDIA GPU if present, else CPU)."""
    global _model
    if _model is not None:
        return _model

    from faster_whisper import WhisperModel

    device, compute_type = _resolve_device()
    print(f"[audio] loading whisper-{MODEL_SIZE} ({device}, {compute_type})...")
    _model = WhisperModel(MODEL_SIZE, device=device, compute_type=compute_type)
    print("[audio] whisper ready.")
    return _model


def transcribe_meal(audio_bytes: bytes, suffix: str = ".wav") -> str:
    """
    Transcribe a voice meal log to plain text, entirely on CPU/offline.
    Raises RuntimeError with a clear message if faster-whisper isn't installed.
    """
    ok, detail = is_available()
    if not ok:
        raise RuntimeError(f"Audio backend unavailable: {detail}")

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model = _get_model()
        segments, _info = model.transcribe(tmp_path, language="en", vad_filter=True)
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return text or "(could not make out any speech in the recording)"
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
