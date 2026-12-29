# Writer agent - writes report based on topic and research data

import time
from langchain_core.messages import SystemMessage, HumanMessage
from src.core.cost import create_usage_log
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

    # Token info from metadata - this is cost data
    metadata = response.response_metadata
    input_tokens = metadata.get("prompt_eval_count", 0)
    output_tokens = metadata.get("eval_count", 0)
    time_taken = end - start

    print(f"[Writer] Time: {round(time_taken, 2)}s | "
          f"Input tokens: {input_tokens} | "
          f"Output tokens: {output_tokens}")

    # Create usage log for cost tracking
    usage_log = create_usage_log(
        agent="writer",
        model=WRITER_MODEL,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        time_taken=time_taken,
    )

    return {
        "report": response.content,
        "usage_logs": [usage_log],
    }