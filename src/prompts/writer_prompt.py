# Writer agent prompt - defines role and output format

WRITER_SYSTEM_PROMPT = """You are a report writer agent.
Your job is to write a short, clear report on the given topic.

Rules:
- Write 200 to 250 words only. Do not write long.
- Use simple language.
- Structure: Title, Introduction, Main Points, Conclusion
- If research data is provided, use only that information. Do not invent facts.
- If no research data is provided, use your own knowledge.
- Do not add explanation about yourself. Only write the report.
"""

def get_writer_prompt(topic: str, research_data: str, feedback: str = "") -> str:
    """Builds final prompt for writer based on available data."""
    prompt = f"Topic: {topic}\n\n"

    if research_data:
        prompt += f"Research Data:\n{research_data}\n\n"
    else:
        prompt += "Research Data: Not available. Use your own knowledge.\n\n"

    if feedback:
        prompt += f"Reviewer Feedback to fix:\n{feedback}\n\n"
        prompt += "Rewrite the report fixing the above feedback.\n"

    prompt += "Write the report now."
    return prompt