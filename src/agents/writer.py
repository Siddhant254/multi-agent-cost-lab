# Writer agent - writes report based on topic and research data

import time
from langchain_core.messages import SystemMessage, HumanMessage

from src.core.state import AgentState
from src.core.llm import get_llm
from src.core.config import WRITER_MODEL
from src.prompts.writer_prompt import WRITER_SYSTEM_PROMPT, get_writer_prompt

def writer_agent(state: AgentState):
    """Reads topic and research, writes report, returns updated report."""
    print("[Writer] Report likh raha hai...")

    # Writer needs creativity, so temperature is higher
    llm = get_llm(WRITER_MODEL, temperature=0.7)

    # Build prompt from state
    user_prompt = get_writer_prompt(
        topic=state["topic"],
        research_data=state["research_data"],
        feedback=state["review_feedback"],
    )

    messages = [
        SystemMessage(content=WRITER_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    start = time.time()
    response = llm.invoke(messages)
    end = time.time()

    # Token info from metadata - this is cost data, printing for now
    metadata = response.response_metadata
    print(f"[Writer] Time: {round(end - start, 2)}s | "
          f"Input tokens: {metadata.get('prompt_eval_count')} | "
          f"Output tokens: {metadata.get('eval_count')}")

    return {"report": response.content}