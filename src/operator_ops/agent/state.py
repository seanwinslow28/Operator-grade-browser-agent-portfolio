from __future__ import annotations
from typing import TypedDict, Annotated, List, Dict, Any
import operator

class AgentState(TypedDict, total=False):
    query: str
    plan: str
    messages: Annotated[List[Dict[str, Any]], operator.add]
    steps: Annotated[List[Dict[str, Any]], operator.add]
    approvals: Annotated[List[Dict[str, Any]], operator.add]
    final: str
    metrics: Dict[str, float]
    run_dir: str
