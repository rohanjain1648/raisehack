# NutriVision Edge — RAISE Summit Submission

**Track:** Google DeepMind Remote — *Edge / On-Device Track*
**Brief:** "Best mobile, web, or edge application running Gemma locally for offline, privacy-first inference."

---

## Inspiration

Nutrition tracking fails for a boring reason: logging a meal takes 90 seconds of database-searching and guesswork, and that friction is why people quit. The fix isn't a better food database — it's removing the friction entirely: show your plate, or say what you ate, and let something intelligent do the rest. But diet data is deeply personal (it can reveal medical conditions, religion, pregnancy, disordered eating), so it should never have to touch a server to be useful. That's the brief in one sentence: **Gemma, doing real reasoning, without ever leaving your device.**

## What it does

NutriVision Edge is an autonomous nutrition coach. Show it a meal photo or a voice log and it:
1. **Perceives** — Gemma (vision, via Ollama) or Whisper-tiny (audio, CPU) turns the input into plain text.
2. **Reasons autonomously** — Gemma is handed 6 tools (`lookup_nutrition`, `log_meal`, `get_daily_summary`, `check_goal_progress`, `suggest_next_meal`, `set_user_goal`) and *decides itself* which to call and in what order — typically look up → log → check the day's totals → check goal → suggest what's next.
3. **Coaches** — a final natural-language reply, grounded entirely in tool results (never invented numbers).

Every step of that reasoning is rendered live in the UI as an agent-trace panel, and a **Network Sentinel** panel shows a real, backend-verified count of external hosts contacted this session — it reads zero, because there's nothing to hide.

## How we built it

- **Gemma, served locally** via Ollama (`localhost:11434`) — handles vision-to-text and the agent's native/prompt-based tool-calling loop.
- **Audio, served locally** via faster-whisper (Whisper-tiny, int8, CPU) — transcribes voice logs, then hands the plain-text transcript to the same Gemma tool loop used for typed text.
- **Backend:** FastAPI, Python — the tool layer, a local JSON nutrition DB, and a local per-session journal file.
- **Frontend:** React + TypeScript + Vite + React Three Fiber — a 3D macro-nutrient visualization, live agent trace, daily dashboard, network sentinel, and privacy controls. Shipped as an installable PWA (manifest + service worker) for the "mobile" half of the brief.
- **No GPU, anywhere in the stack.** Every component — Gemma inference, speech-to-text, the web UI — runs on CPU.

## Challenges we ran into

Ollama's stock Gemma builds reject the native function-calling API outright (`400: does not support tools`) — a real problem for an entry about function calling. Rather than abandon Gemma, we added runtime capability detection and a **prompt-based JSON tool-calling protocol** that works on any Gemma build, producing an identical trace to the native path. Verified live: a stock `gemma3:4b`, offline, autonomously chained 7 tool calls for a single meal, with every number in its final reply (calories, protein, remaining budget) exactly correct.

We also caught our own hypocrisy before a judge could: an early version routed the audio path through a GPU-only fine-tuned model, and the UI silently loaded fonts from `fonts.googleapis.com`. Both directly contradicted "edge/offline." We replaced the audio path with CPU-only Whisper and removed every external asset — the Network Sentinel panel exists specifically so this class of regression is visible immediately, not just asserted away in a README.

## Accomplishments we're proud of

- A genuinely CPU-only, GPU-free multimodal pipeline — vision, audio, and reasoning, offline, on hardware anyone judging this has.
- A verified, unscripted autonomous tool-calling trace on stock Gemma — not a mocked demo.
- Concrete, user-facing proof of the "privacy-first" claim (network sentinel, export, delete) instead of an architecture diagram promising it.

## What's next

- `gemma3:1b` support for genuinely constrained/embedded hardware.
- Barcode + portion estimation to shrink the last mile of accuracy.
- On-device continual personalization (a small LoRA that learns your portions over time, still never leaving the device).

## Built with
Gemma · Ollama · faster-whisper (Whisper-tiny) · FastAPI · React · TypeScript · React Three Fiber · Tailwind CSS
