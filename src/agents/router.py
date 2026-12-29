# Router node - decides if research is needed based on topic
# Uses structured output so LLM returns exact format

import time
from langchain_core.messages import SystemMessage, HumanMessage

from src.core.state import AgentState
from src.core.llm import get_llm
from src.core.config import ROUTER_MODEL
from src.core.schemas import RouterDecision
from src.prompts.router_prompt import ROUTER_SYSTEM_PROMPT

def router_node(state: AgentState):
    """Reads topic, decides needs_research True or False."""
    print("[Router] Topic check kar raha hai:", state["topic"])

    llm = get_llm(ROUTER_MODEL, temperature=0)

    # Bind schema - now LLM must return RouterDecision format
    structured_llm = llm.with_structured_output(RouterDecision)

    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=f"Topic: {state['topic']}"),
    ]

    start = time.time()
    decision = structured_llm.invoke(messages)
    end = time.time()

    print(f"[Router] needs_research={decision.needs_research} | "
          f"Reason: {decision.reason} | "
          f"Time: {round(end - start, 2)}s")

    return {"needs_research": decision.needs_research}