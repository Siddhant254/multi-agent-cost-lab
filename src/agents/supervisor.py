# Supervisor agent - decides accept or rework based on review score
# No LLM call here, only code logic to save cost and time

from src.core.state import AgentState

PASSING_SCORE = 7
MAX_REVISIONS = 2

def supervisor_agent(state: AgentState):
    """Checks score and revision count, decides accept or rework."""
    score = state["review_score"]
    revision_count = state["revision_count"]

    print(f"[Supervisor] Score: {score}/10 | "
          f"Revision: {revision_count}/{MAX_REVISIONS}")

    if score >= PASSING_SCORE:
        print("[Supervisor] Decision: ACCEPTED")
        return {"is_acceptable": True}

    if revision_count >= MAX_REVISIONS:
        print("[Supervisor] Decision: MAX REVISIONS REACHED, accepting as is")
        return {"is_acceptable": True}

    print("[Supervisor] Decision: REWORK needed")
    return {
        "is_acceptable": False,
        "revision_count": revision_count + 1,
    }