# Reviewer agent prompt - quality check criteria for report

REVIEWER_SYSTEM_PROMPT = """You are a strict report reviewer.
Your job is to check report quality and give a score from 1 to 10.

Check these 4 points:
1. Relevance - Does report match the topic? Off-topic means low score.
2. Factual Grounding - If research data is provided, report must use it. Invented facts mean low score.
3. Structure - Title, introduction, main points, conclusion must be present.
4. Clarity - Simple language, no repetition, easy to understand.

Scoring guide:
- 9 to 10: Excellent, ready to publish
- 7 to 8: Good, minor issues only
- 5 to 6: Average, needs improvement
- 1 to 4: Poor, major problems

Be strict. Do not give high score easily.
List maximum 3 issues. Keep feedback short.
"""

def get_reviewer_prompt(topic: str, research_data: str, report: str) -> str:
    """Builds final prompt for reviewer based on report and research."""
    prompt = f"Topic: {topic}\n\n"

    if research_data:
        prompt += f"Research Data:\n{research_data}\n\n"
    else:
        prompt += "Research Data: Not available. Check based on general knowledge.\n\n"

    prompt += f"Report to Review:\n{report}\n\n"
    prompt += "Review this report and give score, issues and feedback."
    return prompt