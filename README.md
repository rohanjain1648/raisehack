# 🥗 NutriVision Edge

**An autonomous nutrition coach that runs Gemma entirely on-device — no GPU, no cloud, nothing leaves the machine.**

[![Gemma](https://img.shields.io/badge/Model-Gemma-4285F4?style=flat-square)](https://ollama.com/library/gemma3)
[![Runtime: Ollama](https://img.shields.io/badge/Runtime-Ollama-000000?style=flat-square)](https://ollama.com)
[![Offline](https://img.shields.io/badge/Network-100%25%20Offline-34d399?style=flat-square)]()
[![CPU only](https://img.shields.io/badge/Hardware-CPU%20only-orange?style=flat-square)]()

> Built for **RAISE Summit — Google DeepMind Remote Track**:
> **"The Edge / On-Device Track: Best mobile, web, or edge application running Gemma locally for offline, privacy-first inference."**

---

## Table of contents
1. [The track, clause by clause](#the-track-clause-by-clause)
2. [What it does](#what-it-does)
3. [How Gemma is actually used](#how-gemma-is-actually-used)
4. [Architecture](#architecture)
5. [Edge & privacy features](#edge--privacy-features)
6. [Repository structure](#repository-structure)
7. [Quickstart](#quickstart)
8. [Configuration](#configuration)
9. [Relationship to the parent repo](#relationship-to-the-parent-repo)
10. [Notes](#notes)

---

## The track, clause by clause

The brief is short, but every clause is a separate requirement this project was built to satisfy explicitly — not incidentally:

| Clause | Requirement | How NutriVision Edge satisfies it |
| --- | --- | --- |
| *"...running **Gemma**..."* | The model must literally be Gemma, doing real work — not a wrapper around another provider. | Every reasoning step — perception, tool selection, coaching — is produced by Gemma. See [How Gemma is actually used](#how-gemma-is-actually-used). |
| *"...**locally**..."* | Inference must execute on the user's own hardware, not a remote API call to a hosted model. | Gemma is served by **Ollama** on `localhost:11434`. Audio transcription runs via **faster-whisper** on CPU. Neither has a cloud counterpart in this app. |
| *"...for **offline**..."* | The app must function with no network connectivity at all. | Verified: disconnect networking after startup and the app is unaffected. The **Network Sentinel** panel proves this live with a real backend-side call log, not a claim. |
| *"...**privacy-first** inference."* | User data must not need to leave the device to be useful, and the user must control it. | The nutrition journal is a local file. **Export** and **Delete all data** are one-click, local-only actions. The model is never given more context than the current session. |
| *"Best **mobile, web, or edge** application..."* | Must run in one of these three deployment forms. | A web app built with React, shipped as an **installable PWA** (manifest + service worker) — installable to a phone home screen with no app-store dependency, satisfying "mobile" and "web" simultaneously. |

## What it does

Show NutriVision a meal photo, or say what you ate, and it:

1. **Perceives** the input — a plate photo (Gemma vision) or a voice log (Whisper, CPU).
2. **Reasons autonomously** — Gemma is handed a set of tools and decides, on its own, which to call and in what order: look up nutrition → log the meal → check today's totals → check goal progress → suggest what's next.
3. **Coaches** — a final natural-language reply, grounded entirely in tool results.

Every tool call Gemma makes is rendered live in the UI as it happens — this is the "autonomous agent" pillar made visible, not just architected.

## How Gemma is actually used

This section exists because "we used Gemma" is a claim every entrant will make. Here is exactly where and how, at the code level.

### 1. Vision-to-text (multimodal perception)
When a meal photo is submitted, `agent.py`'s `describe_image()` sends it straight to Gemma through Ollama's chat API, attaching the image as base64 on the message's `images` field:
```python
msg = {"role": "user", "content": VISION_PROMPT, "images": [oc.encode_image(image_bytes)]}
result = oc.chat([msg], tools=None)
```
Gemma returns a structured food list ("pizza — 2 servings"), which becomes the input to the reasoning stage below. This is a single, narrow prompt — Gemma is asked to do exactly one thing (perceive), not asked to perceive *and* reason in the same call. See [Architecture](#architecture) for why that split matters for a small model.

### 2. Native function calling (the agentic core)
`tools.py` defines six tools as JSON schemas (`TOOL_SCHEMAS`) in Ollama's function-calling format — `lookup_nutrition`, `log_meal`, `get_daily_summary`, `check_goal_progress`, `suggest_next_meal`, `set_user_goal`. These are passed to Gemma via Ollama's `tools` parameter. When the model supports it, Gemma's response includes a `tool_calls` array — Gemma choosing, unprompted per-turn, which function to invoke and with what arguments. `agent.py`'s `_native_loop()` executes each call and feeds the result back as a `role: "tool"` message, repeating until Gemma responds with plain text instead of a tool call.

### 3. Prompt-based function calling (the fallback that makes this model-agnostic)
Not every Gemma build/quantization accepts Ollama's native `tools` field — a stock `gemma3:4b` pull returns `400: does not support tools`. Rather than require a specific blessed build, `ollama_client.supports_tools()` probes this at runtime, and `agent.py`'s `_prompted_loop()` falls back to a **prompt-engineered protocol**: Gemma is instructed to emit one JSON object per turn — `{"tool": "...", "arguments": {...}}` to act, or `{"final": "..."}` to answer — which is parsed, executed, and fed back exactly like the native path. Both loops produce an identical trace shape, so the UI (and the judge) can't tell which engine ran — verified live: a stock `gemma3:4b`, offline, autonomously chained **7 tool calls** for a single meal log, arriving at a reply where every number (calories, protein, remaining budget) was exactly correct.

### 4. Grounded, constrained generation
The system prompt is explicit: Gemma must never invent a nutrition number — only report what a tool returned. This is enforced architecturally, not just requested: `lookup_nutrition`, `log_meal`, `get_daily_summary`, and `check_goal_progress` do all arithmetic in plain Python against a local knowledge base. Gemma's job is orchestration and communication across many turns while respecting that constraint — a nontrivial instruction-following demand in its own right, especially in the fallback mode where Gemma must also self-police its own output format (strict JSON, one action per turn).

### 5. Real, measured on-device performance
Ollama's response payload includes genuine token/timing counters (`eval_count`, `eval_duration`, `total_duration`) — not estimates. `ollama_client.py` accumulates these across every call in a turn and `agent.py` returns them as `perf`; the frontend's `EdgePerf` panel shows real tokens/sec and total inference time. This turns "Gemma runs fast on CPU" from an assertion into a number a judge can watch update.

### 6. Model tiers — the edge deployment tradeoff
The app defaults to `gemma3:4b` (~3.3GB) but is a one-line env var away from `gemma3:1b` (~1GB) for genuinely constrained hardware, or larger tags (`12b`, `27b`) if more headroom is available. `ollama_client.MODEL_FOOTPRINT_MB` maps known tags to an approximate footprint, surfaced in the UI — an explicit acknowledgment that "edge" is a spectrum, not a single checkbox.

### 7. Path to a fine-tuned Gemma (optional, not required)
The parent repo includes a QLoRA fine-tuning pipeline (via Unsloth) that produces a domain-tuned Gemma checkpoint, exportable as a GGUF and registered with Ollama through `backend/Modelfile`. This app runs completely — every capability above — on a stock, untrained `gemma3:4b` pull; fine-tuning is quality polish, never a prerequisite to functioning.

## Architecture

### System overview
```mermaid
graph TB
    subgraph Client["🖥️ Client — React + TypeScript + Three.js (installable PWA)"]
        UI["Upload Panel<br/>photo · voice · text"]
        Trace["Agent Trace Panel"]
        Dash["Daily Dashboard + 3D Macro Orb"]
        Net["Network Sentinel"]
        Priv["Privacy Controls"]
        Perf["Edge Perf HUD"]
    end

    subgraph Backend["⚙️ FastAPI Backend — Python, CPU-only"]
        Main["main.py — REST endpoints"]
        Agent["agent.py — autonomous tool-calling loop"]
        Tools["tools.py — 6 agent tools"]
        DB[("nutrition_db.py<br/>local knowledge base")]
        Journal[("journal_state.json<br/>local file")]
        Monitor["net_monitor.py — network sentinel"]
    end

    subgraph OnDevice["🧠 On-Device Inference — no GPU anywhere"]
        Ollama["Ollama :11434<br/>Gemma GGUF"]
        Whisper["faster-whisper<br/>Whisper-tiny, int8"]
    end

    UI -->|"multipart/form-data"| Main
    Main --> Agent
    Agent -->|"vision + tool calls"| Ollama
    Agent -->|"speech-to-text"| Whisper
    Agent --> Tools
    Tools --> DB
    Tools --> Journal
    Main --> Monitor
    Ollama -.->|"call logged"| Monitor
    Whisper -.->|"call logged"| Monitor
    Main --> Trace
    Main --> Dash
    Main --> Perf
    Monitor --> Net
    Main --> Priv
```

### One agent turn, sequenced
```mermaid
sequenceDiagram
    actor User
    participant FE as React Frontend
    participant API as FastAPI (main.py)
    participant Agent as agent.py
    participant Gemma as Gemma (Ollama)
    participant Tools as tools.py
    participant W as faster-whisper

    User->>FE: uploads meal photo, taps Analyze
    FE->>API: POST /api/agent (image)
    API->>Agent: run_agent(text, image_bytes)
    Agent->>Gemma: vision prompt + image (Stage 1a)
    Gemma-->>Agent: "pizza — 2 servings\ncaesar salad — 1 serving"
    Note over Agent,W: (if a voice log is sent instead,<br/>Whisper transcribes it here, CPU-only)
    Agent->>Gemma: tool schemas + perceived content (Stage 2)
    loop autonomous tool-calling
        Gemma-->>Agent: tool_call — lookup_nutrition("pizza", 2)
        Agent->>Tools: lookup_nutrition(pizza, 2)
        Tools-->>Agent: calories 532, protein_g 22, ...
        Agent->>Gemma: tool result
        Gemma-->>Agent: tool_call — log_meal(...)
        Agent->>Tools: log_meal(...)
        Tools-->>Agent: logged true
        Note over Gemma,Agent: repeats for each food item,<br/>then get_daily_summary,<br/>check_goal_progress, suggest_next_meal
    end
    Gemma-->>Agent: final reply (no tool call)
    Agent-->>API: reply, trace, perf, summary
    API-->>FE: JSON response
    FE-->>User: coach reply + live trace + dashboard update
```

### Tool-calling engine selection — native vs. prompted fallback
```mermaid
stateDiagram-v2
    [*] --> ProbeCapability
    ProbeCapability --> NativeToolsAPI: Ollama accepts the `tools` field
    ProbeCapability --> PromptedFallback: 400 "does not support tools"

    state NativeToolsAPI {
        [*] --> SendToolSchemas
        SendToolSchemas --> ParseToolCalls
        ParseToolCalls --> ExecuteTools
        ExecuteTools --> SendToolSchemas: more tools needed
        ExecuteTools --> [*]: final answer
    }

    state PromptedFallback {
        [*] --> EmitJSONAction
        EmitJSONAction --> ParseJSON
        ParseJSON --> ExecuteTool
        ExecuteTool --> EmitJSONAction: tool action
        ExecuteTool --> [*]: final action
    }

    NativeToolsAPI --> [*]
    PromptedFallback --> [*]
```

### Data flow — why the Network Sentinel always reads zero
```mermaid
flowchart LR
    subgraph Device["This machine — nothing crosses the boundary"]
        direction TB
        A["Camera / Mic / Keyboard"] --> B["React App"]
        B --> C["FastAPI Backend"]
        C --> D["Ollama — Gemma GGUF"]
        C --> E["faster-whisper"]
        C --> F[("Local journal.json")]
        D --> C
        E --> C
        C --> B
    end
    X(("Internet")) -.->|"❌ never contacted"| Device
```

### Backend module dependencies
```mermaid
graph TD
    subgraph backend["backend/"]
        main["main.py"]
        agent["agent.py"]
        ollama_client["ollama_client.py"]
        tools["tools.py"]
        nutrition_db["nutrition_db.py"]
        audio_backend["audio_backend.py"]
        net_monitor["net_monitor.py"]
    end
    main --> agent
    main --> tools
    main --> net_monitor
    main --> audio_backend
    agent --> ollama_client
    agent --> tools
    agent --> audio_backend
    tools --> nutrition_db
    ollama_client --> net_monitor
```

### Frontend component tree
```mermaid
graph TD
    App --> UploadPanel
    App --> AgentTrace
    App --> DailyDashboard
    App --> NetworkSentinel
    App --> PrivacyControls
    App --> EdgePerf
    DailyDashboard --> MacroOrb
```

## Edge & privacy features

- **Network Sentinel** (`backend/net_monitor.py`) — every outbound request the backend makes is logged with its host; `/api/network-log` exposes a live `fully_offline` boolean the UI displays in real time.
- **Data ownership** (`/api/export`, `/api/delete-all`) — the full local journal, downloadable or permanently erasable in one action. Deliberately *not* exposed as an agent tool — the model should never decide to delete your data.
- **On-device performance HUD** — real token/timing counters straight from Ollama's response, surfaced as tok/s and total inference time.
- **PWA install** — `frontend/public/manifest.webmanifest` + `sw.js` make the app installable on mobile/desktop with an offline-capable shell.
- **No hidden network calls** — even UI font loading was audited; there's no `fonts.googleapis.com` or other CDN call anywhere, so the Network Sentinel's `0` is airtight.

## Repository structure

```
nutrivision-raisehack/
├── backend/
│   ├── main.py              # FastAPI app — REST endpoints
│   ├── agent.py              # the autonomous tool-calling loop (native + prompted)
│   ├── ollama_client.py       # Ollama HTTP client, perf tracking, capability probe
│   ├── audio_backend.py       # Whisper-tiny speech-to-text (CPU, offline)
│   ├── tools.py               # 6 agent tools + data export/delete
│   ├── nutrition_db.py        # local nutrition knowledge base
│   ├── net_monitor.py         # network sentinel (offline proof)
│   ├── Modelfile               # optional: register a fine-tuned Gemma GGUF with Ollama
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   ├── types.ts
│   │   └── components/
│   │       ├── UploadPanel.tsx
│   │       ├── AgentTrace.tsx
│   │       ├── DailyDashboard.tsx
│   │       ├── MacroOrb.tsx
│   │       ├── NetworkSentinel.tsx
│   │       ├── PrivacyControls.tsx
│   │       └── EdgePerf.tsx
│   └── public/
│       ├── manifest.webmanifest
│       ├── sw.js
│       └── icon.svg
├── demo/                     # video script for a recorded walkthrough
├── BLOG.md                   # long-form technical deep dive
├── RAISE_PITCH.md            # submission-form-ready pitch
└── DEPLOYMENT.md             # run & deployment guide
```

## Quickstart

### 0. Prerequisites
- [Ollama](https://ollama.com) installed and running (`ollama serve`)
- Python 3.10+ and Node 18+ — **no GPU required for anything**

### 1. Get a Gemma model into Ollama
```bash
ollama pull gemma3:4b        # ~3.3GB, balanced quality/speed
# or: ollama pull gemma3:1b  # ~1GB, best for constrained/edge hardware
```

### 2. Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

Open the app, snap a meal photo, say a voice log, or type "I had two chapatis and dal" — watch the agent autonomously log it and coach you, while the Network Sentinel confirms zero external calls.

## Configuration

| Var | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama is served |
| `NUTRIVISION_MODEL` | `gemma3:4b` | The Ollama model tag to use |
| `NUTRIVISION_WHISPER_MODEL` | `tiny` | faster-whisper model size (CPU) |

## Relationship to the parent repo

This app is a from-scratch Edge/On-Device build derived from an earlier Kaggle-hackathon project in the parent repo. It reuses the offline agent architecture but replaces the GPU-only audio path with a genuinely CPU-capable one, and adds the network-proof, privacy, performance, and PWA features documented above — all specific to this track's rubric.
- `train_nutrivision.py` / `dataset_builder.py` (parent repo) → optional QLoRA fine-tune + GGUF export (feeds `backend/Modelfile`)
- **`nutrivision-raisehack/`** (this folder) → the CPU-only, edge-first agentic web app

## Notes

- Nutrition values are estimates from a local knowledge base — informational, not medical advice.
- The daily journal is a local JSON file (`backend/journal_state.json`); "Reset today" clears it for clean demos, "Delete all data" wipes it permanently.
