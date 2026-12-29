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