# FastAPI endpoint - exposes multi-agent report system as API
# Run: uvicorn api:app --reload

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.graph import build_graph
from src.core.cost import get_cost_summary
from main import get_initial_state

app = FastAPI(title="Multi-Agent Cost Lab")

# Build graph once at startup, not on every request
graph_app = build_graph()

class ReportRequest(BaseModel):
    """Request body for report generation."""
    topic: str = Field(min_length=3, max_length=200)

@app.get("/health")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}

@app.post("/generate-report")
def generate_report(request: ReportRequest):
    """Generates report for given topic with cost breakdown."""
    result = graph_app.invoke(
        get_initial_state(request.topic),
        config={
            "run_name": f"report-{request.topic}",
            "tags": ["multi-agent", "cost-lab", "api"],
            "metadata": {"topic": request.topic, "environment": "local"},
        },
    )

    return {
        "topic": request.topic,
        "report": result["report"],
        "review_score": result["review_score"],
        "review_feedback": result["review_feedback"],
        "revisions": result["revision_count"],
        "needs_research": result["needs_research"],
        "cost": get_cost_summary(result["usage_logs"]),
    }