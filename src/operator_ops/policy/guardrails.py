from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional
import yaml, re, pathlib

POLICY_PATH = pathlib.Path(__file__).parent / "policy.yaml"

@dataclass
class Action:
    kind: str
    url: Optional[str] = None
    selector: Optional[str] = None
    value: Optional[str] = None
    amount_usd: Optional[float] = None
    meta: Dict[str, Any] = None

def load_policy() -> Dict[str, Any]:
    return yaml.safe_load(POLICY_PATH.read_text())

def is_domain_allowed(url: str, policy: Dict[str, Any]) -> bool:
    allow = policy.get("domains", {}).get("allowlist", [])
    return any(url.startswith(prefix) for prefix in allow)

def needs_approval(action: Action, policy: Dict[str, Any]) -> bool:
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
