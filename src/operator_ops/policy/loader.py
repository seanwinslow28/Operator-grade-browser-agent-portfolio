from __future__ import annotations

from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().with_name("policy.yaml")


def load_policy(path: Path | str = DEFAULT_PATH) -> dict:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Policy file not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def validate_policy(cfg: dict) -> list[str]:
    errs: list[str] = []
    d = cfg.get("domains", {})
    r = cfg.get("risk", {})
    allow = d.get("allowlist", [])
    if not isinstance(allow, list) or not all(isinstance(x, str) for x in allow):
        errs.append("domains.allowlist must be a list of strings")
    thr = r.get("purchase_threshold_usd", 1.0)
    try:
        float(thr)
    except Exception:
        errs.append("risk.purchase_threshold_usd must be numeric")
    sk = r.get("sensitive_keywords", [])
    if sk is not None and (not isinstance(sk, list) or not all(isinstance(x, str) for x in sk)):
        errs.append("risk.sensitive_keywords must be a list of strings")
    return errs
