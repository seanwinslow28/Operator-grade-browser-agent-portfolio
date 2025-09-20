from __future__ import annotations

from langgraph.graph import END, StateGraph

from .nodes import finalize, planner, verify
from .state import AgentState


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("planner", planner)
    g.add_node("verify", verify)
    g.add_node("finalize", finalize)
    g.set_entry_point("planner")
    g.add_edge("planner", "verify")
    g.add_edge("verify", "finalize")
    g.add_edge("finalize", END)
    return g.compile()
