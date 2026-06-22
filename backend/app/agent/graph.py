from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import dispatch_node, evaluation_node, state_update_node


def build_dispatch_graph() -> StateGraph:
    """Graph for dispatching outbound calls to all PENDING leads of a company."""
    graph = StateGraph(AgentState)

    graph.add_node("dispatch", dispatch_node)

    graph.set_entry_point("dispatch")
    graph.add_edge("dispatch", END)

    return graph.compile()


def build_evaluation_graph() -> StateGraph:
    """Graph for evaluating a completed call transcript and updating lead status."""
    graph = StateGraph(AgentState)

    graph.add_node("evaluate", evaluation_node)
    graph.add_node("update_status", state_update_node)

    graph.set_entry_point("evaluate")
    graph.add_edge("evaluate", "update_status")
    graph.add_edge("update_status", END)

    return graph.compile()


# Compiled graph instances (reused across requests)
dispatch_graph = build_dispatch_graph()
evaluation_graph = build_evaluation_graph()
