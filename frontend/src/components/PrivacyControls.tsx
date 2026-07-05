import { useState } from "react";
import { exportData, deleteAllData } from "../api";
import type { DailySummary } from "../types";

// Privacy-first isn't just an architecture claim — it means the user owns
// their data outright. These two actions are the concrete proof: export
// everything, or permanently erase everything, both fully local.

export default function PrivacyControls({ onDeleted }: { onDeleted: (s: DailySummary) => void }) {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);

  async function handleDelete() {
    if (!confirming) {
      setConfirming(true);
      return;
    }
    setBusy(true);
    try {
      const res = await deleteAllData();
      onDeleted(res.summary);
    } finally {
      setBusy(false);
      setConfirming(false);
    }
  }

  return (
    <div className="rounded-2xl border border-emerald-500/20 bg-panel/60 p-4">
      <h3 className="mb-3 text-xs font-semibold uppercase tracking-widest text-emerald-300/80">
        Your data, your device
      </h3>
      <div className="flex gap-2">
        <button
          onClick={() => exportData()}
          className="flex-1 rounded-xl border border-emerald-500/20 py-2 text-xs font-medium text-emerald-100/80 transition hover:border-emerald-glow hover:text-emerald-100"
        >
          ⬇️ Export my data
        </button>
        <button
          onClick={handleDelete}
          disabled={busy}
          className={`flex-1 rounded-xl border py-2 text-xs font-medium transition disabled:opacity-40 ${
            confirming
              ? "border-red-500/50 bg-red-500/10 text-red-200"
              : "border-white/10 text-emerald-100/50 hover:border-red-400/40 hover:text-red-300"
          }`}
        >
          {busy ? "Deleting…" : confirming ? "Tap again to confirm" : "🗑️ Delete all data"}
        </button>
      </div>
      <p className="mt-2 text-xs text-emerald-100/40">
        Both actions happen entirely on this device — nothing is uploaded first.
      </p>
    </div>
  );
}
