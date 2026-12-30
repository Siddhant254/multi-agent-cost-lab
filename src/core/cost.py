# Cost calculation - converts tokens into money
# Rates are in USD per 1000 tokens, based on typical API pricing
# Ollama is free locally, these rates simulate real API cost

MODEL_PRICING = {
    "qwen2.5:1.5b": {"input": 0.0002, "output": 0.0006},
    "qwen2.5:3b": {"input": 0.0004, "output": 0.0012},
    "qwen3:1.7b": {"input": 0.0003, "output": 0.0009},
}

DEFAULT_PRICING = {"input": 0.0005, "output": 0.0015}

def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Calculates cost in USD for given model and token count."""
    pricing = MODEL_PRICING.get(model, DEFAULT_PRICING)

    input_cost = (input_tokens / 1000) * pricing["input"]
    output_cost = (output_tokens / 1000) * pricing["output"]

    return round(input_cost + output_cost, 6)

def create_usage_log(agent: str, model: str, input_tokens: int,
                     output_tokens: int, time_taken: float) -> dict:
    """Creates one usage log entry for an agent call."""
    return {
        "agent": agent,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost_usd": calculate_cost(model, input_tokens, output_tokens),
        "time_seconds": round(time_taken, 2),
    }



# Tool pricing - cost per single tool call in USD
TOOL_PRICING = {
    "tavily_search": 0.008,
}

def create_tool_log(agent: str, tool: str, time_taken: float) -> dict:
    """Creates one usage log entry for a tool call, no tokens involved."""
    return {
        "agent": agent,
        "model": tool,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "cost_usd": TOOL_PRICING.get(tool, 0.0),
        "time_seconds": round(time_taken, 2),
    }


def print_cost_report(usage_logs: list[dict]):
    """Prints agent-wise cost summary table from usage logs."""
    print("\n========== COST REPORT ==========")
    print(f"{'Agent':<14}{'Calls':<8}{'In Tok':<10}{'Out Tok':<10}{'Time(s)':<10}{'Cost($)':<12}")
    print("-" * 64)

    # Group logs by agent name
    agent_summary = {}
    for log in usage_logs:
        agent = log["agent"]
        if agent not in agent_summary:
            agent_summary[agent] = {
                "calls": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "time_seconds": 0.0,
                "cost_usd": 0.0,
            }
        agent_summary[agent]["calls"] += 1
        agent_summary[agent]["input_tokens"] += log["input_tokens"]
        agent_summary[agent]["output_tokens"] += log["output_tokens"]
        agent_summary[agent]["time_seconds"] += log["time_seconds"]
        agent_summary[agent]["cost_usd"] += log["cost_usd"]

    total_cost = 0.0
    total_time = 0.0
    total_tokens = 0

    for agent, data in agent_summary.items():
        print(f"{agent:<14}{data['calls']:<8}{data['input_tokens']:<10}"
              f"{data['output_tokens']:<10}{round(data['time_seconds'], 2):<10}"
              f"{round(data['cost_usd'], 6):<12}")
        total_cost += data["cost_usd"]
        total_time += data["time_seconds"]
        total_tokens += data["input_tokens"] + data["output_tokens"]

    print("-" * 64)
    print(f"Total Tokens : {total_tokens}")
    print(f"Total Time   : {round(total_time, 2)} seconds")
    print(f"Total Cost   : ${round(total_cost, 6)}")
    print(f"Cost in INR  : Rs {round(total_cost * 83, 4)}")
    print("=================================\n")


def get_cost_summary(usage_logs: list[dict]) -> dict:
    """Returns agent-wise cost summary as dictionary for API response."""
    agent_summary = {}
    for log in usage_logs:
        agent = log["agent"]
        if agent not in agent_summary:
            agent_summary[agent] = {
                "calls": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "time_seconds": 0.0,
                "cost_usd": 0.0,
            }
        agent_summary[agent]["calls"] += 1
        agent_summary[agent]["input_tokens"] += log["input_tokens"]
        agent_summary[agent]["output_tokens"] += log["output_tokens"]
        agent_summary[agent]["time_seconds"] += log["time_seconds"]
        agent_summary[agent]["cost_usd"] += log["cost_usd"]

    total_tokens = sum(
        data["input_tokens"] + data["output_tokens"]
        for data in agent_summary.values()
    )
    total_time = sum(data["time_seconds"] for data in agent_summary.values())
    total_cost = sum(data["cost_usd"] for data in agent_summary.values())

    return {
        "agents": agent_summary,
        "total_tokens": total_tokens,
        "total_time_seconds": round(total_time, 2),
        "total_cost_usd": round(total_cost, 6),
        "total_cost_inr": round(total_cost * 83, 4),
    }