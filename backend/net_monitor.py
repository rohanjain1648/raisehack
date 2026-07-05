# ─────────────────────────────────────────────────────────────
#  NutriVision Edge — Network Sentinel
#
#  This is the "prove it, don't just claim it" module for the
#  Edge / On-Device track. Every outbound HTTP call the backend
#  makes is recorded here (host + whether it was local). The
#  frontend polls /api/network-log to show a live, honest count
#  of external network activity — which should always read 0.
#
#  If this ever shows a non-localhost host, that's a real signal
#  something in the app stopped being offline — not just a demo
#  prop, an actual telemetry surface.
# ─────────────────────────────────────────────────────────────

from __future__ import annotations
from urllib.parse import urlparse

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}

_log: list[dict] = []


def _is_local(host: str) -> bool:
    hostname = host.split(":")[0]
    return hostname in _LOCAL_HOSTS


def record(url: str, ok: bool, purpose: str = "") -> None:
    """Call this at every outbound requests.get/post site in the codebase."""
    host = urlparse(url).netloc or url
    _log.append({"host": host, "ok": ok, "local": _is_local(host), "purpose": purpose})
    # Keep the log bounded for a long-running dev session.
    if len(_log) > 500:
        del _log[:250]


def summary() -> dict:
    hosts = sorted({e["host"] for e in _log})
    external = sorted({e["host"] for e in _log if not e["local"]})
    return {
        "total_calls": len(_log),
        "unique_hosts": hosts,
        "external_hosts": external,
        "fully_offline": len(external) == 0,
        "recent": _log[-10:],
    }
