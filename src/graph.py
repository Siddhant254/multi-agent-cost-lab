# Main graph - connects all agents with conditional routing
# Router decides whether Researcher runs or is skipped

from langgraph.graph import StateGraph, START, END

from src.core.state import AgentState
from src.agents.router import router_node
from src.agents.researcher import researcher_agent
from src.agents.writer import writer_agent

def route_after_router(state: AgentState):
    """Decides next node based on Router decision."""
    if state["needs_research"]:
        return "researcher"
    return "writer"

def build_graph():
    """Builds and returns compiled multi-agent graph."""
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("router", router_node)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("writer", writer_agent)

    # Add edges
    graph.add_edge(START, "router")

    # Conditional edge - Router decision decides next step
    graph.add_conditional_edges(
        "router",
        route_after_router,
        {
            "researcher": "researcher",
            "writer": "writer",
        },
    )

    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)

    return graph.compile()