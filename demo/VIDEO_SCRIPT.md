# 🎬 NutriVision Edge — 90-Second Demo Video Script

**Goal:** prove it works, show Gemma reasoning live, land the "100% offline, CPU-only" wow. Judges skim — front-load the payoff.

**Format:** 1080p screen recording (OBS / Loom / Windows Game Bar `Win+G`). Optional voiceover; on-screen captions if silent. Keep it **under 90s**.

**Setup before recording**
```bash
# Terminal 1
cd nutrivision-raisehack/backend && uvicorn main:app --port 8000
# Terminal 2
cd nutrivision-raisehack/frontend && npm run dev      # open http://localhost:5173
```
Have one food photo ready on the desktop. Do a practice run so the agent response is warm (faster).

---

## Shot list

| # | Time | On screen | Voiceover / caption |
|---|------|-----------|---------------------|
| 1 | 0:00–0:08 | App home: 3D macro orb spinning, **"On-device · gemma3:4b"** badge + **Network Sentinel** panel showing "0 external hosts." | "This is NutriVision Edge — Gemma running **entirely on my laptop's CPU**. No GPU, no cloud." |
| 2 | 0:08–0:14 | **Turn off Wi-Fi** (toggle in the OS tray, on camera). App still fully responsive. | "Watch — I'll turn off Wi-Fi. It doesn't care. Everything is on-device." |
| 3 | 0:14–0:24 | Drag a food photo into the upload panel; type nothing; click **Analyze**. | "I just show it my plate — a photo, or one sentence, or my voice." |
| 4 | 0:24–0:45 | **The agent-trace panel fills in live**, step by step: 👁️ vision → 🔎 lookup → 📓 log → 📊 summary → 🎯 goal → 🍽️ suggest. Slow-zoom on the panel. | "Nobody scripted this. **Gemma decides each step** — identify the food, look it up, log it, check my goal, suggest what's next." |
| 5 | 0:45–0:55 | The **Coach reply** card animates in; highlight the **Edge Performance** strip (tok/s, ms, model size). | "And it coaches me with real numbers — grounded in tools, not hallucinated. Here's the actual on-device inference speed." |
| 6 | 0:55–1:05 | Quick cut: tap the **🎤 Voice log** button, say *"I had two chapatis and dal for lunch,"* watch Whisper transcribe it on-screen. | "Voice works too — transcribed entirely on CPU with Whisper, no GPU anywhere in this stack." |
| 7 | 1:05–1:20 | The **daily dashboard** updates; briefly show **Privacy Controls** — click Export, show the downloaded JSON. | "It's privacy-first by construction — export or delete your data any time, all local." |
| 8 | 1:20–1:30 | End card: text **"Gemma · 100% Offline · CPU-only · No GPU"** + repo URL. | "NutriVision Edge. The intelligence is on your device. The data never leaves it." |

---

## Capture tips
- **Record the Wi-Fi toggle on-screen** (shot 2) — the single most convincing moment; don't cut away from it.
- **Show the Network Sentinel reading 0** at least twice (start and after an agent call) — it's your strongest, most concrete "prove it" beat for the Edge/On-Device rubric.
- If a live model call feels slow, it's fine to trim dead air in edit — but keep the trace panel filling in *visible*, that's the star.
- Grab the same moments as **stills** for the screenshot placeholders in `BLOG.md`.

## Fallback (short on time / no camera setup)
A terminal recording works too: run the backend, `curl` a couple of `/api/agent` calls, and show the JSON trace plus `/api/network-log` returning `fully_offline: true`. Less visual, but still a legitimate, honest demo of the same claims.
