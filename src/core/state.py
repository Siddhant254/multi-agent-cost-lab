# Shared state for multi-agent system
# Every agent reads from this and writes back to this
# No agent talks directly to another agent

from typing import TypedDict, Annotated
import operator

class AgentState(TypedDict):
    # User input
    topic: str

    # Router decision - True means Tavily search needed
    needs_research: bool

    # Researcher output - collected information from Tavily
    research_data: str

    # Writer output - generated report
    report: str

    # Reviewer output - quality score and feedback
    review_score: int
    review_feedback: str

    # Supervisor decision - accept or rework
    is_acceptable: bool

    # How many times report was sent back - used to stop infinite loop and control cost
    revision_count: int

    usage_logs: Annotated[list[dict], operator.add]