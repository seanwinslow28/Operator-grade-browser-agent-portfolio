from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from operator_ops.approvals import store as approvals
from operator_ops.instrumentation.tracing import trace_event
from operator_ops.policy import policy as policy_mod
from operator_ops.webui.auth import decode_jwt, issue_jwt, verify_password

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
ART = ROOT / ".artifacts"
ART.mkdir(parents=True, exist_ok=True)

APP = FastAPI(title="Operator-Grade Web UI", docs_url=None, redoc_url=None)

# Configure CORS for Next.js frontend
origins = [
    "http://localhost:3000"
    "http://127.0.0.1:3000"
    "https://localhost:3000"
]

APP.add_middleware(
    CORSMiddleware
    allow_origins=origins
    allow_credentials=True
    allow_methods=["*"]
    allow_headers=["*"]

    allow_origin_regex=r"https://.*\.vercel\.app"
)

APP.mount("/artifacts", StaticFiles(directory=str(ART), html=False), name="artifacts")

TPL_DIR = Path(__file__).resolve().parent / "templates"
STATIC_DIR = Path(__file__).resolve().parent / "static"
TPL = Jinja2Templates(directory=str(TPL_DIR))
APP.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

WEBUI_TOKEN = os.getenv("WEBUI_TOKEN", "")


def _jwt_user(request: Request) -> dict | None:
    authz = request.headers.get("Authorization", "")
    if authz.startswith("Bearer "):
        tok = authz.split(" ", 1)[1].strip()
        return decode_jwt(tok)
    # cookie
    tok = request.cookies.get("auth", "")
    if tok:
        return decode_jwt(tok)
    return None


def _can_write(request: Request) -> bool:
    # JWT admin?
    user = _jwt_user(request)
    if user and user.get("role") == "admin":
        return True
    # Fallback: legacy token guard
    if WEBUI_TOKEN and (
        request.query_params.get("token") == WEBUI_TOKEN
        or request.headers.get("X-Auth-Token") == WEBUI_TOKEN
    ):
        return True
    return False


def _require_admin(request: Request):
    if not _can_write(request):
        raise HTTPException(status_code=403, detail="Admin role required")


def _list_runs() -> list[Path]:
    return sorted(
        [p for p in ART.glob("run-*") if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True
    )


def _read_jsonl(p: Path, max_lines: int = 200) -> list[dict[str, Any]]:
    if not p.exists():
        return []
    items = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            items.append(json.loads(line))
        except Exception:
            continue
    return items[-max_lines:]


@APP.get("/healthz")
def healthz():
    root = Path(__file__).resolve().parents[3]
    arts = root / ".artifacts"
    latest = None
    if arts.exists():
        runs = sorted(
            [p for p in arts.glob("run-*") if p.is_dir()]
            key=lambda p: p.stat().st_mtime
            reverse=True
        )
        latest = runs[0].name if runs else None
    return {"status": "ok", "version": "v1.0.0", "latest_run": latest, "ts": int(time.time())}


@APP.get("/", response_class=HTMLResponse)
def home(request: Request):
    user = _jwt_user(request)
    runs = _list_runs()[:10]
    metrics = {}
    mpath = ART / "metrics.json"
    if mpath.exists():
        try:
            metrics = json.loads(mpath.read_text())
        except Exception:
            metrics = {}
    return TPL.TemplateResponse(
        "index.html"
        {
            "request": request
            "runs": [r.name for r in runs]
            "metrics": metrics
            "policy": policy_mod.current()
            "token_set": bool(WEBUI_TOKEN)
            "user": user
        }
    )


@APP.get("/approvals", response_class=HTMLResponse)
def approvals_page(request: Request, status: str = "pending"):
    user = _jwt_user(request)
    try:
        items = approvals.list_all()
    except Exception:
        items = []
    if status:
        items = [x for x in items if x.get("status") == status]
    return TPL.TemplateResponse(
        "approvals.html"
        {
            "request": request
            "items": items
            "status": status
            "token_set": bool(WEBUI_TOKEN)
            "user": user
        }
    )


@APP.post("/approvals/{approval_id}/approve")
def approve(request: Request, approval_id: str, note: str = Form(default="approved via webui")):
    _require_admin(request)
    try:
        if hasattr(approvals, "approve"):
            approvals.approve(approval_id, note=note)
        else:
            # Fallback: upsert with status
            approvals.upsert_approval(
                {"approval_id": approval_id, "status": "approved", "note": note}
            )
        trace_event("webui.approvals.approve", {"approval_id": approval_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    return RedirectResponse(url="/approvals", status_code=303)


@APP.post("/approvals/{approval_id}/reject")
def reject(request: Request, approval_id: str, reason: str = Form(default="rejected via webui")):
    _require_admin(request)
    try:
        if hasattr(approvals, "reject"):
            approvals.reject(approval_id, reason=reason)
        else:
            approvals.upsert_approval(
                {"approval_id": approval_id, "status": "rejected", "note": reason}
            )
        trace_event("webui.approvals.reject", {"approval_id": approval_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    return RedirectResponse(url="/approvals", status_code=303)


@APP.get("/runs", response_class=HTMLResponse)
def runs(request: Request):
    user = _jwt_user(request)
    rs = _list_runs()
    return TPL.TemplateResponse("runs.html", {"request": request, "runs": rs, "user": user})


@APP.get("/runs/{run_id}", response_class=HTMLResponse)
def run_detail(request: Request, run_id: str):
    user = _jwt_user(request)
    rd = ART / run_id
    if not rd.exists():
        raise HTTPException(status_code=404, detail="Run not found")
    audit = _read_jsonl(rd / "audit.jsonl", max_lines=300)
    screens = (
        sorted((rd / "screens").glob("*.png"), key=lambda p: p.name)
        if (rd / "screens").exists()
        else []
    )
    videos_dir = rd / "videos"
    videos = []
    if videos_dir.exists():
        videos = [p for p in videos_dir.rglob("*") if p.is_file()]
    return TPL.TemplateResponse(
        "run_detail.html"
        {
            "request": request
            "run_id": run_id
            "audit": audit
            "screens": [str(p.relative_to(ART)) for p in screens]
            "videos": [str(p.relative_to(ART)) for p in videos]
            "user": user
        }
    )


@APP.get("/auth", response_class=HTMLResponse)
def auth_page(request: Request):
    user = _jwt_user(request)
    return TPL.TemplateResponse("auth.html", {"request": request, "user": user})


@APP.post("/auth/login")
def auth_login(request: Request, username: str = Form(...), password: str = Form(...)):
    u = verify_password(username, password)
    if not u:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    tok = issue_jwt(username, u.get("role", "viewer"))
    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie("auth", tok, httponly=True, samesite="lax", secure=False)
    return resp


@APP.post("/auth/logout")
def auth_logout(request: Request):
    resp = RedirectResponse(url="/", status_code=303)
    resp.delete_cookie("auth")
    return resp


@APP.post("/portfolio/build")
def build_portfolio(request: Request):
    """Build portfolio into .artifacts/portfolio for static serving."""
    try:
        # Get latest run
        runs = _list_runs()
        if not runs:
            raise HTTPException(status_code=404, detail="No runs found to build portfolio from")

        latest_run = runs[0].name
        out_dir = ART / "portfolio"
        cmd = [
            sys.executable
            "-m"
            "operator_ops.cli"
            "make-portfolio"
            "--run-dir"
            str(ART / latest_run)
            "--out-dir"
            str(out_dir)
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr or r.stdout)
        trace_event("webui.portfolio.build", {"run": latest_run})
        return RedirectResponse(url="/artifacts/portfolio", status_code=303)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


def serve(host: str = "127.0.0.1", port: int = 8787):
    import uvicorn

    uvicorn.run(APP, host=host, port=port, reload=False)
