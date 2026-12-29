# Router node - decides if research is needed based on topic
# Uses structured output so LLM returns exact format

import time
from langchain_core.messages import SystemMessage, HumanMessage
from src.core.cost import create_usage_log
from src.core.state import AgentState
from src.core.llm import get_llm
from src.core.config import ROUTER_MODEL
from src.core.schemas import RouterDecision
from src.prompts.router_prompt import ROUTER_SYSTEM_PROMPT

def router_node(state: AgentState):
    """Reads topic, decides needs_research True or False."""
    print("[Router] Checking topic:", state["topic"])

    llm = get_llm(ROUTER_MODEL, temperature=0)

    # Bind schema - now LLM must return RouterDecision format
    structured_llm = llm.with_structured_output(RouterDecision, include_raw=True)

    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=f"Topic: {state['topic']}"),
    ]

    start = time.time()
    result = structured_llm.invoke(messages)
    end = time.time()

    # include_raw=True gives dict with raw response and parsed form
    decision = result["parsed"]
    raw_response = result["raw"]
    metadata = raw_response.response_metadata

    input_tokens = metadata.get("prompt_eval_count", 0)
    output_tokens = metadata.get("eval_count", 0)
    time_taken = end - start

    print(f"[Router] needs_research={decision.needs_research} | "
          f"Reason: {decision.reason} | "
          f"Time: {round(time_taken, 2)}s | "
          f"Tokens: {input_tokens}+{output_tokens}")

    usage_log = create_usage_log(
        agent="router",
        model=ROUTER_MODEL,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        time_taken=time_taken,
    )

    return {
        "needs_research": decision.needs_research,
        "usage_logs": [usage_log],
    }