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

---

## Partner bonus tracks

Everything above is unchanged and still the default. Each track below is opt-in.

### OpenRouter — cloud Gemma fallback
```bash
export OPENROUTER_API_KEY=sk-or-...              # Windows: $env:OPENROUTER_API_KEY="sk-or-..."
export NUTRIVISION_BACKEND=openrouter            # or leave "auto" to fall back automatically
uvicorn main:app --port 8000
```
`/api/health` now reports `"backend": "openrouter (cloud, Gemma)"`. Leaving `NUTRIVISION_BACKEND` at its default (`auto`) keeps the app 100% local unless Ollama is actually unreachable.

### NVIDIA — CUDA-accelerated audio
No setup beyond having an NVIDIA GPU + CUDA/cuDNN available — `audio_backend.py` detects it automatically. To confirm or force it:
```bash
export NUTRIVISION_WHISPER_DEVICE=cuda   # or "cpu" to force CPU, "auto" (default) to detect
```
Check `/api/health`'s `audio_detail` field — it reports `NVIDIA GPU (CUDA, ...)` vs `CPU (...)`.

### Nebius — GPU cloud fine-tuning
In `train_nutrivision.py`'s `TrainConfig`, set:
```python
nebius_upload: bool = True
nebius_bucket: str  = "your-nebius-bucket"
```
```bash
pip install boto3
export NEBIUS_ACCESS_KEY_ID=...
export NEBIUS_SECRET_ACCESS_KEY=...
python train_nutrivision.py     # run this on a Nebius GPU VM/instance
```
The trained LoRA adapter and GGUF export are uploaded to Nebius Object Storage after training completes.

### Cloudflare — Pages deployment
```bash
cd frontend
npm install
echo "VITE_API_BASE=https://your-backend-host:8000/api" > .env.production
npm run deploy:cloudflare        # builds, then `wrangler pages deploy dist`
```
Requires a (free) Cloudflare account and `wrangler login` once. The backend + Ollama keep running wherever they already do — only the static PWA shell moves to Cloudflare's edge.

### SUSE — containerized deployment
```bash
docker compose up --build
```
Builds `backend/Dockerfile` and `frontend/Dockerfile`, both on SUSE Linux Enterprise Base Container Images (`registry.suse.com/bci/*`), and serves the frontend via nginx on port 8080 / backend on 8000. Ollama is expected to already be running on the host — see `docker-compose.yml`'s comments for Linux vs. Docker Desktop networking.
