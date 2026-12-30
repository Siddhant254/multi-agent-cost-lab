# Reviewer agent - checks report quality using code check and LLM check
# Code check is free, LLM check costs tokens

import time
from langchain_core.messages import SystemMessage, HumanMessage

from src.core.state import AgentState
from src.core.llm import get_llm
from src.core.config import REVIEWER_MODEL
from src.core.schemas import ReviewResult
from src.core.cost import create_usage_log
from src.prompts.reviewer_prompt import REVIEWER_SYSTEM_PROMPT, get_reviewer_prompt
from langsmith import traceable

@traceable(name="code_check", run_type="tool")
def code_check(report: str) -> list[str]:
    """Free check using Python - no LLM, no cost."""
    issues = []

    word_count = len(report.split())
    if word_count < 100:
        issues.append(f"Report too short: {word_count} words")
    if word_count > 400:
        issues.append(f"Report too long: {word_count} words")

    if "##" not in report and "**" not in report:
        issues.append("No headings found in report")

    if "conclusion" not in report.lower():
        issues.append("Conclusion section missing")

    return issues

def reviewer_agent(state: AgentState):
    """Reviews report and returns score and feedback."""
    print("[Reviewer] Checking report quality...")

    # Step 1 - free code check
    code_issues = code_check(state["report"])
    if code_issues:
        print("[Reviewer] Code check issues:", code_issues)

    # Step 2 - LLM check with structured output
    llm = get_llm(REVIEWER_MODEL, temperature=0)
    structured_llm = llm.with_structured_output(ReviewResult, include_raw=True)

    user_prompt = get_reviewer_prompt(
        topic=state["topic"],
        research_data=state["research_data"],
        report=state["report"],
    )

    messages = [
        SystemMessage(content=REVIEWER_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    start = time.time()
    invoke_result = structured_llm.invoke(messages)
    end = time.time()

    # include_raw=True gives dict with raw response and parsed form
    result = invoke_result["parsed"]
    metadata = invoke_result["raw"].response_metadata

    input_tokens = metadata.get("prompt_eval_count", 0)
    output_tokens = metadata.get("eval_count", 0)
    time_taken = end - start

    # Combine code issues and LLM issues
    all_issues = code_issues + result.issues
    feedback = result.feedback
    if all_issues:
        feedback = feedback + " Issues: " + "; ".join(all_issues)

    print(f"[Reviewer] Score: {result.score}/10 | "
          f"Issues: {all_issues} | "
          f"Time: {round(time_taken, 2)}s | "
          f"Tokens: {input_tokens}+{output_tokens}")

    usage_log = create_usage_log(
        agent="reviewer",
        model=REVIEWER_MODEL,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        time_taken=time_taken,
    )

    return {
        "review_score": result.score,
        "review_feedback": feedback,
        "usage_logs": [usage_log],
    }