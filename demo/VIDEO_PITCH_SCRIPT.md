# 🎬 NutriVision Edge — 5–7 Minute Demo Pitch Script

**Purpose:** the full narrated walkthrough — for a live pitch, a submitted video, or a judge Q&A session. (For a short teaser cut, use `VIDEO_SCRIPT.md` — 90 seconds, same repo, tighter edit.)

**Target runtime:** 6:00–6:30. Every section has a hard time budget — if you're running long in rehearsal, cut from the "extra color" lines marked *(trim if short on time)*, never from the live-proof beats.

---

## Before you record

### Setup checklist
- [ ] `ollama serve` running, `gemma3:4b` pulled (`ollama list` to confirm)
- [ ] Backend: `cd nutrivision-raisehack/backend && uvicorn main:app --port 8000`
- [ ] Frontend: `cd nutrivision-raisehack/frontend && npm run dev` → `http://localhost:5173`
- [ ] Backend `/api/reset` called once so the daily journal starts empty on camera
- [ ] One food photo on the desktop, ready to drag in (pizza + salad works well — matches the verified trace in the docs)
- [ ] Quiet room, phone on airplane mode as backup mic-noise control
- [ ] A visible Wi-Fi toggle (OS tray) within camera reach for the offline beat
- [ ] Do **one full silent dry run** first — this warms Ollama's model into memory so the on-camera response is fast, not a 20-second cold-start stall

### Recording specs
- 1080p or higher, screen recording (OBS/Loom/native OS tool) + your face in a small corner webcam bubble if doing a live pitch — judges weight founder conviction, not just the product
- Capture system audio *and* mic separately if your tool allows, so voiceover can be re-leveled in edit
- Export as MP4; if submitting as a file attachment, keep it under whatever size limit the submission form specifies (compress with Handbrake if needed, don't drop below 1080p)

### Delivery tone
Confident and unhurried. This is an engineering story, not an ad — let the trace panel actually fill in on screen rather than narrating over a cut-away. The silence while Gemma "thinks" is doing work for you; don't fill it with filler words.

---

## The script

### 0:00–0:25 — Cold open: the claim, stated plainly
**Screen:** App home screen. 3D macro orb spinning gently. "On-device · gemma3:4b" badge and Network Sentinel panel both visible, reading "0 external hosts."

**Say:**
> "This is NutriVision Edge. It's a nutrition coach — and every single thing you're about to see, the vision, the reasoning, the voice transcription, all of it, is running on the CPU of the laptop in front of me. No GPU. No cloud. No API key. I'm going to prove that, not just say it."

*(Direction: don't smile through this — say it flat and factual. The proof is coming; don't oversell yet.)*

---

### 0:25–0:55 — The problem, in one breath
**Screen:** Cut to a generic nutrition-app screenshot or just stay on your own app, cursor idle.

**Say:**
> "Nutrition tracking fails for a boring reason: logging a meal takes ninety seconds of searching a database and guessing serving sizes, and that friction is why people quit. And the data you'd be logging — what you eat, how you eat — is some of the most sensitive personal data there is. So the interesting problem isn't 'can an AI recognize a pizza.' It's: can it do all of that reasoning *without the data ever leaving your device*?"

*(trim if short on time — this can compress to two sentences)*

---

### 0:55–1:30 — The offline proof, live
**Screen:** Point the camera or cursor at the OS Wi-Fi toggle. **Turn it off, on camera.** Return to the app; it's unaffected.

**Say:**
> "Watch. I'm turning off my Wi-Fi. [toggle it] Right now, this laptop has no internet connection at all. And the app doesn't care — because it was never talking to the internet in the first place. Everything downstream of this point — the model, the speech-to-text, the whole reasoning loop — is local."

**Screen:** Zoom on the Network Sentinel panel: "🔒 100% on-device — zero external hosts contacted."

> "This isn't an architecture diagram claiming to be offline. This is the backend's real outbound-call log, live, on screen. If this number were ever anything other than zero, you'd see it right here."

---

### 1:30–3:00 — Live demo #1: photo → autonomous agent loop
**Screen:** Drag the pizza+salad photo into the upload panel. Leave the text box empty. Click **Analyze**.

**Say:**
> "I'm not typing anything — just showing it a photo of my plate."

**Screen:** The **agent-trace panel fills in live**, one step at a time. Let it actually play out on screen — don't cut away.

**Say (as steps appear, pacing your words to the trace):**
> "First: vision. Gemma looks at the photo and describes what's on the plate — that's step one. Now watch what happens next — nobody scripted this sequence. Gemma decides, on its own, to look up the pizza's nutrition... then the salad's... then it logs both to today's journal... checks my running total... checks whether I'm on track for my goal... and since I've still got calories left, it suggests what to eat next. That's six autonomous tool calls, chosen by the model, not by a script I wrote."

**Screen:** The **Coach reply** card animates in.

> "And here's the answer — grounded entirely in those tool results. Seven-hundred-twenty-two calories, twenty-nine grams of protein, twelve-seventy-eight remaining. Every one of those numbers came from a real calculation, not from the model guessing."

**Screen:** Show the **Edge Performance** strip under the reply (tok/s, ms, model size).

> "And this bar right here is the receipt: real tokens-per-second and total inference time, straight from the model's own response — not a marketing number."

---

### 3:00–3:50 — Live demo #2: voice, on CPU
**Screen:** Tap **🎤 Voice log**. Speak clearly: *"I had two chapatis and dal for lunch."* Tap stop.

**Say:**
> "Now the same thing, but by voice."

**Screen:** Let the transcript line appear ("🎤 Heard in your voice log: ...").

> "That's Whisper-tiny doing speech-to-text — seventy-five megabytes, running on CPU, no GPU anywhere in this stack. It hands the transcript to Gemma exactly like typed text, and the same autonomous loop runs again."

**Screen:** Let the trace + reply populate again (can speed this part up in edit if the second run is visually repetitive — cut to the finished reply).

---

### 3:50–4:40 — The engineering story: when Gemma said no
**Screen:** (Optional but strong) cut to a terminal/browser dev-tools view showing the raw error, or just narrate over the architecture diagram from the README.

**Say:**
> "Here's something that actually broke during development, because I think it's more convincing than anything that went smoothly. Ollama's native function-calling API — the clean, structured way to give a model tools — rejected the stock Gemma build outright. The literal error was: 'does not support tools.' For a project about autonomous function calling, that's a five-alarm problem.
>
> So instead of switching models, I built a fallback: the app probes for native tool support at startup, and if it's missing, Gemma is instructed to emit one JSON action per turn instead — a tool call or a final answer — which gets parsed and executed exactly like the native path. Same trace, same behavior, and it now works on *any* Gemma build, not just one specific blessed version. Everything you just watched — that entire seven-step trace — ran on that fallback engine."

*(trim if short on time — compress to the last two sentences if you need to save 20 seconds)*

---

### 4:40–5:30 — Privacy is a feature, not a slogan
**Screen:** Scroll to **Privacy Controls**. Click **Export my data** — show the JSON file land in Downloads. Then hover **Delete all data** (don't have to actually confirm-delete unless you want to reset for a re-take).

**Say:**
> "Because this is privacy-first, the user has to actually own the data, not just be told it's private. Export gives you everything as a file, right now, nothing uploaded first to generate it. Delete wipes it permanently, locally. And notice — this isn't something the AI agent can decide to do on its own. It's deliberately not one of Gemma's tools. A human has to tap this button."

---

### 5:30–6:00 — The install, and the close
**Screen:** If you have it set up, show installing the PWA to a phone home screen (or just show the manifest/install prompt in the browser). Otherwise, cut to the architecture diagram from the README for a beat.

**Say:**
> "It's also a real installable app — this is a progressive web app, so it goes on a phone's home screen with no app store, satisfying 'mobile' and 'web' in the same codebase.
>
> This is NutriVision Edge. Gemma is doing every ounce of the thinking. It's running on a CPU, with no GPU and no cloud, and it proved that to you live, on camera, with the Wi-Fi off. That's the Edge and On-Device track, not as an architecture slide — as something you just watched happen."

**Screen:** End card — text overlay: **"Gemma · 100% Offline · CPU-only · No GPU"** + repo URL.

---

## Timing summary
| Segment | Duration | Cumulative |
|---|---|---|
| Cold open | 0:25 | 0:25 |
| Problem statement | 0:30 | 0:55 |
| Offline proof (Wi-Fi off) | 0:35 | 1:30 |
| Live demo — photo + agent loop | 1:30 | 3:00 |
| Live demo — voice | 0:50 | 3:50 |
| Engineering war story | 0:50 | 4:40 |
| Privacy controls | 0:50 | 5:30 |
| PWA + close | 0:30 | 6:00 |

Add ~30–60s of buffer for natural pacing → lands comfortably in the 5–7 minute window.

---

## If something goes wrong on camera
- **Model responds slowly / times out:** you did the silent dry run, right? If it still stalls, cut to a pre-recorded B-roll of the same flow and voice over it live — judges care that it's real, a rehearsed-but-real take is fine.
- **Whisper mis-transcribes:** keep it — a small transcription error is *more* credible than a suspiciously perfect one, and Gemma's reasoning still recovers gracefully. Don't re-record for this alone.
- **Wi-Fi toggle doesn't visibly change anything dramatic:** narrate over it anyway; the Network Sentinel staying at "0" *is* the payoff, the Wi-Fi icon changing is just the trigger.

## Judge Q&A — likely questions, one-line answers
- **"Is this really Gemma, or a wrapper around something else?"** → "Ollama serves the actual Gemma GGUF locally on port 11434 — here's `/api/health` and `/api/network-log` proving no other endpoint is ever called."
- **"What happens on a phone with no Ollama installed?"** → "Today it needs a local Ollama instance on the same network/device; the PWA install solves the UI-distribution half of 'mobile,' and porting the inference to on-device runtimes like MediaPipe/LiteRT is the natural next step."
- **"Why Whisper instead of Gemma's own audio path?"** → "Gemma's audio encoder isn't exposed through Ollama's GGUF serving path yet; Whisper-tiny keeps the whole pipeline genuinely CPU-only today rather than reintroducing a GPU dependency for one modality."
- **"Doesn't the prompt-based fallback risk the model 'talking around' the JSON format?"** → "Yes, occasionally — the parser treats anything non-JSON as a final prose answer, so it degrades to a normal chat reply rather than crashing. It's a deliberate reliability trade-off, not hidden."
- **"What's actually novel here vs. a chatbot with a system prompt?"** → "The multi-round autonomous tool chaining — the model deciding to call six different functions in sequence based on intermediate results, not a single request/response — and the runtime capability-detection that makes it model-agnostic."
