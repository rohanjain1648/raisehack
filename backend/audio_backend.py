# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — Audio Backend (faster-whisper, CPU, offline)
#
#  Voice meal logs are transcribed on-device with Whisper-tiny via
#  faster-whisper, quantized to int8 and run on CPU — genuinely
#  edge-capable, no GPU required. The transcript (plain natural
#  language, e.g. "I had two chapatis and dal for lunch") is fed
#  straight into the SAME Gemma tool-calling loop as typed text —
#  Gemma does all the food-extraction reasoning, Whisper only does
#  speech-to-text.
#
#  Model is loaded LAZILY on first request and cached. First run
#  downloads the ~75MB tiny model once; every run after that is
#  fully offline.
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
import os
import tempfile

MODEL_SIZE = os.environ.get("NUTRIVISION_WHISPER_MODEL", "tiny")  # tiny ~75MB, CPU-friendly

_model = None


def is_available() -> tuple[bool, str]:
    """Report whether the on-device speech-to-text path can run. CPU-only — no GPU needed."""
    import importlib.util
    if importlib.util.find_spec("faster_whisper") is None:
        return False, "faster-whisper not installed (pip install faster-whisper)"
    return True, f"ready — whisper-{MODEL_SIZE} on CPU (int8, offline)"


def _get_model():
    """Lazy-load the CPU Whisper model (int8 quantized for a small edge footprint)."""
    global _model
    if _model is not None:
        return _model

    from faster_whisper import WhisperModel

    print(f"[audio] loading whisper-{MODEL_SIZE} (CPU, int8)...")
    _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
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
