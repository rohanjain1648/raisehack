# 🚀 NutriVision Edge — Deployment & Run Guide

## TL;DR

**Everything runs on CPU. No GPU, no cloud account, no Colab required — anywhere.**

| Modality | Backend | Needs GPU? |
| --- | --- | --- |
| Vision + text + **tool calling** | Ollama (Gemma GGUF) | No |
| **Audio** (voice meal logs) | faster-whisper (Whisper-tiny, int8) | No |

This is a genuine simplification, not a compromise: the earlier design routed audio through a GPU-only fine-tuned model. It now transcribes speech on-device with Whisper-tiny (CPU, ~75MB, int8-quantized), and hands the plain-text transcript to the same Gemma tool-calling loop used for typed text — Gemma still does all the reasoning, Whisper only does speech-to-text. The whole stack is edge-capable end to end.

## Run it (5 minutes)

```bash
# 1. Pull a Gemma model into Ollama (once)
ollama pull gemma3:4b        # ~3.3GB, balanced
# or: ollama pull gemma3:1b  # ~1GB, best for constrained/edge hardware

# 2. Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --port 8000

# 3. Frontend
cd frontend
npm install
npm run dev        # http://localhost:5173
```

**Proof it's offline:** turn off Wi-Fi after step 3 loads. Everything keeps working. The app's own **Network Sentinel** panel shows a live, real count of external hosts contacted — it should always read `0`.

## Installing as a mobile / edge app (PWA)

The frontend ships a web manifest + service worker, so it's installable straight from the browser — no app store, no native build:

- **Desktop Chrome/Edge:** address-bar install icon → "Install NutriVision Edge."
- **Android Chrome:** menu → "Add to Home screen."
- **iOS Safari:** Share sheet → "Add to Home Screen."

Once installed, the app shell is cached by the service worker, satisfying the "mobile" half of "mobile, web, or edge" without any native mobile codebase.

## Production build

```bash
cd frontend
npm run build      # outputs frontend/dist (static, deploy anywhere)
```
For a non-proxied deploy, point `src/api.ts`'s `BASE` constant at your backend URL. The backend itself has no external dependency to configure — it only ever talks to `localhost:11434` (Ollama) and the local Whisper model.

## Environment variables

| Var | Default | Used by |
| --- | --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` | vision + text + tool calling |
| `NUTRIVISION_MODEL` | `gemma3:4b` | Ollama model tag — try `gemma3:1b` for a smaller edge footprint |
| `NUTRIVISION_WHISPER_MODEL` | `tiny` | faster-whisper model size (CPU) |

## Optional: use your own fine-tuned Gemma GGUF
If you've fine-tuned Gemma on a nutrition dataset (see the parent repo's `train_nutrivision.py` for a QLoRA/Unsloth pipeline), register the exported GGUF with Ollama:
```bash
cd backend
ollama create nutrivision -f Modelfile
export NUTRIVISION_MODEL=nutrivision   # Windows: $env:NUTRIVISION_MODEL="nutrivision"
```
This is polish, not a prerequisite — the app is a complete Edge/On-Device entry on a stock `gemma3:4b` pull with zero training.
