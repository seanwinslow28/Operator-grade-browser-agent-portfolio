from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / ".artifacts"


def _hash_file(p: Path) -> str:
    try:
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()[:12]
    except Exception:
        return "n/a"


def playwright_info() -> dict[str, Any]:
    try:
        subprocess.check_output(
            [sys.executable, "-m", "playwright", "install", "--help"],
            stderr=subprocess.STDOUT,
            text=True,
            timeout=10,
        )
        return {"playwright_cli": True, "detail": "ok"}
    except Exception as e:
        return {"playwright_cli": False, "detail": str(e)}


def env_report() -> dict[str, Any]:
    policy = ROOT / "src" / "operator_ops" / "policy" / "policy.yaml"
    gates = ROOT / "src" / "operator_ops" / "evals" / "offline" / "gates.yaml"
    mcp_config_hint = os.path.join(os.getenv("APPDATA", ""), "Claude", "claude_desktop_config.json")

    report = {
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "cwd": str(ROOT),
        "langfuse_env_present": bool(os.getenv("LANGFUSE_PUBLIC_KEY"))
        and bool(os.getenv("LANGFUSE_SECRET_KEY")),
        "mcp_config_hint": mcp_config_hint,
        "policy_hash": _hash_file(policy) if policy.exists() else "missing",
        "gates_hash": _hash_file(gates) if gates.exists() else "missing",
        "artifacts_exists": ART.exists(),
        "latest_run": None,
        "metrics_exists": (ART / "metrics.json").exists(),
        "playwright": playwright_info(),
        "cache_ttl_sec": int(os.getenv("OPERATOR_CACHE_TTL", "30")),
    }
    runs = (
        sorted(
            [p for p in ART.glob("run-*") if p.is_dir()],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if ART.exists()
        else []
    )
    if runs:
        report["latest_run"] = runs[0].name
    return report


def export_diagnostics_zip() -> Path:
    diag_dir = ART / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    out_zip = diag_dir / f"diag-{ts}.zip"

    files: list[Path] = []
    # Latest run (if any)
    runs = (
        sorted(
            [p for p in ART.glob("run-*") if p.is_dir()],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if ART.exists()
        else []
    )
    if runs:
        rd = runs[0]
        for rel in ["audit.jsonl", "screens", "videos"]:
            p = rd / rel
            if p.exists():
                files.append(p)
    # Metrics, policy, gates, server logs (if any)
    for rel in ["metrics.json"]:
        p = ART / rel
        if p.exists():
            files.append(p)
    policy = ROOT / "src" / "operator_ops" / "policy" / "policy.yaml"
    gates = ROOT / "src" / "operator_ops" / "evals" / "offline" / "gates.yaml"
    for p in [policy, gates]:
        if p.exists():
            files.append(p)
    # Claude/Claude Desktop logs (best-effort)
    appdata = Path(os.getenv("APPDATA", "")) / "Claude" / "logs"
    if appdata.exists():
        files.append(appdata)

    import zipfile

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for src in files:
            if src.is_dir():
                for fp in src.rglob("*"):
                    if fp.is_file():
                        try:
                            arcname = str(fp.relative_to(ROOT))
                        except ValueError:
                            # File outside ROOT (e.g., Claude logs)
                            arcname = f"external/{fp.parent.name}/{fp.name}"
                        z.write(fp, arcname=arcname)
            else:
                try:
                    arcname = str(src.relative_to(ROOT))
                except ValueError:
                    arcname = f"external/{src.name}"
                z.write(src, arcname=arcname)
    return out_zip
