# mcp_server/server.py
from __future__ import annotations

import pathlib
import platform
import sys
import time
from typing import Any

# Allow running from repo root (src on sys.path)
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from mcp.server.fastmcp import FastMCP


# Prefer WSL-aware session if in WSL; else default session
def _is_wsl() -> bool:
    try:
        return "microsoft" in platform.uname().release.lower()
    except Exception:
        return False


if _is_wsl():
    # WSL-optimized session (uses Windows Edge if available)
    from operator_ops.browser.session_wsl import BrowserConfig, BrowserSession
else:
    from operator_ops.browser.session import BrowserConfig, BrowserSession

from operator_ops.approvals import store as approvals_store
from operator_ops.browser.actions import BrowserOperator
from operator_ops.instrumentation.tracing import trace_event
from operator_ops.policy import policy as policy_mod

# Try to use repo helper for run dirs; fallback if missing
try:
    from operator_ops.config import new_run_dir
except Exception:
    from pathlib import Path

    def new_run_dir(prefix: str) -> Path:
        root = Path(".artifacts")
        root.mkdir(parents=True, exist_ok=True)
        # millisecond-based unique path
        d = root / f"run-{prefix}-{int(time.time()*1000)}"
        (d / "screens").mkdir(parents=True, exist_ok=True)
        (d / "videos").mkdir(parents=True, exist_ok=True)
        return d


mcp = FastMCP("browser-ops")

# Lazy singletons for one stdio session
_session: BrowserSession | None = None
_operator: BrowserOperator | None = None
_run_dir = None


def _list_videos(run_dir) -> list[str]:
    try:
        vids = run_dir / "videos"
        if not vids.exists():
            return []
        files = [p for p in vids.rglob("*") if p.is_file()]
        # newest-first
        files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return [str(p) for p in files]
    except Exception:
        return []


def _close_session() -> dict:
    """Close the Playwright session so videos flush; clear operator & session; return details."""
    global _session, _operator, _run_dir
    rd = _run_dir
    try:
        if _session:
            # prefer explicit close() if your session exposes it; otherwise use __exit__
            if hasattr(_session, "close"):
                _session.close()
            elif hasattr(_session, "__exit__"):
                _session.__exit__(None, None, None)
    except Exception as e:
        return {"ok": False, "error": f"close failed: {e}", "run_dir": str(rd) if rd else None}
    finally:
        _session = None
        _operator = None
        _run_dir = None
    vids = _list_videos(rd) if rd else []
    return {"ok": True, "run_dir": str(rd) if rd else None, "videos": vids}


def _ensure_session(headless: bool = True):
    global _session, _operator, _run_dir
    if _session is not None and _operator is not None and _run_dir is not None:
        return
    _run_dir = new_run_dir("mcp")
    cfg = BrowserConfig(headless=headless, record_video_dir=_run_dir / "videos")
    _session = BrowserSession(cfg).__enter__()  # keep session open for the MCP process
    _operator = BrowserOperator(_session, _run_dir)
    trace_event("mcp.session.started", {"run_dir": str(_run_dir), "wsl": _is_wsl()})


def _approval_payload_from_error(e: Exception) -> dict[str, Any] | None:
    # Your BrowserOperator raises: RuntimeError("Approval required: <id>")
    msg = str(e)
    key = "Approval required:"
    if isinstance(e, RuntimeError) and key in msg:
        appr_id = msg.split(key, 1)[1].strip()
        return {"ok": True, "approval_required": appr_id}
    return None


@mcp.tool()
def open_url(url: str) -> dict[str, Any]:
    """Open a URL (must be allowlisted)."""
    _ensure_session(headless=True)
    try:
        _operator.open_url(url)
        return {"ok": True, "run_dir": str(_run_dir)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def fill(selector: str, value: str) -> dict[str, Any]:
    """Fill an input by CSS selector."""
    _ensure_session(headless=True)
    try:
        _operator.fill(selector, value)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def click(selector: str, kind: str = "click", amount_usd: float | None = None) -> dict[str, Any]:
    """Click a selector. For purchases, use kind='purchase' and amount_usd."""
    _ensure_session(headless=True)
    try:
        _operator.click(selector, kind=kind, amount_usd=amount_usd)
        return {"ok": True, "executed": True}
    except Exception as e:
        # Convert gated click into a structured approval response
        payload = _approval_payload_from_error(e)
        if payload:
            return payload
        return {"ok": False, "error": str(e)}


@mcp.tool()
def extract_text(selector: str) -> dict[str, Any]:
    """Extract innerText from selector."""
    _ensure_session(headless=True)
    try:
        txt = _operator.extract_text(selector)
        return {"ok": True, "text": txt}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def screenshot(path: str = "") -> dict[str, Any]:
    """
    Save a screenshot. If 'path' is not absolute, save under the current run's /screens.
    Returns the resolved path.
    """
    _ensure_session(headless=True)
    try:
        if hasattr(_operator, "screenshot"):
            out = _operator.screenshot(path or "")
        else:
            # Fallback: write to run_dir/screens
            from pathlib import Path

            base = _run_dir / "screens"
            base.mkdir(parents=True, exist_ok=True)
            out = Path(path) if path else (base / f"{int(time.time()*1000)}_manual.png")
            out.parent.mkdir(parents=True, exist_ok=True)
            _session.page.screenshot(path=str(out))
            out = str(out)
        return {"ok": True, "path": out}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def close_session() -> dict:
    """Close the current browser session (flushes videos) and clear state."""
    result = _close_session()
    trace_event("mcp.session.closed", result)
    return result


@mcp.tool()
def ping() -> dict:
    """Health check."""
    return {
        "ok": True,
        "has_session": bool(_session),
        "run_dir": str(_run_dir) if _run_dir else None,
    }


@mcp.tool()
def get_run_dir() -> dict:
    """Return the current run directory (or null if none)."""
    return {"ok": True, "run_dir": str(_run_dir) if _run_dir else None}


@mcp.tool()
def policy_describe() -> dict:
    """
    Return the current domain allowlist and purchase threshold, as seen by the policy module.
    """
    try:
        current = policy_mod.current()
        return {
            "ok": True,
            "allowlist": current["allowlist"],
            "purchase_threshold_usd": current["purchase_threshold_usd"],
            "sensitive_keywords_count": len(current["sensitive_keywords"]),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def approvals_list(status: str = "pending", limit: int = 50) -> dict:
    """
    List approvals (default: pending). Returns lightweight fields for Claude UX.
    """
    try:
        items = approvals_store.list_all()
        out = []
        for it in items:
            s = it.get("status")
            if (status is None) or (s == status):
                out.append(
                    {
                        "approval_id": it.get("approval_id") or it.get("id"),
                        "status": s,
                        "action": it.get("action", {}),
                        "updated_at_ms": (it.get("status_history") or [{}])[-1].get("at"),
                    }
                )
            if len(out) >= max(1, min(limit, 200)):
                break
        return {"ok": True, "items": out}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def new_session(headless: bool = True) -> dict:
    """
    Close any existing session, then start a fresh one and return the new run_dir.
    """
    _close_session()
    _ensure_session(headless=headless)
    return {"ok": True, "run_dir": str(_run_dir)}


@mcp.tool()
def policy_reload() -> dict:
    """
    Reload the policy configuration from disk (hot-reload).
    Updates allowlist, thresholds, and keywords without restart.
    """
    try:
        updated = policy_mod.reload()
        return {"ok": True, "policy": updated}
    except Exception as e:
        return {"ok": False, "error": str(e)}


if __name__ == "__main__":
    # Stdio transport for Claude Desktop/Code
    mcp.run_stdio()
