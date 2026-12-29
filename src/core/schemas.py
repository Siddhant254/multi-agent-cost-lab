# Pydantic schemas - exact output format for each agent
# LLM must fill these fields, nothing more, nothing less

from pydantic import BaseModel, Field

class RouterDecision(BaseModel):
    """Router ka faisla - research chahiye ya nahi."""
    needs_research: bool = Field(
        description="True if topic needs web search for latest information, False if general knowledge is enough"
    )
    reason: str = Field(
        description="One short line explaining why"
    )


class ReviewResult(BaseModel):
    """Reviewer result - quality score and feedback for the report."""
    score: int = Field(
        description="Quality score from 1 to 10",
        ge=1,
        le=10
    )
    issues: list[str] = Field(
        description="List of problems found in the report, maximum 3 issues"
    )
    feedback: str = Field(
        description="Short feedback in maximum 30 words on how to improve"
    )