import type { AgentResponse, DailySummary, HealthStatus, NetworkSummary } from "./types";

// Dev: Vite proxies /api -> http://localhost:8000 (see vite.config.ts).
// Cloudflare Pages deploy: the static shell is served from Cloudflare's edge,
// but the FastAPI backend + Ollama still run on-device, so VITE_API_BASE must
// point at wherever that device exposes the backend (e.g. a local network
// address or tunnel URL). Falls back to the relative "/api" dev proxy path
// when unset, so local development is unaffected.
const BASE = import.meta.env.VITE_API_BASE || "/api";

export async function getHealth(): Promise<HealthStatus> {
  const r = await fetch(`${BASE}/health`);
  return r.json();
}

export async function getSummary(): Promise<DailySummary> {
  const r = await fetch(`${BASE}/summary`);
  return r.json();
}

export async function getNetworkLog(): Promise<NetworkSummary> {
  const r = await fetch(`${BASE}/network-log`);
  return r.json();
}

export async function runAgent(
  text: string,
  image: File | null,
  audio: Blob | null
): Promise<AgentResponse> {
  const form = new FormData();
  form.append("text", text);
  if (image) form.append("image", image);
  if (audio) form.append("audio", audio, "voicelog.webm");
  const r = await fetch(`${BASE}/agent`, { method: "POST", body: form });
  return r.json();
}

export async function resetDay(): Promise<{ summary: DailySummary }> {
  const r = await fetch(`${BASE}/reset`, { method: "POST" });
  return r.json();
}

/** Triggers a browser download of the full local journal — nothing leaves the device to fetch it. */
export async function exportData(): Promise<void> {
  const r = await fetch(`${BASE}/export`);
  const blob = await r.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "nutrivision_data_export.json";
  a.click();
  URL.revokeObjectURL(url);
}

export async function deleteAllData(): Promise<{ deleted: boolean; summary: DailySummary }> {
  const r = await fetch(`${BASE}/delete-all`, { method: "POST" });
  return r.json();
}
