# Researcher agent - collects information using Tavily search tool
# No LLM call here, only tool call to save cost and time

import time
from src.core.cost import create_tool_log
from src.core.state import AgentState
from src.tools.tavily_search import get_search_tool

def researcher_agent(state: AgentState):
    """Searches web for topic and returns research data."""
    print("[Researcher] Searching for:", state["topic"])

    search_tool = get_search_tool(max_results=3)

    start = time.time()
    results = search_tool.invoke(state["topic"])
    end = time.time()

    # Format results into clean text for Writer to read
    research_text = ""
    for item in results.get("results", []):
        research_text += f"Title: {item.get('title', '')}\n"
        research_text += f"Content: {item.get('content', '')}\n"
        research_text += f"Source: {item.get('url', '')}\n\n"

    print(f"[Researcher] Found {len(results.get('results', []))} results | "
          f"Time: {round(end - start, 2)}s | "
          f"Characters: {len(research_text)}")

    usage_log = create_tool_log(
    agent="researcher",
    tool="tavily_search",
    time_taken=end - start,
)

    return {
        "research_data": research_text,
        "usage_logs": [usage_log],
    }