# 🥗 NutriVision Edge

**An autonomous nutrition coach that runs Gemma entirely on-device — no GPU, no cloud, nothing leaves the machine.**

[![Gemma](https://img.shields.io/badge/Model-Gemma-4285F4?style=flat-square)](https://ollama.com/library/gemma3)
[![Runtime: Ollama](https://img.shields.io/badge/Runtime-Ollama-000000?style=flat-square)](https://ollama.com)
[![Offline](https://img.shields.io/badge/Network-100%25%20Offline-34d399?style=flat-square)]()
[![CPU only](https://img.shields.io/badge/Hardware-CPU%20only-orange?style=flat-square)]()

> Built for **RAISE Summit — Google DeepMind Remote Track**:
> **"The Edge / On-Device Track: Best mobile, web, or edge application running Gemma locally for offline, privacy-first inference."**

📺 [Demo video](https://youtu.be/5JLAt6kcBAU) · 📝 [Blog post](https://medium.com/@rohanjain200461/nutrivision-agent-31cda30a120d) · 📓 [NotebookLM](https://notebooklm.google.com/notebook/1943fd62-7084-4f5f-8106-f3bf90a7f55e)

---

## 📋 Table of Contents

| # | Section | | # | Section |
| --- | --- | --- | --- | --- |
| 1 | [The Problem](#1-the-problem) | | 12 | [Nutrition Scoring Engine](#12-nutrition-scoring-engine) |
| 2 | [The Solution](#2-the-solution) | | 13 | [Grounded Generation & Validation](#13-grounded-generation--validation) |
| 3 | [Innovation & Differentiators](#3-innovation--differentiators) | | 14 | [Capability Probing & Fallback Escalation](#14-capability-probing--fallback-escalation) |
| 4 | [Feature Matrix](#4-feature-matrix) | | 15 | [Security & Compliance](#15-security--compliance) |
| 5 | [System Architecture](#5-system-architecture) | | 16 | [Scalability Strategy](#16-scalability-strategy) |
| 6 | [Application Layer Architecture](#6-application-layer-architecture) | | 17 | [Real-World Use Cases](#17-real-world-use-cases) |
| 7 | [Data Model & Local Storage Schema](#7-data-model--local-storage-schema) | | 18 | [Cost & Resource Footprint](#18-cost--resource-footprint) |
| 8 | [User Journey Flows](#8-user-journey-flows) | | 19 | [Track & Rubric Alignment](#19-track--rubric-alignment) |
| 9 | [Frontend Component Structure](#9-frontend-component-structure) | | 20 | [Installation & Setup](#20-installation--setup) |
| 10 | [Tech Stack Deep Dive](#10-tech-stack-deep-dive) | | 21 | [Project Structure](#21-project-structure) |
| 11 | [UI/UX Design System](#11-uiux-design-system) | | 22 | [Why NutriVision Edge Will Win](#22-why-nutrivision-edge-will-win) |

---

## 1. The Problem

It's 9:40pm. You just finished eating — two slices of pizza, a caesar salad, and (let's be honest) three bites of someone else's dessert — and now you're standing in your kitchen holding your phone, about to do the single most tedious ritual in modern health tech: *logging it.*

You open the app. You type "pizza." Forty-two results come back: *Pizza, cheese, frozen* / *Pizza, meat, thin crust* / *Pizza Hut® Personal Pan®, large*. None of them are your pizza. You pick the closest-looking one, then face a serving-size dropdown offering "1 slice (1/8 of a 14" pie)" and try to remember whether your slice was that slice. You repeat this for the salad. Then the dressing, because the app doesn't bundle it in. Then you give up on the three bites of dessert entirely, because typing "three bites of my friend's tiramisu" into a search box that wants a SKU is where most people's willpower actually runs out — not at the eating, at the *paperwork*.

Ninety seconds later, you've logged something that's maybe 70% accurate. Tomorrow, tired after a longer day, you won't bother at all. This is not a willpower failure. It's a UX failure wearing a diet-culture costume: **the industry decided the fix for "logging is tedious" was a bigger database**, or barcode scanning, or a slicker dropdown. All of those treat the symptom — *search is slow* — while leaving the actual disease untouched: *search should not need to exist at all.* You already know what you ate. The only reason you're negotiating with a dropdown is that the app can't understand you when you just say it.

There's a second problem sitting underneath that one, and it's a lot less talked about because it's less annoying and more invasive. **What you eat is one of the more revealing datasets you generate about yourself, and almost nobody treats it that way.** A logged pattern of skipped meals can be the first visible sign of an eating disorder. A sudden shift toward low-sugar, high-protein logging can be a diabetes diagnosis playing out in real time. A specific set of dietary restrictions can out someone's religion. A change in what a woman logs, and when, can reveal a pregnancy before she's told a single person. None of that requires the user to explicitly disclose anything — it falls out of the data by itself, to anyone looking. And the mainstream way every "smart" nutrition app removes the search-box friction is to send your photos, your voice notes, and your running meal history to a cloud API, forever, so a model somewhere else can look at your plate for you. Nobody hides this exactly, but nobody centers it either — it's the trade the user makes without ever really being asked: *convenience, for a permanent off-device copy of some of the most personal behavioral data they generate.*

So the actual problem — the one this project set out to solve, not a simplified version of it — is the conjunction of both halves at once, because solving either one alone is easy and solving neither is the industry status quo:

- **Friction:** logging has to go from "search, guess, type" to "point a camera, or just say the sentence you'd say to a friend."
- **Privacy:** the intelligence that removes that friction has to do its reasoning *on the device*, not by shipping the plate photo and the voice note to somebody else's server first.

Almost every existing product picks one side and calls it a philosophy. A cloud-based AI coach nails the friction problem and makes the privacy problem strictly worse — now a company has your dinner *and* your microphone recording of it. A purely local, "dumb" barcode scanner is genuinely private, but does nothing for friction: you still have to physically find a barcode, and even if you scan it, the app still can't reason about whether this meal fits your day, or notice you're low on protein, or tell you what to eat next. Nobody ships both at once — not because nobody's tried, but because "smart *and* fully offline" has, until very recently, meant "the model that fits on a laptop is too small to actually reason step-by-step like an agent, so pick one: dumb-but-private, or smart-but-watched."

## 2. The Solution

NutriVision Edge starts from a different premise: **what if the model doesn't have to be in the cloud to be genuinely smart — it just has to be given the right shape of task?** So instead of building a bigger food database or a better barcode scanner, we built an **autonomous nutrition coaching agent that runs a real reasoning model — Gemma — entirely on the user's own hardware**, and handed it the actual judgment a human dietitian applies, not a lookup.

Here's what that looks like from the user's side, because the whole point is that it should feel almost suspiciously simple: you show it a plate photo, or you just say what you ate out loud. That's it. No search box ever appears. Behind that one interaction, in a single turn, three things happen that used to require either a human or a cloud:

1. **Perceive** — a meal photo (Gemma's own vision, via Ollama) or a spoken voice log (Whisper-tiny, running on CPU by default) gets turned into plain text describing what was actually eaten — "two slices of pizza, a caesar salad."
2. **Reason** — Gemma is handed six tools and a system prompt, and then it does something genuinely different from a chatbot: it *decides for itself*, per meal, which tools to reach for and in what order. Look up the nutrition for each item. Log each one. Check the day's running totals. Check whether today is on track against the user's goal. If there's room left in the budget, suggest what to eat next. Nobody scripts that sequence step-by-step — the model plans it, the same way a dietitian mentally works through "okay, what did they eat, where does that put them, what should they do next" without being handed a checklist each time.
3. **Coach** — the final reply back to the user is short, specific, and grounded entirely in whatever the tools actually returned. Never an invented calorie count, never a guessed macro — if a number appears in the coach's reply, a tool computed it first.

The part that makes this trustworthy rather than just impressive is that **every one of those steps is streamed to the UI live**, as an agent-trace panel — so "autonomous reasoning" isn't a claim you have to take on faith from a README, it's something you watch happen, tool call by tool call, in real time. And because every piece of that pipeline — Gemma via Ollama, Whisper via faster-whisper, the nutrition knowledge base, the daily journal — runs on the same machine the user is standing in front of, the **Network Sentinel** panel can *prove* it: a real, backend-side log of every outbound call the app has made, surfaced live, so "zero bytes left this machine" is a checkable fact, not a marketing line.

## 3. Innovation & Differentiators

It would have been easy to build "a chatbot with a nutrition system prompt" and call it a day — plenty of hackathon entries do exactly that, and it demos fine for about ninety seconds before a judge asks the obvious next question. Here's what actually separates this from that, and from the wave of "yet another calorie-tracking PWA" submissions:

- **It's an agent, not a chat completion, and we have the receipts.** Gemma isn't asked "how many calories in pizza?" once and handed back a number. It's given tools and a goal, and it autonomously chains multiple tool calls per turn, deciding the order itself. A real, verified, unscripted run chained **7 tool calls** for a single meal log — on a stock `gemma3:4b` pull, no fine-tuning, no scripted sequence — and that trace is reproduced live in the demo, not edited in post.
- **Model-agnostic tool-calling — because "just use a specific blessed Ollama build" isn't a real answer for a judge with their own laptop.** Partway through building this, we hit a wall that could have sunk the entire entry: Ollama's native `tools` API flatly rejected the model with `400: does not support tools`. For a project whose entire premise is autonomous function-calling, that's not a minor bug, that's the whole pitch breaking. Rather than tell judges "you must pull *this exact* model tag or it won't work," `ollama_client.supports_tools()` probes the real capability at runtime, and transparently falls back to a **prompt-engineered JSON tool-calling protocol** that produces an *identical* trace shape either way. The agent doesn't care which Gemma build a judge happens to have on their machine — it works the same way regardless. Details in [§14](#14-capability-probing--fallback-escalation).
- **Proof, not assertion, of offline operation — including a real near-miss we're not hiding.** Almost every "privacy-first" app just asserts it in the README. `net_monitor.py` logs every single outbound HTTP call the backend makes, live, and it's not theoretical: an early build accidentally routed the audio path through a GPU-only model and quietly loaded a web font from `fonts.googleapis.com` — a straightforward contradiction of "100% offline." The Network Sentinel panel caught that regression during development, before it ever reached a demo, which is exactly why the panel exists in the first place. The full story is in [§17](#17-real-world-use-cases), told honestly rather than edited out.
- **Grounded arithmetic, not model-generated numbers.** Gemma never computes a calorie count in its head — it calls a tool, and Python does the arithmetic against a local knowledge base every time. The model's job is orchestration and communication, the kind of judgment a language model is actually good at; the arithmetic — the part a model can silently hallucinate — never touches the model at all.
- **A genuinely edge-shaped deployment story, not one demo laptop under a table.** Model size (`1b` through `27b`), audio device (CPU vs. NVIDIA CUDA), and local-vs-cloud backend are each one environment variable away from each other, because "edge" isn't a single hardware target — it's a spectrum from a five-year-old laptop to a GPU workstation, and this app is built to degrade gracefully across all of it instead of assuming the best case.

## 4. Feature Matrix

| Feature | Status | Notes |
| --- | --- | --- |
| Photo → food recognition (Gemma vision) | ✅ | `agent.py::describe_image()` |
| Voice log → transcription (Whisper-tiny) | ✅ | CPU by default, CUDA-accelerated if an NVIDIA GPU is present |
| Free-text meal logging | ✅ | Same tool-calling loop as photo/voice |
| Autonomous multi-step tool calling | ✅ | Native Ollama `tools` API when supported |
| Prompt-based tool-calling fallback | ✅ | Any Gemma build, no native tools API required |
| Nutrition lookup with fuzzy/alias matching | ✅ | `nutrition_db.py` — exact → alias → substring → fuzzy |
| Daily calorie/macro tracking | ✅ | Local JSON journal, per-day |
| Goal setting (calories, protein, diet) | ✅ | `set_user_goal` tool + `/api/goal` |
| Goal-progress assessment | ✅ | `check_goal_progress` — on_track / over_calories / room_to_eat / under_eating |
| Next-meal suggestions within budget | ✅ | `suggest_next_meal`, ranked by protein/fiber vs. fat |
| Live agent reasoning trace (UI) | ✅ | `AgentTrace.tsx` |
| Real on-device performance HUD | ✅ | Real `eval_count`/`eval_duration` from Ollama, not estimated |
| Network Sentinel (offline proof) | ✅ | `net_monitor.py` + `/api/network-log` |
| Data export (full local journal) | ✅ | `/api/export`, one-click JSON download |
| Data deletion (full wipe) | ✅ | `/api/delete-all`, not exposed to the agent |
| Installable PWA (mobile/desktop) | ✅ | manifest + service worker |
| 3D macro visualization | ✅ | `MacroOrb.tsx`, React Three Fiber |
| Model-size tiering (`1b`→`27b`) | ✅ | One env var, footprint surfaced in UI |
| Optional fine-tuned Gemma checkpoint | ✅ | QLoRA/Unsloth pipeline in parent repo, GGUF + `Modelfile` |
| Cloud Gemma fallback (OpenRouter) | ✅ (opt-in) | `model_client.py`, only when Ollama is unreachable or forced |
| NVIDIA CUDA-accelerated transcription | ✅ (auto-detect) | `audio_backend.py` |
| Nebius GPU-cloud fine-tuning + storage | ✅ (opt-in) | `train_nutrivision.py` |
| Cloudflare Pages deployment | ✅ (opt-in) | `frontend/wrangler.toml` |
| SUSE BCI containerized deployment | ✅ (opt-in) | `Dockerfile`s + `docker-compose.yml` |
| Barcode scanning | 🔜 planned | see [§22](#22-why-nutrivision-edge-will-win) |
| On-device continual personalization | 🔜 planned | small LoRA that learns portion habits, still local |

## 5. System Architecture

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

    subgraph Backend["⚙️ FastAPI Backend — Python"]
        Main["main.py — REST endpoints"]
        Agent["agent.py — autonomous tool-calling loop"]
        MC["model_client.py — backend selector"]
        Tools["tools.py — 6 agent tools"]
        DB[("nutrition_db.py<br/>local knowledge base")]
        Journal[("journal_state.json<br/>local file")]
        Monitor["net_monitor.py — network sentinel"]
    end

    subgraph Inference["🧠 Inference — local-first, cloud opt-in"]
        Ollama["Ollama :11434<br/>Gemma GGUF (default)"]
        OR["OpenRouter API<br/>Gemma, cloud (opt-in fallback)"]
        Whisper["faster-whisper<br/>Whisper-tiny, CPU or NVIDIA CUDA"]
    end

    UI -->|"multipart/form-data"| Main
    Main --> Agent
    Agent --> MC
    MC -->|"chat + tools"| Ollama
    MC -.->|"fallback / forced"| OR
    Agent -->|"speech-to-text"| Whisper
    Agent --> Tools
    Tools --> DB
    Tools --> Journal
    Main --> Monitor
    Ollama -.->|"call logged"| Monitor
    OR -.->|"call logged"| Monitor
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
    participant MC as model_client.py
    participant Gemma as Gemma (Ollama / OpenRouter)
    participant Tools as tools.py
    participant W as faster-whisper

    User->>FE: uploads meal photo, taps Analyze
    FE->>API: POST /api/agent (image)
    API->>Agent: run_agent(text, image_bytes)
    Agent->>MC: build_vision_message + chat (Stage 1a)
    MC->>Gemma: vision prompt + image
    Gemma-->>Agent: "pizza — 2 servings\ncaesar salad — 1 serving"
    Note over Agent,W: (if a voice log is sent instead,<br/>Whisper transcribes it here)
    Agent->>MC: tool schemas + perceived content (Stage 2)
    MC->>Gemma: chat with tools
    loop autonomous tool-calling
        Gemma-->>Agent: tool_call — lookup_nutrition("pizza", 2)
        Agent->>Tools: lookup_nutrition(pizza, 2)
        Tools-->>Agent: calories 532, protein_g 22, ...
        Agent->>MC: tool result
        MC->>Gemma: tool result
        Gemma-->>Agent: tool_call — log_meal(...)
        Agent->>Tools: log_meal(...)
        Tools-->>Agent: logged true
        Note over Gemma,Agent: repeats for each food item,<br/>then get_daily_summary,<br/>check_goal_progress, suggest_next_meal
    end
    Gemma-->>Agent: final reply (no tool call)
    Agent-->>API: reply, trace, perf, backend, summary
    API-->>FE: JSON response
    FE-->>User: coach reply + live trace + dashboard update
```

### Data flow — why the Network Sentinel reads zero by default

```mermaid
flowchart LR
    subgraph Device["This machine — nothing crosses the boundary by default"]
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
    X(("Internet")) -.->|"❌ never contacted, unless OpenRouter is explicitly opted into"| Device
```

## 6. Application Layer Architecture

### Backend module dependencies

```mermaid
graph TD
    subgraph backend["backend/"]
        main["main.py"]
        agent["agent.py"]
        model_client["model_client.py"]
        ollama_client["ollama_client.py"]
        openrouter_client["openrouter_client.py"]
        tools["tools.py"]
        nutrition_db["nutrition_db.py"]
        audio_backend["audio_backend.py"]
        net_monitor["net_monitor.py"]
    end
    main --> agent
    main --> model_client
    main --> tools
    main --> net_monitor
    main --> audio_backend
    agent --> model_client
    agent --> tools
    agent --> audio_backend
    model_client --> ollama_client
    model_client --> openrouter_client
    tools --> nutrition_db
    ollama_client --> net_monitor
    openrouter_client --> net_monitor
```

Each module has exactly one responsibility, which is what makes the fallback chains in [§14](#14-capability-probing--fallback-escalation) possible without agent.py knowing or caring which concrete backend is active:

| Module | Responsibility |
| --- | --- |
| `main.py` | REST endpoints only — no business logic, delegates everything |
| `agent.py` | The autonomous reasoning loop (native + prompted), independent of which model backend runs it |
| `model_client.py` | Picks Ollama vs. OpenRouter at runtime; exposes one interface regardless |
| `ollama_client.py` / `openrouter_client.py` | Thin HTTP clients for their respective APIs, same method signatures |
| `tools.py` | The six agent tools + their JSON schemas; all arithmetic happens here, never in the model |
| `nutrition_db.py` | Local food knowledge base + fuzzy lookup + health scoring |
| `audio_backend.py` | Speech-to-text, CPU or NVIDIA CUDA |
| `net_monitor.py` | Cross-cutting: every other module reports outbound calls here |

## 7. Data Model & Local Storage Schema

There is deliberately **no database** — the entire app's state is one local JSON file, because a nutrition journal for a single user doesn't need one, and a file is trivially exportable/deletable in a way a judge (or the user) can verify by opening it in a text editor.

`backend/journal_state.json`:
```json
{
  "goal": {
    "daily_calories": 2000,
    "daily_protein": 100,
    "diet": "balanced"
  },
  "journal": {
    "2026-07-05": [
      {
        "food": "Pizza",
        "servings": 2.0,
        "calories": 532,
        "protein_g": 22.0,
        "carbs_g": 66.0,
        "fat_g": 20.0,
        "fiber_g": 4.0
      }
    ]
  }
}
```

- `goal` — a single active goal (calories, protein, diet preference), mutated by `set_user_goal` / `POST /api/goal`.
- `journal` — a dict keyed by ISO date (`YYYY-MM-DD`), each value a list of logged entries for that day. Only "today" is ever written to by the agent; history accumulates naturally as days pass.
- Every numeric field is the *tool's* computed value (`tools.py::lookup_nutrition`), never a number Gemma generated directly — see [§13](#13-grounded-generation--validation).

`DailySummary` (what `/api/summary` and every agent response return, mirrored in `frontend/src/types.ts`):
```ts
interface DailySummary {
  date: string;
  meals_logged: number;
  totals: { calories: number; protein_g: number; carbs_g: number; fat_g: number; fiber_g: number };
  goal: { daily_calories: number; daily_protein: number; diet: string };
  remaining_calories: number;
  remaining_protein_g: number;
  entries: JournalEntry[];
}
```

## 8. User Journey Flows

**Flow A — logging a meal by photo**
1. User opens the installed PWA, taps the camera icon, snaps their plate.
2. Backend runs `describe_image()` → Gemma vision returns a food list.
3. Agent loop autonomously looks up + logs each item, checks the day's totals and goal progress.
4. UI shows: the coach's reply, what Gemma "saw," the live tool-call trace, and the updated 3D macro orb — all in one round trip.

**Flow B — logging by voice, hands-free**
1. User taps the mic button and says "I had two chapatis and dal for lunch."
2. `audio_backend.transcribe_meal()` runs Whisper-tiny (CPU or CUDA) → plain text.
3. Same agent loop as Flow A takes over from the transcript — Gemma does the food-extraction reasoning itself; Whisper never touches nutrition logic.

**Flow C — checking progress and getting a suggestion**
1. User types "what should I eat next?" with no photo/audio.
2. Agent calls `check_goal_progress`, then `suggest_next_meal`, ranking local-DB foods by protein/fiber-to-fat ratio within the user's remaining calorie budget.

**Flow D — setting a goal**
1. User opens goal settings, sets `daily_calories`/`daily_protein`/`diet`.
2. `POST /api/goal` updates `journal_state.json` directly (not an agent tool — a user-initiated action, not something the model decides on its own).

**Flow E — verifying privacy, then leaving with your data**
1. User (or judge) opens the Network Sentinel panel — `fully_offline: true`, `external_hosts: []`.
2. User taps Export → downloads the full journal as JSON.
3. User taps Delete All → journal is wiped; this is a direct API call, never something the agent itself can trigger.

## 9. Frontend Component Structure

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

| Component | Purpose |
| --- | --- |
| `UploadPanel.tsx` | Text/photo/voice input, submits to `/api/agent` |
| `AgentTrace.tsx` | Renders the live `TraceStep[]` — one row per tool call, in order |
| `DailyDashboard.tsx` | Calorie/macro totals vs. goal, progress bars, hosts `MacroOrb` |
| `MacroOrb.tsx` | 3D orbiting-ring visualization (React Three Fiber) — ring thickness scales with each macro's share of the day |
| `NetworkSentinel.tsx` | Polls `/api/network-log`, renders the offline proof |
| `PrivacyControls.tsx` | Export / delete-all buttons |
| `EdgePerf.tsx` | Real tokens/sec + total inference time + model footprint |

There's no client-side router — this is intentionally a single-screen app (upload → trace → dashboard, all visible at once), because the whole pitch is that logging a meal should not require navigation.

## 10. Tech Stack Deep Dive

| Layer | Choice | Why |
| --- | --- | --- |
| Model inference | Gemma via **Ollama** (`localhost:11434`) | Local HTTP API, native + probeable tool-calling, vision support |
| Speech-to-text | **faster-whisper** (Whisper-tiny) | CTranslate2-backed; int8 on CPU by default, auto-upgrades to CUDA/float16 on NVIDIA hardware |
| Backend framework | **FastAPI** | Async, typed, minimal — the whole API surface is ~10 endpoints |
| State | Flat **JSON file** | No DB needed for single-user local state; trivially exportable/auditable |
| Frontend framework | **React + TypeScript + Vite** | Fast dev loop, typed contracts mirrored from the backend (`types.ts`) |
| Styling | **Tailwind CSS** | Utility-first, keeps the dark/emerald theme consistent across components |
| 3D | **React Three Fiber + drei** | Declarative Three.js for the macro orb — a genuine visual signal, not decoration, since ring thickness is data-driven |
| Motion | **framer-motion** | Coach-reply entrance animation |
| PWA | Web manifest + service worker | Installable, offline-capable app shell — no native mobile codebase |
| Optional cloud backend | **OpenRouter** (OpenAI-compatible API) | Same message/tool schema as Ollama's native API, so `agent.py` doesn't need to know which one is active |
| Optional fine-tuning | **Unsloth + QLoRA + TRL** (parent repo) | Produces a GGUF importable straight into Ollama via `Modelfile` |

## 11. UI/UX Design System

- **Palette:** near-black background (`bg-panel`), emerald (`#34d399`) as the primary accent (health/growth/"go"), amber for warnings/over-budget states, sky-blue as a secondary macro accent. This isn't arbitrary — emerald reads as "healthy" cross-culturally and gives the offline/on-track states a consistent "good" color across every panel.
- **Typography:** bold, tight-tracked headings; small, uppercase, wide-tracked labels for section headers (`Today`, `Coach says`) — a dashboard/HUD register rather than a marketing-site register, matching the "instrument panel for your health" framing.
- **Motion as feedback, not decoration:** the coach's reply animates in (`framer-motion`) only when a new result exists; progress bars animate width over 700ms on data change; the macro orb's core pulses continuously and its ring thickness is literally proportional to that macro's share of the day — every animated element encodes real state.
- **The offline badge is a first-class UI citizen, not a footnote.** It sits in the header, not buried in settings, colored emerald/"on-device" or amber/"Ollama offline" — the privacy claim is visible before the user does anything else.
- **Progressive disclosure:** the agent trace, vision/audio "what I perceived" lines, and performance HUD only render once a result exists — the UI doesn't ask a first-time user to parse an agent's internal reasoning before they've even gotten a coaching reply.

## 12. Nutrition Scoring Engine

`nutrition_db.py::health_score()` computes a 1–10 heuristic score per food, used to rank suggestions and give the coach something more nuanced than raw calories to reason with:

```python
raw = 10 - (fat * 0.2) + (protein * 0.3) - (calories * 0.005) + (fiber * 0.5)
score = max(1, min(10, round(raw)))
```

The weighting is deliberate: protein and fiber are rewarded (satiety, nutrient density), fat and raw calorie density are penalized, and the result is clamped to a stable 1–10 band so it's comparable across wildly different foods (a bowl of dal and a slice of chocolate cake both get a score, on the same scale). `suggest_next_meal` uses a related but distinct ranking — `protein*(2 if prefer_high_protein else 1) + fiber*1.5 - fat*0.5` — filtered to items that fit the user's *remaining* calorie budget, so suggestions are always both healthy-leaning and actually achievable today.

Food resolution (`lookup_food`) is a four-stage cascade — **exact key → alias table → substring match → fuzzy match** (`difflib.get_close_matches`, cutoff 0.6) — so "veg biryani," "roti," and typos still resolve to a canonical DB entry instead of failing outright, which matters a lot when the input is a Gemma-generated food list or a Whisper transcript rather than a curated dropdown.

## 13. Grounded Generation & Validation

The single most important architectural constraint in this app: **Gemma is never allowed to invent a nutrition number.** The system prompt states this explicitly, but it's also enforced structurally, not just requested:

- `lookup_nutrition`, `log_meal`, `get_daily_summary`, and `check_goal_progress` do 100% of the arithmetic in plain Python against `nutrition_db.py` — Gemma's only job is deciding *which* tool to call and *when*, then communicating the result.
- Tool arguments are validated at the boundary: `_execute_tool()` in `agent.py` catches `TypeError` (bad/missing arguments) and any other exception, returning a structured `{"error": ...}` result back to the model instead of crashing the turn — the agent loop is designed to survive a malformed tool call from a small model, not assume perfect compliance.
- In the prompted-fallback protocol (see [§14](#14-capability-probing--fallback-escalation)), `_extract_json()` defensively strips markdown code fences and locates the outermost `{...}` before parsing, because a small model asked to emit "only JSON" will still sometimes wrap it in prose or a code block — the parser accommodates that instead of failing the turn.
- Numeric fields written to the journal are always `round()`-ed server-side (`log_meal`), so display values are consistent regardless of what precision the model happened to pass through.

## 14. Capability Probing & Fallback Escalation

Two independent escalation ladders exist in this codebase, and both follow the same philosophy: **probe reality at runtime, never assume a capability, degrade gracefully.**

**Ladder 1 — tool-calling engine (per Ollama model build):**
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
`ollama_client.supports_tools()` sends one throwaway probe call with a no-op tool schema and caches whether the model accepted it. Not every Gemma build/quantization does — a stock `gemma3:4b` pull returns `400: does not support tools` — so rather than requiring a specific blessed tag, `agent.py` transparently switches to a prompt-engineered protocol (`_prompted_loop`) where Gemma emits one JSON action per turn. Both loops produce an identical trace shape, so neither the UI nor a judge can tell which engine actually ran.

**Ladder 2 — model backend (local vs. cloud):**
`model_client.py` picks Ollama or OpenRouter at startup: `auto` (default) prefers local Ollama and only reaches for the OpenRouter-hosted Gemma model if Ollama is genuinely unreachable; `ollama`/`openrouter` force one explicitly. Because both clients expose the same `chat()`/`build_vision_message()`/`supports_tools()` interface, `agent.py` never branches on which one is active — it just calls `mc.chat(...)` and the escalation is invisible above that line. See [§14 in DEPLOYMENT.md](DEPLOYMENT.md) for how to force each mode.

## 15. Security & Compliance

There's no user auth, no multi-tenant data, and no server the data is sent to by default — which is itself the security model, not an omission. What is enforced:

- **No hidden network calls.** Every `requests.get`/`.post` call site in the codebase — Ollama, OpenRouter, health checks, tool-support probes — routes through `net_monitor.record()`. `/api/network-log`'s `fully_offline` boolean is computed from that real log, not asserted in a README.
- **Data ownership, not data custody.** The full journal is a plaintext local file the user can open, `export`, or `delete-all` at any time — there's no server-side copy to request deletion of, because there's no server-side copy at all in the default deployment.
- **The model cannot delete or export your data.** `export_all_data`/`delete_all_data` are deliberately *not* registered as agent tools (`TOOL_IMPLS`) — they're only reachable via direct, user-initiated `PrivacyControls.tsx` actions, so an agent hallucination can never wipe a user's history.
- **CORS is wide open (`allow_origins=["*"]`) by design for local/offline demo use** — this is a single-user, localhost-first app, not a multi-tenant service; tightening this is the one thing to change before any shared/hosted deployment (see the SUSE/Cloudflare deploy notes in [DEPLOYMENT.md](DEPLOYMENT.md)).
- **Opt-in cloud paths are explicit, not silent.** OpenRouter only activates with `NUTRIVISION_BACKEND=openrouter`/`auto`-fallback + an explicit `OPENROUTER_API_KEY`; `/api/health`'s `backend` field always reports which one is actually active, so it's never ambiguous whether a given session was local or cloud.

## 16. Scalability Strategy

"Scalability" here means the same thing "edge" means: **the same app should degrade gracefully across a real spread of hardware**, not just run once on a demo laptop.

- **Model tiering:** `NUTRIVISION_MODEL` swaps between `gemma3:1b` (~1GB, genuinely constrained/embedded hardware), `gemma3:4b` (default, ~3.3GB balanced), and `12b`/`27b` tags for machines with headroom — one env var, `ollama_client.MODEL_FOOTPRINT_MB` surfaces the approximate footprint in the UI so the trade-off is visible, not hidden.
- **Audio device tiering:** `audio_backend.py` auto-detects an NVIDIA GPU via CTranslate2 and upgrades Whisper from CPU/int8 to CUDA/float16 transparently — same code path, faster transcription where hardware allows it, unchanged behavior where it doesn't.
- **Backend tiering:** `model_client.py`'s `auto` mode means a device with no local Ollama/GPU at all can still run the exact same agent against a cloud-hosted Gemma via OpenRouter — the app scales *down* to zero local compute requirements without becoming a different app.
- **Per-user state, not shared state:** the journal is a single flat file scoped to one local install; horizontal scaling of the *agent logic* itself is a non-problem by construction, since there is no multi-user contention to design around in the first place.
- **Container-based scale-out (opt-in):** `docker-compose.yml` + the SUSE BCI `Dockerfile`s let the FastAPI backend and static frontend be deployed as ordinary containers if a team ever wanted to run this as a shared/hosted service rather than a personal on-device app — Ollama stays outside the container boundary either way, preserving the local-inference story.

## 17. Real-World Use Cases

- **A student in a dorm with patchy Wi-Fi** logs every meal by voice between classes — no connectivity required, no data plan burned on API calls.
- **Someone managing a medical condition** (diabetes, an eating disorder in recovery, a religious fasting practice) gets meal coaching without their diet history ever existing on a company's server to be subpoenaed, breached, or sold to an advertiser.
- **A judge or reviewer with only a laptop and no GPU** can `ollama pull gemma3:1b` and run the entire multimodal pipeline — vision, audio, autonomous tool-calling — on hardware they already have, in minutes.
- **A developer extending this app** for a hackathon partner track can point the exact same agent at a cloud-hosted Gemma via OpenRouter with one env var, without touching `agent.py` at all — the local/cloud split is a deployment decision, not a code fork.
- **A real regression this project caught in itself:** an early build routed the audio path through a GPU-only fine-tuned model and silently loaded a web font from `fonts.googleapis.com` — both flatly contradicted "edge/offline." The Network Sentinel panel exists specifically because this class of bug is easy to introduce by accident and easy to miss in a demo; it was replaced with CPU-only Whisper and the external font call was removed before submission, precisely because the panel made the regression visible immediately instead of theoretical.

## 18. Cost & Resource Footprint

There is no per-request inference cost in the default configuration — that's the point, not a footnote:

| Component | Cost | Footprint |
| --- | --- | --- |
| Gemma inference (Ollama, default) | **$0/request** — local compute only | 1–17GB disk depending on model tag (`1b`→`27b`) |
| Whisper-tiny transcription | **$0/request** — local compute only | ~75MB model, int8 |
| Nutrition lookups | **$0** | In-memory Python dict, no DB round-trip |
| Journal storage | **$0** | A few KB of JSON per user, grows linearly with meals logged |
| OpenRouter (opt-in cloud fallback) | Pay-per-token, only when explicitly enabled | Zero local footprint — inference moves to OpenRouter's infra |
| Cloudflare Pages (opt-in) | Free tier covers a static PWA shell comfortably | CDN-hosted, not a runtime dependency |

The practical implication: this app can be run by anyone, indefinitely, with **zero recurring API spend**, which is a meaningfully different cost model from every mainstream nutrition app that meters usage against a cloud LLM bill. The only "cost" is the one-time model download and local disk space — a trade-off explicitly surfaced in the UI's edge-perf/footprint HUD rather than hidden behind a subscription paywall.

## 19. Track & Rubric Alignment

The primary brief is short, but every clause is a separate requirement this project was built to satisfy explicitly — not incidentally:

| Clause | Requirement | How NutriVision Edge satisfies it |
| --- | --- | --- |
| *"...running **Gemma**..."* | The model must literally be Gemma, doing real work — not a wrapper around another provider. | Every reasoning step — perception, tool selection, coaching — is produced by Gemma, whether served locally (Ollama) or via the opt-in OpenRouter fallback (also Gemma). |
| *"...**locally**..."* | Inference must execute on the user's own hardware by default. | Gemma is served by **Ollama** on `localhost:11434`; audio runs via **faster-whisper** on CPU/CUDA. Neither has a cloud counterpart unless explicitly opted into. |
| *"...for **offline**..."* | The app must function with no network connectivity at all. | Verified: disconnect networking after startup and the default configuration is unaffected. The **Network Sentinel** proves this live. |
| *"...**privacy-first** inference."* | User data must not need to leave the device to be useful, and the user must control it. | The journal is a local file; **Export** and **Delete all data** are one-click, local-only actions; the model never gets more context than the current session. |
| *"Best **mobile, web, or edge** application..."* | Must run in one of these three deployment forms. | A React web app shipped as an **installable PWA** — satisfying "mobile" and "web" simultaneously with no app-store dependency. |

### Partner bonus tracks

The primary entry's default behavior is unchanged by any of these — they're additive, opt-in integrations layered on top:

| Partner | What was added | Where |
| --- | --- | --- |
| **OpenRouter** | `model_client.py` picks a backend at runtime: local Ollama by default, or — if configured/forced — a **Gemma** model hosted on OpenRouter, so the agent loop and the "runs Gemma" claim both hold in cloud mode. | `backend/model_client.py`, `backend/openrouter_client.py` |
| **NVIDIA** | `audio_backend.py` auto-detects an NVIDIA GPU via CTranslate2 and runs faster-whisper on CUDA (float16) instead of CPU (int8) when present. | `backend/audio_backend.py` |
| **Nebius** | The QLoRA fine-tuning pipeline can push the trained adapter + GGUF to Nebius Object Storage (S3-compatible) after training. | `train_nutrivision.py` |
| **Cloudflare** | The frontend PWA can be deployed to Cloudflare Pages — CDN/hosting layer only, not a runtime dependency. | `frontend/wrangler.toml`, `frontend/src/api.ts` |
| **SUSE** | Backend and frontend each have a `Dockerfile` built on SUSE Linux Enterprise Base Container Images, wired together with `docker-compose.yml`. | `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml` |

See [DEPLOYMENT.md](DEPLOYMENT.md) for exact run instructions for every track.

## 20. Installation & Setup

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

### Configuration

| Var | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama is served |
| `NUTRIVISION_MODEL` | `gemma3:4b` | The Ollama model tag to use |
| `NUTRIVISION_WHISPER_MODEL` | `tiny` | faster-whisper model size |
| `NUTRIVISION_WHISPER_DEVICE` | `auto` | `auto` \| `cpu` \| `cuda` — NVIDIA bonus track |
| `NUTRIVISION_BACKEND` | `auto` | `auto` \| `ollama` \| `openrouter` — OpenRouter bonus track |
| `OPENROUTER_API_KEY` | — | required only for the OpenRouter cloud backend |
| `OPENROUTER_MODEL` | `google/gemma-3-27b-it` | Gemma model tag served via OpenRouter |

### Optional: use your own fine-tuned Gemma GGUF
```bash
cd backend
ollama create nutrivision -f Modelfile
export NUTRIVISION_MODEL=nutrivision   # Windows: $env:NUTRIVISION_MODEL="nutrivision"
```
This is polish, not a prerequisite — the app is a complete Edge/On-Device entry on a stock `gemma3:4b` pull with zero training. See [DEPLOYMENT.md](DEPLOYMENT.md) for the full run guide, including every partner bonus track.

## 21. Project Structure

```
nutrivision-raisehack/
├── backend/
│   ├── main.py                 # FastAPI app — REST endpoints
│   ├── agent.py                 # the autonomous tool-calling loop (native + prompted)
│   ├── model_client.py           # backend selector — Ollama (default) vs. OpenRouter
│   ├── ollama_client.py          # Ollama HTTP client, perf tracking, capability probe
│   ├── openrouter_client.py      # OpenRouter HTTP client (OpenRouter bonus track)
│   ├── audio_backend.py          # Whisper-tiny speech-to-text (CPU or NVIDIA CUDA)
│   ├── tools.py                  # 6 agent tools + data export/delete
│   ├── nutrition_db.py           # local nutrition knowledge base + scoring
│   ├── net_monitor.py            # network sentinel (offline proof)
│   ├── Modelfile                 # optional: register a fine-tuned Gemma GGUF with Ollama
│   ├── Dockerfile                # SUSE BCI-based backend container (SUSE bonus track)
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
│   ├── public/
│   │   ├── manifest.webmanifest
│   │   ├── sw.js
│   │   └── icon.svg
│   ├── Dockerfile               # SUSE BCI-based frontend container (SUSE bonus track)
│   └── wrangler.toml            # Cloudflare Pages config (Cloudflare bonus track)
├── docker-compose.yml           # ties backend + frontend containers together (SUSE bonus track)
├── demo/                        # video script for a recorded walkthrough
├── BLOG.md                      # long-form technical deep dive
├── RAISE_PITCH.md               # submission-form-ready pitch
└── DEPLOYMENT.md                # run & deployment guide, incl. every bonus track
```

### Relationship to the parent repo
This app is a from-scratch Edge/On-Device build derived from an earlier Kaggle-hackathon project in the parent repo. It reuses the offline agent architecture but replaces the GPU-only audio path with a genuinely CPU-capable one, and adds the network-proof, privacy, performance, and PWA features documented above.
- `train_nutrivision.py` / `dataset_builder.py` (parent repo) → optional QLoRA fine-tune + GGUF export (feeds `backend/Modelfile`), with an optional Nebius Object Storage upload step (Nebius bonus track).
- **`nutrivision-raisehack/`** (this folder) → the edge-first agentic web app.

## 22. Why NutriVision Edge Will Win

- **It does the hard thing the brief actually asks for, not the easy adjacent thing.** Many entrants will run Gemma locally for a single-turn chat. Fewer will build a genuinely *autonomous, multi-step tool-calling agent* on Gemma — and this one has a verified, unscripted 7-tool-call trace to prove it, not a mocked demo.
- **It solves for judges with average hardware, not just the author's machine.** The native-vs-prompted tool-calling fallback exists specifically because stock Gemma builds reject Ollama's native tools API — without it, this entire category of entry would silently fail for a large fraction of judges. Model tiering (`1b`→`27b`) and CPU/CUDA audio tiering extend that same principle to compute, not just capability.
- **Every claim on this page is independently checkable, not just written down.** "Offline" → the Network Sentinel's live log. "Privacy-first" → the export/delete buttons that actually work. "Real performance" → real `eval_count`/`eval_duration` from Ollama's own response, not a marketing number. A judge doesn't have to trust the README; they can watch the panels update in real time.
- **It's honest about its own near-misses.** The audio-path/font-loading regression in [§17](#17-real-world-use-cases) is disclosed, not hidden — because a project whose entire pitch is "trustworthy, privacy-first" should be able to show it catches its own mistakes.
- **It's genuinely extensible across five additional partner tracks without touching the core pitch.** OpenRouter, NVIDIA, Nebius, Cloudflare, and SUSE integrations are all real, working, additive code — not README claims — and none of them compromise the primary track's "100% offline by default" story, because every one of them is opt-in.

## Notes

- Nutrition values are estimates from a local knowledge base — informational, not medical advice.
- The daily journal is a local JSON file (`backend/journal_state.json`); "Reset today" clears it for clean demos, "Delete all data" wipes it permanently.
