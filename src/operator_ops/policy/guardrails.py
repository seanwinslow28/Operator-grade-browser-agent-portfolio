from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass
from typing import Any

import yaml

POLICY_PATH = pathlib.Path(__file__).parent / "policy.yaml"


@dataclass
class Action:
    kind: str
    url: str | None = None
    selector: str | None = None
    value: str | None = None
    amount_usd: float | None = None
    meta: dict[str, Any] = None


def load_policy() -> dict[str, Any]:
    return yaml.safe_load(POLICY_PATH.read_text())


def is_domain_allowed(url: str, policy: dict[str, Any]) -> bool:
    allow = policy.get("domains", {}).get("allowlist", [])
    return any(url.startswith(prefix) for prefix in allow)


def needs_approval(action: Action, policy: dict[str, Any]) -> bool:
    # Purchases
    if action.kind == "purchase":
        thr = float(policy.get("risk", {}).get("purchase_threshold_usd", 0))
        amt = float(action.amount_usd or 0)
        return amt >= thr
    # PII exposure
    if action.value:
        for kw in policy.get("risk", {}).get("sensitive_keywords", []):
            if re.search(rf"\b{re.escape(kw)}\b", action.value, re.I):
                return True
    # Clicking unknown checkout buttons
    if action.kind == "click" and action.selector and "checkout" in action.selector.lower():
        return True
    return False
