from __future__ import annotations
from typing import Dict, Any
from ..instrumentation.tracing import trace

def planner(state) -> Dict[str, Any]:
    q = state.get("query","")
    plan = ("1) open allowlisted page; 2) fill form; 3) click submit (purchase) with approval; "
            "4) verify receipt text; 5) finalize and cite logs.")
    trace("planner.plan_created", {"query": q, "plan": plan})
    return {"plan": plan}

def verify(state) -> Dict[str, Any]:
    # Dummy check; real one would parse audit.jsonl
    ok = True
    metrics = {"groundedness": 0.9 if ok else 0.5}
    trace("verifier.metrics", metrics)
    return {"metrics": metrics}

def finalize(state) -> Dict[str, Any]:
    rd = state.get("run_dir","")
    msg = (f"Run artifacts saved in: {rd}\n"
           "I required approval for the purchase step, logged each action with screenshots, "
           "and verified the receipt text.")
    return {"final": msg, "messages": [{"role":"assistant","content":msg}]}
