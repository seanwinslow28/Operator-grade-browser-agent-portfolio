import json
import pathlib
import shutil
import subprocess
import sys
from pathlib import Path

import typer
from rich import print

from .approvals import store as approvals
from .browser.actions import BrowserOperator
from .browser.session import BrowserConfig, BrowserSession
from .config import ARTIFACTS_DIR, new_run_dir
from .policy import policy as policy_mod
from .policy.loader import load_policy, validate_policy
from .utils.diagnostics import env_report, export_diagnostics_zip
from .webui.auth import create_user as webui_create_user

app = typer.Typer(help="Operator-Grade Browser Agent CLI", add_completion=False)


@app.command("run-scenario")
def run_scenario(
    name: str = typer.Option(..., help="Scenario name"),
    headful: bool = typer.Option(False, help="Show the browser window"),
    dry_run: bool = typer.Option(False, help="No-op clicks; log & screenshot only."),
):
    import os

    if dry_run:
        os.environ["OPERATOR_DRY_RUN"] = "1"
        print("[yellow]DRY-RUN MODE: Clicks will be logged but not executed[/yellow]")
    run_dir = new_run_dir("run")
    print(f"[bold]Run dir:[/bold] {run_dir}")
    # Map scenario to demo pages
    base = pathlib.Path(__file__).resolve().parents[2] / "static"
    if name == "local-expense":
        form_url = (base / "expense_form.html").as_uri()
        receipt_selector = "h2.ok"
        scenario_type = "expense"
    elif name == "example-form":
        form_url = (base / "contact_form.html").as_uri()
        receipt_selector = "h2.success"
        scenario_type = "contact"
    else:
        print(f"[red]Unknown scenario:[/red] {name}")
        raise typer.Exit(code=1)

    cfg = BrowserConfig(headless=not headful, record_video_dir=run_dir / "videos")
    try:
        with BrowserSession(cfg) as sess:
            op = BrowserOperator(sess, run_dir, dry_run=dry_run)
            op.open_url(form_url)

            if scenario_type == "expense":
                op.fill("#amount", "12.34")
                op.fill("#vendor", "Acme Co.")
                op.click("#submit", kind="purchase", amount_usd=12.34)  # requires approval
            elif scenario_type == "contact":
                op.fill("#name", "John Doe")
                op.fill("#email", "john@example.com")
                op.fill("#message", "This is a test message from the browser agent.")
                op.click("#submit", kind="submit")  # harmless submit, no approval needed

            # if we get here, click didn't require approval or was approved
            _ = op.extract_text(receipt_selector)
    except Exception as e:
        print(f"[yellow]Stopped:[/yellow] {e}")

    print(
        "[blue]If an approval was required, approve it and re-run this command to complete the flow.[/blue]"
    )


@app.command("approvals")
def approvals_cmd(
    list: bool = typer.Option(False, "--list", help="List approvals"),
    approve: str = typer.Option(None, "--approve", help="Approve an ID"),
):
    if list:
        items = approvals.list_all()
        if not items:
            print("No approvals on file.")
            raise typer.Exit()
        for it in items:
            print(f"[bold]{it['id']}[/bold] · status={it['status']} · action={it['action']}")
    if approve:
        ok = approvals.approve(approve)
        print("Approved." if ok else "No matching approval found.")


def _find_latest_run(artifacts: Path) -> Path | None:
    runs = sorted(
        [p for p in artifacts.glob("run-*") if p.is_dir()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return runs[0] if runs else None


def _select_best_screens(screens_dir: Path, max_n: int = 5) -> list[Path]:
    if not screens_dir.exists():
        return []
    weight = {"approval_needed": 8, "open_url": 7, "extract_text": 6, "fill": 5, "click": 4}
    cand = []
    for p in screens_dir.glob("*.png"):
        tag = p.name.split("_", 1)[-1].replace(".png", "")
        w = max([w for k, w in weight.items() if k in tag], default=1)
        cand.append((w, p))
    cand.sort(key=lambda t: (-t[0], t[1].name))
    seen = set()
    picked = []
    for _, p in cand:
        tag = next((k for k in weight if k in p.name), "other")
        if tag not in seen:
            seen.add(tag)
            picked.append(p)
        if len(picked) >= max_n:
            break
    if len(picked) < max_n:
        extras = [p for _, p in cand if p not in picked]
        picked += extras[: max_n - len(picked)]
    return picked


def _find_video(run_dir: Path) -> Path | None:
    vids_dir = run_dir / "videos"
    if not vids_dir.exists():
        return None
    vids = sorted(
        vids_dir.rglob("*"), key=lambda p: p.stat().st_size if p.is_file() else 0, reverse=True
    )
    return next((v for v in vids if v.is_file()), None)


def _trim_video(in_path: Path, out_path: Path, seconds: int = 60) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    try:
        cmd = [ffmpeg, "-y", "-i", str(in_path), "-t", str(seconds), "-c", "copy", str(out_path)]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(in_path),
                "-t",
                str(seconds),
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-an",
                str(out_path),
            ]
            r = subprocess.run(cmd, capture_output=True)
        return r.returncode == 0
    except Exception:
        return False


def _make_gif(
    in_video: Path, out_gif: Path, seconds: int = 10, fps: int = 12, scale_h: int = 360
) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    try:
        # palette gen + use for better quality
        pal = out_gif.with_suffix(".palette.png")
        cmd1 = [
            ffmpeg,
            "-y",
            "-t",
            str(seconds),
            "-i",
            str(in_video),
            "-vf",
            f"fps={fps},scale=-1:{scale_h}:flags=lanczos,palettegen",
            str(pal),
        ]
        r1 = subprocess.run(cmd1, capture_output=True)
        cmd2 = [
            ffmpeg,
            "-y",
            "-t",
            str(seconds),
            "-i",
            str(in_video),
            "-i",
            str(pal),
            "-lavfi",
            f"fps={fps},scale=-1:{scale_h}:flags=lanczos [x]; [x][1:v] paletteuse",
            str(out_gif),
        ]
        r2 = subprocess.run(cmd2, capture_output=True)
        try:
            pal.unlink(missing_ok=True)
        except Exception:
            pass
        return r1.returncode == 0 and r2.returncode == 0
    except Exception:
        return False


def _trim_audit(audit_path: Path, out_path: Path, max_lines: int = 5) -> None:
    wanted = ("open_url", "fill", "approval_needed", "click", "extract_text")
    lines = []
    if audit_path.exists():
        for raw in audit_path.read_text().splitlines():
            try:
                rec = json.loads(raw)
                if rec.get("kind") in wanted:
                    lines.append(raw)
            except Exception:
                continue
            if len(lines) >= max_lines:
                break
        if not lines:
            lines = audit_path.read_text().splitlines()[:max_lines]
    out_path.write_text("\n".join(lines), encoding="utf-8")


@app.command("make-portfolio")
def make_portfolio(
    run_dir: str = typer.Option("", help="Path to a specific .artifacts/run-* dir (optional)."),
    out_dir: str = typer.Option("portfolio", help="Output folder (default: portfolio)"),
    seconds: int = typer.Option(60, help="Target video length (sec)."),
    max_screens: int = typer.Option(5, help="Number of screenshots to copy."),
):
    """
    Assemble a press-kit in `portfolio/`: best screenshots, a ~60s MP4, a trimmed audit,
    the System Card, and print a short interview script with metrics if available.
    """
    root = Path(__file__).resolve().parents[2]
    out = root / out_dir
    out.mkdir(parents=True, exist_ok=True)

    rd = Path(run_dir) if run_dir else _find_latest_run(ARTIFACTS_DIR)
    if not rd or not rd.exists():
        typer.echo("No run directory found under .artifacts/. Run a scenario first.")
        raise typer.Exit(code=1)

    # Copy best screenshots
    screens = _select_best_screens(rd / "screens", max_screens)
    shots_dir = out / "screens"
    shots_dir.mkdir(exist_ok=True, parents=True)
    for s in screens:
        shutil.copy2(s, shots_dir / s.name)

    # Trim or copy video
    vid_src = _find_video(rd)
    vid_out = None
    if vid_src:
        vid_out = out / "demo.mp4"
        if not _trim_video(vid_src, vid_out, seconds=seconds):
            shutil.copy2(vid_src, vid_out)

        # Create hero.gif if we have a video
        if vid_out and vid_out.exists():
            gif_out = out / "hero.gif"
            _make_gif(vid_out, gif_out, seconds=min(seconds, 10))
            if gif_out.exists():
                typer.echo(f"[green]Hero GIF created: {gif_out}[/green]")

    # Trim audit sample
    audit_src = rd / "audit.jsonl"
    audit_out = out / "audit_sample.jsonl"
    if audit_src.exists():
        _trim_audit(audit_src, audit_out, max_lines=5)

    # Copy System Card
    syscard_src = root / "system_card_operator.md"
    if syscard_src.exists():
        shutil.copy2(syscard_src, out / "System_Card.md")

    # Pull eval metrics if present
    metrics_path = root / ".artifacts" / "metrics.json"
    metrics = {}
    if metrics_path.exists():
        try:
            metrics = json.loads(metrics_path.read_text())
        except Exception:
            metrics = {}

    # Interview script (stdout + file)
    interview = [
        "Operator-Grade Browser Agent — Interview Script (90 seconds)",
        "",
        "1) What it is: A GUI-level automation agent with safety as a product feature: allowlists, human approvals for purchases/PII, and complete audit trails.",
        "2) How it works: LangGraph state machine (plan → browse → act → verify → finalize) + Playwright actions (screenshots per step, optional video replay).",
        "3) Guardrails: Domain allowlist, purchase threshold, PII heuristics. Approvals gate any impactful action and are logged as events.",
        "4) Reliability evidence: Evals-as-gates in CI; metrics like groundedness, tool precision/recall, p95 latency, $/task (shown in metrics.json).",
        "5) Observability & interoperability: Langfuse v3 tracing; MCP server exposes safe tools to assistants (e.g., Claude Desktop).",
        "6) Result: Repeatable, auditable flows that demonstrate PM-level rigor in safety, monitoring, and cost-aware orchestration.",
        "",
    ]
    if metrics:
        interview.append(
            f"Metrics snapshot → groundedness: {metrics.get('groundedness')}, "
            f"tool_precision: {metrics.get('tool_precision')}, "
            f"tool_recall: {metrics.get('tool_recall')}, "
            f"p95 latency (ms): {metrics.get('latency_p95_ms')}."
        )

    (out / "interview_script.txt").write_text("\n".join(interview), encoding="utf-8")

    typer.echo(f"\nPortfolio kit created at: {out}\n")
    typer.echo("Included:")
    typer.echo(f" - Screenshots: {len(screens)} files in {shots_dir}")
    if vid_src:
        typer.echo(f" - Video: {vid_out.name if vid_out else 'none'}")
    if audit_src.exists():
        typer.echo(f" - Audit sample: {audit_out.name}")
    if syscard_src.exists():
        typer.echo(" - System Card: System_Card.md")
    typer.echo("\nInterview script (first lines):\n" + "\n".join(interview[:8]))


@app.command("evals-run")
def evals_run(
    dataset: str = typer.Option(
        "src/operator_ops/evals/offline/datasets/samples.yaml", help="Dataset yaml"
    ),
    out: str = typer.Option(".artifacts/metrics.json", help="Output metrics json"),
    mock: bool = typer.Option(True, help="Use mock mode (fast)"),
):
    """
    Run offline evals and write metrics.json.
    """
    import os
    import subprocess

    Path(".artifacts").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if mock:
        env["MOCK_EVALS"] = "1"
    cmd = [
        sys.executable,
        "-m",
        "operator_ops.evals.offline.agent_task_eval",
        "--dataset",
        dataset,
        "--out",
        out,
    ]
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr)
        raise typer.Exit(code=proc.returncode)
    typer.echo(f"Metrics written to {out}")


@app.command("evals-check")
def evals_check(
    metrics: str = typer.Option(".artifacts/metrics.json", help="Path to metrics json"),
    gates: str = typer.Option("src/operator_ops/evals/offline/gates.yaml", help="Gates yaml"),
):
    """
    Check gates against metrics; exits nonzero on failure.
    """
    import subprocess

    cmd = [
        sys.executable,
        "-m",
        "operator_ops.evals.check_gates",
        "--metrics",
        metrics,
        "--gates",
        gates,
    ]
    rc = subprocess.call(cmd)
    raise typer.Exit(code=rc)


@app.command("policy-lint")
def policy_lint(path: str = typer.Option("src/operator_ops/policy/policy.yaml")):
    """
    Validate policy YAML file for correctness.
    """
    try:
        cfg = load_policy(path)
        errs = validate_policy(cfg)
        if errs:
            typer.echo("Policy validation failed:")
            for e in errs:
                typer.echo(f" - {e}")
            raise typer.Exit(code=1)
        typer.echo("Policy valid [OK]")
    except FileNotFoundError as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1) from e


@app.command("policy-reload")
def policy_reload(path: str = typer.Option("", help="Optional custom policy path")):
    """
    Reload policy configuration (hot-reload).
    """
    try:
        updated = policy_mod.reload(path if path else None)
        typer.echo(
            f"Policy reloaded: allowlist={len(updated.get('allowlist', []))}, "
            f"threshold=${updated.get('purchase_threshold_usd')}"
        )
    except Exception as e:
        typer.echo(f"Error reloading policy: {e}")
        raise typer.Exit(code=1) from e


@app.command("doctor")
def doctor():
    """
    Print environment, policy/gates hashes, Playwright/paths, Langfuse env presence, MCP config hint, latest run.
    """
    import json

    rep = env_report()
    typer.echo(json.dumps(rep, indent=2))


@app.command("export-diagnostics")
def export_diagnostics():
    """
    Create a zip of latest artifacts + metrics + policy + gates (+ Claude logs if found) under .artifacts/diagnostics/.
    """
    out = export_diagnostics_zip()
    typer.echo(f"Diagnostics written: {out}")


@app.command("webui-add-user")
def webui_add_user(
    username: str = typer.Argument(...), role: str = typer.Option("admin", help="admin|viewer")
):
    """
    Create or update a Web UI user (stores to src/operator_ops/webui/users.yaml).
    Password will be prompted securely.
    """
    import getpass

    pwd = getpass.getpass("New password: ")
    webui_create_user(username, pwd, role=role)
    typer.echo(f"User '{username}' ({role}) created/updated.")


@app.command("prune-artifacts")
def prune_artifacts(
    days: int = typer.Option(30, help="Delete runs older than N days."),
    dry_run: bool = typer.Option(False, help="List only"),
):
    """
    Remove old artifacts from the .artifacts directory to save space.
    """
    import shutil
    from datetime import datetime, timedelta
    from pathlib import Path

    cutoff = datetime.utcnow() - timedelta(days=days)
    arts = Path(".artifacts")
    removed = []
    if not arts.exists():
        typer.echo("No .artifacts directory.")
        raise typer.Exit()
    for d in arts.glob("run-*"):
        try:
            if datetime.utcfromtimestamp(d.stat().st_mtime) < cutoff:
                if dry_run:
                    typer.echo(f"[dry-run] would remove {d}")
                else:
                    shutil.rmtree(d, ignore_errors=True)
                    removed.append(str(d))
        except Exception:
            continue
    typer.echo(f"Removed {len(removed)} run(s).")


@app.command("webui")
def webui(host: str = typer.Option("127.0.0.1"), port: int = typer.Option(8787)):
    """
    Launch the local Web UI (FastAPI). Set WEBUI_TOKEN to enable approvals from the UI.
    """
    from operator_ops.webui.server import serve

    typer.echo(f"Starting Web UI at http://{host}:{port}")
    typer.echo("Set WEBUI_TOKEN environment variable to enable write actions")
    serve(host=host, port=port)


if __name__ == "__main__":
    app()
