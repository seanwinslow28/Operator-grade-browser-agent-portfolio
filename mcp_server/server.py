from __future__ import annotations
import sys, pathlib, json, time
from typing import Dict, Any
from mcp.server.fastmcp import FastMCP

# Allow running from repo root
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from operator_ops.browser.session import BrowserConfig, BrowserSession
from operator_ops.browser.actions import BrowserOperator

mcp = FastMCP("browser-ops")

# Keep a singleton-ish session for simplicity (demo)
session = None
operator = None
run_dir = None

@mcp.tool()
def open_url(url: str) -> Dict[str, Any]:
    """Open a URL (must be allowlisted)."""
    global session, operator, run_dir
    if session is None:
        from operator_ops.config import new_run_dir
        run_dir = new_run_dir("mcp-run")
        cfg = BrowserConfig(headless=True, record_video_dir=run_dir / "videos")
        session = BrowserSession(cfg).__enter__()  # start session
        operator = BrowserOperator(session, run_dir)
    operator.open_url(url)
    return {"ok": True, "run_dir": str(run_dir)}

@mcp.tool()
def fill(selector: str, value: str) -> Dict[str, Any]:
    """Fill an input by CSS selector."""
    operator.fill(selector, value)
    return {"ok": True}

@mcp.tool()
def click(selector: str, kind: str = "click", amount_usd: float | None = None) -> Dict[str, Any]:
    """Click a selector. For purchases, pass kind='purchase' and amount_usd."""
    try:
        operator.click(selector, kind=kind, amount_usd=amount_usd)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@mcp.tool()
def extract_text(selector: str) -> Dict[str, Any]:
    """Extract innerText from selector."""
    txt = operator.extract_text(selector)
    return {"ok": True, "text": txt}

@mcp.tool()
def screenshot(path: str) -> Dict[str, Any]:
    """Save a screenshot to the given path."""
    operator.s.s.page.screenshot(path=path)
    return {"ok": True, "path": path}

if __name__ == "__main__":
    mcp.run_stdio()
