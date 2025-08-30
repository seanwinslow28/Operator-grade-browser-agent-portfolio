from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional
from pathlib import Path
import json, time
from .session import BrowserSession
from ..policy.guardrails import load_policy, is_domain_allowed, needs_approval, Action
from ..approvals import store as approvals

@dataclass
class AuditEvent:
    ts: float
    kind: str
    url: Optional[str] = None
    selector: Optional[str] = None
    value: Optional[str] = None
    ok: bool = True
    msg: Optional[str] = None
    screenshot_path: Optional[str] = None

class BrowserOperator:
    def __init__(self, session: BrowserSession, run_dir: Path):
        self.s = session
        self.run_dir = run_dir
        self.audit_path = run_dir / "audit.jsonl"
        self.screens_dir = run_dir / "screens"
        self.policy = load_policy()

    def _audit(self, e: AuditEvent):
        rec = asdict(e)
        with self.audit_path.open("a") as f:
            f.write(json.dumps(rec) + "\n")

    def _screen(self, tag: str) -> str:
        path = self.screens_dir / f"{int(time.time()*1000)}_{tag}.png"
        self.s.page.screenshot(path=str(path))
        return str(path)

    def open_url(self, url: str):
        if not is_domain_allowed(url, self.policy):
            sp = self._screen("blocked")
            self._audit(AuditEvent(time.time(), "blocked_url", url=url, ok=False, msg="Domain not allowlisted", screenshot_path=sp))
            raise RuntimeError(f"Blocked URL (not allowlisted): {url}")
        self.s.page.goto(url)
        sp = self._screen("open_url")
        self._audit(AuditEvent(time.time(), "open_url", url=url, screenshot_path=sp))

    def fill(self, selector: str, value: str):
        self.s.page.fill(selector, value)
        sp = self._screen("fill")
        self._audit(AuditEvent(time.time(), "fill", selector=selector, value=value, screenshot_path=sp))

    def click(self, selector: str, kind: str = "click", amount_usd: float | None = None):
        # Some clicks are effectively purchases
        action = Action(kind="purchase" if kind=="purchase" else "click", selector=selector, amount_usd=amount_usd, meta={})
        if needs_approval(action, self.policy):
            approval_id = approvals.add_pending({"kind": action.kind, "selector": selector, "amount_usd": amount_usd})
            sp = self._screen("approval_needed")
            self._audit(AuditEvent(time.time(), "approval_needed", selector=selector, ok=False, msg=f"pending:{approval_id}", screenshot_path=sp))
            raise RuntimeError(f"Approval required: {approval_id}")
        # else proceed
        self.s.page.click(selector)
        sp = self._screen("click")
        self._audit(AuditEvent(time.time(), "click", selector=selector, screenshot_path=sp))

    def extract_text(self, selector: str) -> str:
        txt = self.s.page.inner_text(selector)
        sp = self._screen("extract_text")
        self._audit(AuditEvent(time.time(), "extract_text", selector=selector, value=txt, screenshot_path=sp))
        return txt
