from __future__ import annotations

from .loader import load_policy

# Module-level current policy (populated at import)
ALLOWLIST = []
PURCHASE_THRESHOLD_USD = 1.0
SENSITIVE_KEYWORDS = []


def _apply(cfg: dict) -> None:
    global ALLOWLIST, PURCHASE_THRESHOLD_USD, SENSITIVE_KEYWORDS
    ALLOWLIST = (cfg.get("domains", {}) or {}).get("allowlist", []) or []
    PURCHASE_THRESHOLD_USD = float((cfg.get("risk", {}) or {}).get("purchase_threshold_usd", 1.0))
    SENSITIVE_KEYWORDS = (cfg.get("risk", {}) or {}).get("sensitive_keywords", []) or []


def reload(path: str | None = None) -> dict:
    cfg = load_policy(path) if path else load_policy()
    _apply(cfg)
    return current()


def current() -> dict:
    return {
        "allowlist": list(ALLOWLIST),
        "purchase_threshold_usd": PURCHASE_THRESHOLD_USD,
        "sensitive_keywords": list(SENSITIVE_KEYWORDS),
    }


def is_allowed_url(url: str) -> tuple[bool, str]:
    ok = any(url.startswith(pfx) for pfx in ALLOWLIST)
    return ok, ("" if ok else "URL not in policy allowlist")


# Initialize on import
_apply(load_policy())
