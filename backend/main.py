# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — FastAPI Backend
#  Bridges the React frontend to Gemma, running entirely on-device
#  via Ollama (vision + tool-calling) and Whisper-tiny (audio, CPU).
#
#  Run:
#    pip install -r requirements.txt
#    uvicorn main:app --reload --port 8000
# ─────────────────────────────────────────────────────────────

from __future__ import annotations

from fastapi import FastAPI, UploadFile, File, Form, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

import model_client as mc
import net_monitor
import audio_backend
from agent import run_agent
from tools import (
    get_daily_summary, set_user_goal, reset_today,
    export_all_data, delete_all_data,
)

app = FastAPI(title="NutriVision Edge", version="1.0.0")

# Vite dev server + any local origin (offline demo).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    ok, detail = mc.is_available()
    audio_ok, audio_detail = audio_backend.is_available()
    return {
        "ollama_ok": ok, "model": mc.model_name(), "detail": detail,
        "backend": mc.active_backend_name(),
        "audio_ok": audio_ok, "audio_detail": audio_detail,
        "footprint_mb": mc.footprint_mb(),
    }


@app.get("/api/network-log")
def network_log():
    """Live proof of offline operation: every outbound host contacted this session."""
    return net_monitor.summary()


@app.post("/api/agent")
async def agent_endpoint(
    text: str = Form(default=""),
    image: UploadFile | None = File(default=None),
    audio: UploadFile | None = File(default=None),
):
    """
    Main entry point. Accepts a text message and/or a meal photo and/or a voice log.
    Returns the agent's coaching reply plus the full tool-call trace and on-device perf.
    """
    image_bytes = await image.read() if image is not None else None
    audio_bytes = await audio.read() if audio is not None else None
    audio_suffix = ("." + audio.filename.rsplit(".", 1)[-1]) if (audio and "." in audio.filename) else ".wav"
    try:
        result = run_agent(text, image_bytes, audio_bytes, audio_suffix)
    except mc.ModelError as e:
        return {"error": str(e), "reply": "", "trace": [], "vision": None, "audio": None, "rounds": 0}
    # Attach the fresh daily summary so the dashboard updates in one round-trip.
    result["summary"] = get_daily_summary()
    return result


@app.get("/api/summary")
def summary():
    return get_daily_summary()


class GoalUpdate(BaseModel):
    daily_calories: int | None = None
    daily_protein: int | None = None
    diet: str | None = None


@app.post("/api/goal")
def update_goal(goal: GoalUpdate):
    return set_user_goal(goal.daily_calories, goal.daily_protein, goal.diet)


@app.post("/api/reset")
def reset():
    reset_today()
    return {"reset": True, "summary": get_daily_summary()}


# ── Data ownership — privacy-first controls ───
# Nothing here ever leaves the machine; these just move data between
# the local journal file and a file the user explicitly downloads.

@app.get("/api/export")
def export_data():
    data = export_all_data()
    body = json.dumps(data, indent=2)
    return Response(
        content=body,
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=nutrivision_data_export.json"},
    )


@app.post("/api/delete-all")
def delete_all():
    result = delete_all_data()
    result["summary"] = get_daily_summary()
    return result
