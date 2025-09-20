from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from ..approvals import store as approvals
from ..instrumentation.tracing import span, trace_event
from ..policy.guardrails import Action, is_domain_allowed, load_policy, needs_approval

if TYPE_CHECKING:
    from pathlib import Path

    from .session import BrowserSession

try:
    from ..instrumentation.metrics import measure, record_action
except ImportError:
    # Fallback if metrics not available
    from contextlib import contextmanager

    @contextmanager
    def measure(name, metadata=None):
        yield

    def record_action(name, duration, success, metadata=None):
        pass


try:
    from .retry_utils import RetryConfig, retry_with_backoff
    from .selector_repair import repair_and_retry
except ImportError:
    # Fallback if retry/repair not available
    def retry_with_backoff(config=None):
        return lambda f: f

    repair_and_retry = None


@dataclass
class AuditEvent:
    ts: float
    kind: str
    url: str | None = None
    selector: str | None = None
    value: str | None = None
    ok: bool = True
    msg: str | None = None
    screenshot_path: str | None = None


class BrowserOperator:
    def __init__(self, session: BrowserSession, run_dir: Path, dry_run: bool = False):
        self.s = session
        self.run_dir = run_dir
        self.audit_path = run_dir / "audit.jsonl"
        self.screens_dir = run_dir / "screens"
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.screens_dir.mkdir(parents=True, exist_ok=True)
        self.policy = load_policy()
        self.dry_run = dry_run or (os.getenv("OPERATOR_DRY_RUN", "0") == "1")
        self.cache_ttl_sec = int(os.getenv("OPERATOR_CACHE_TTL", "30"))
        self._cache = {}  # (url, selector) -> (value, expires_at)

    def _cache_get(self, url: str, selector: str):
        if self.cache_ttl_sec <= 0:
            return None
        key = (url, selector)
        rec = self._cache.get(key)
        if not rec:
            return None
        val, exp = rec
        if time.time() < exp:
            trace_event("cache.hit", {"url": url, "selector": selector})
            return val
        self._cache.pop(key, None)
        return None

    def _cache_set(self, url: str, selector: str, value: str):
        if self.cache_ttl_sec <= 0:
            return
        self._cache[(url, selector)] = (value, time.time() + self.cache_ttl_sec)

    def _audit(self, e: AuditEvent):
        rec = asdict(e)
        with self.audit_path.open("a") as f:
            f.write(json.dumps(rec) + "\n")

    def _screen(self, tag: str) -> str:
        path = self.screens_dir / f"{int(time.time()*1000)}_{tag}.png"
        self.s.page.screenshot(path=str(path))
        return str(path)

    def open_url(self, url: str):
        meta = {"op": "open_url", "url": url}
        with span("browser.open_url", meta):
            with measure("open_url", metadata={"url": url}):
                if not is_domain_allowed(url, self.policy):
                    sp = self._screen("blocked")
                    self._audit(
                        AuditEvent(
                            time.time(),
                            "blocked_url",
                            url=url,
                            ok=False,
                            msg="Domain not allowlisted",
                            screenshot_path=sp,
                        )
                    )
                    raise RuntimeError(f"Blocked URL (not allowlisted): {url}")
                self.s.page.goto(url)
                sp = self._screen("open_url")
                self._audit(AuditEvent(time.time(), "open_url", url=url, screenshot_path=sp))
                trace_event("browser.open_url.done", {"status": True, "url": url})

    @retry_with_backoff(config=RetryConfig(max_attempts=3, initial_delay=0.5))
    def fill(self, selector: str, value: str):
        meta = {
            "op": "fill",
            "selector": selector,
            "value_preview": (value[:2] + "…" if value else ""),
        }
        with span("browser.fill", meta):
            with measure("fill", metadata={"selector": selector}):
                if repair_and_retry:
                    # Try with selector repair if available
                    context = {"value": value}
                    repair_and_retry(self.s.page, self.s.page.fill, selector, context, value=value)
                else:
                    self.s.page.fill(selector, value)
                sp = self._screen("fill")
                self._audit(
                    AuditEvent(
                        time.time(), "fill", selector=selector, value=value, screenshot_path=sp
                    )
                )
                trace_event("browser.fill.done", {"selector": selector})

    @retry_with_backoff(config=RetryConfig(max_attempts=3, initial_delay=0.5))
    def click(self, selector: str, kind: str = "click", amount_usd: float | None = None):
        meta = {"op": "click", "selector": selector, "kind": kind, "amount_usd": amount_usd or 0.0}
        with span("browser.click", meta):
            with measure("click", metadata={"selector": selector, "kind": kind}):
                # Check for approvals even in dry-run
                action = Action(
                    kind="purchase" if kind == "purchase" else "click",
                    selector=selector,
                    amount_usd=amount_usd,
                    meta={},
                )
                if needs_approval(action, self.policy):
                    approval_id = approvals.add_pending(
                        {"kind": action.kind, "selector": selector, "amount_usd": amount_usd}
                    )
                    sp = self._screen("approval_needed")
                    self._audit(
                        AuditEvent(
                            time.time(),
                            "approval_needed",
                            selector=selector,
                            ok=False,
                            msg=f"pending:{approval_id}",
                            screenshot_path=sp,
                        )
                    )
                    raise RuntimeError(f"Approval required: {approval_id}")

                # Dry-run mode: log but don't click
                if self.dry_run:
                    ts = time.time()
                    sp = self._screen("click_dry_run")
                    self._audit(
                        AuditEvent(
                            ts,
                            "click",
                            selector=selector,
                            msg="dry_run:would_have_clicked",
                            screenshot_path=sp,
                        )
                    )
                    # Also write dry_run marker to audit
                    with self.audit_path.open("a") as f:
                        f.write(
                            json.dumps(
                                {
                                    "ts": ts,
                                    "kind": "click",
                                    "selector": selector,
                                    "dry_run": True,
                                    "would_have_clicked": True,
                                }
                            )
                            + "\n"
                        )
                    trace_event("browser.click.dry_run", {"selector": selector, "kind": kind})
                    return  # Skip actual click

                # Normal execution
                if repair_and_retry:
                    # Try with selector repair if available
                    context = {"kind": kind}
                    repair_and_retry(self.s.page, self.s.page.click, selector, context)
                else:
                    self.s.page.click(selector)
                sp = self._screen("click")
                self._audit(AuditEvent(time.time(), "click", selector=selector, screenshot_path=sp))
                trace_event(
                    "browser.click.done",
                    {"selector": selector, "kind": kind, "amount_usd": amount_usd or 0.0},
                )

    def extract_text(self, selector: str) -> str:
        meta = {"op": "extract_text", "selector": selector}
        with span("browser.extract_text", meta):
            url = self.s.page.url
            cached = self._cache_get(url, selector)
            if cached is not None:
                return cached
            txt = self.s.page.inner_text(selector)
            self._cache_set(url, selector, txt)
            trace_event("cache.miss", {"url": url, "selector": selector, "len": len(txt or "")})
            sp = self._screen("extract_text")
            self._audit(
                AuditEvent(
                    time.time(), "extract_text", selector=selector, value=txt, screenshot_path=sp
                )
            )
            trace_event("browser.extract_text.done", {"selector": selector, "len": len(txt or "")})
            return txt

    def screenshot(self, path_hint: str | None = None) -> str:
        """
        Take a screenshot. If 'path_hint' is provided, write there (and create dirs).
        Otherwise, write under run_dir/screens with a timestamped name.
        Returns the absolute path string.
        """
        from pathlib import Path

        if path_hint:
            out = Path(path_hint)
            out.parent.mkdir(parents=True, exist_ok=True)
        else:
            out = self.screens_dir / f"{int(time.time()*1000)}_manual.png"
        self.s.page.screenshot(path=str(out))
        return str(out)
