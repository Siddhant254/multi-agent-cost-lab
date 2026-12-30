# Multi-Agent Cost Lab

A production-style multi-agent report generation system built with LangGraph,
focused on **cost monitoring and observability** for LLM applications.

The main goal of this project is not just to generate reports, but to measure
exactly what each agent costs in tokens, time and money, and to apply
techniques that reduce that cost.

## Architecture

```text
START -> Router -> Researcher -> Writer -> Reviewer -> Supervisor -> END
              |                                  ^            |
              +-------------> Writer ------------+            |
                                                     rework loop
```

| Agent | Job | LLM Call |
|---|---|---|
| Router | Decides if web research is needed | Yes, structured output |
| Researcher | Collects information using Tavily search | No, tool only |
| Writer | Writes the report | Yes, free text |
| Reviewer | Scores report quality from 1 to 10 | Yes, structured output |
| Supervisor | Decides accept or rework | No, code logic only |

Key design rule: **if code can do the job, do not call an LLM.**
Supervisor and Researcher have zero token cost because of this.

## Cost Monitoring

Every agent writes a usage log into shared state. A reducer
(`Annotated[list, operator.add]`) collects logs from all agents,
including repeated calls inside the revision loop.

Sample run for topic `What are Python loops`:

| Agent | Calls | Input Tokens | Output Tokens | Time (s) | Cost ($) |
|---|---|---|---|---|---|
| router | 1 | 119 | 225 | 85.21 | 0.000238 |
| writer | 1 | 141 | 519 | 121.56 | 0.000509 |
| reviewer | 1 | 447 | 561 | 185.88 | 0.000639 |
| supervisor | 1 | 0 | 0 | 0.0 | 0.0 |
| **Total** | | | | **392.65** | **0.001386** |

Total tokens: **2012**, total cost: **Rs 0.115** per report.

### What the cost table revealed

- Reviewer is the most expensive agent at 46% of total cost, even though
  it only returns a score and feedback. Reason: a thinking model
  (`qwen3:1.7b`) generates hidden reasoning tokens.
- Router used 225 output tokens just to answer True or False, because
  the reason field was not length-limited.
- Supervisor cost is zero because it uses plain code instead of an LLM.
- Researcher was skipped for this topic, saving both search cost and
  Writer input tokens.

Manual token total was cross-verified with LangSmith tracing.
Both reported exactly **2012 tokens**.

## Cost Reduction Techniques Used

- **Model routing** - separate model config per agent in `.env`
- **Avoid LLM calls** - Supervisor and Researcher use code and tools only
- **Conditional routing / early exit** - Researcher is skipped when not needed
- **Context pruning** - only 3 search results, only title, content and source
- **Output limits** - word limit for Writer, length limits on structured fields
- **Loop cap** - maximum 2 revisions to prevent runaway cost
- **Cheap check first** - code-based quality check before LLM review
- **Structured output** - Pydantic schemas for decision-making agents

## Observability

LangSmith tracing is enabled through environment variables.
No code change is required, LangChain reports traces automatically.

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_key_here
LANGSMITH_PROJECT=multi-agent-cost-lab
```

Each run is named after its topic and tagged for filtering.
The `code_check` function is traced as a separate span using
the `@traceable` decorator.

## Tech Stack

- Python 3.12
- LangGraph and LangChain
- Ollama for local LLM inference
- Tavily for web search
- FastAPI for API endpoint
- LangSmith for tracing and observability
- Pydantic for structured output

## Setup

```bash
git clone <repo-url>
cd multi-agent-cost-lab
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` file from `.env.example` and add your keys:

```env
TAVILY_API_KEY=your_key_here
ROUTER_MODEL=qwen3:1.7b
WRITER_MODEL=qwen3:1.7b
REVIEWER_MODEL=qwen3:1.7b
SUPERVISOR_MODEL=qwen3:1.7b
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_key_here
LANGSMITH_PROJECT=multi-agent-cost-lab
```

Pull the model in Ollama:

```bash
ollama pull qwen3:1.7b
```

## Usage

### API

```bash
uvicorn api:app --reload
```

Open `http://127.0.0.1:8000/docs` and call `POST /generate-report`:

```json
{
  "topic": "What are Python loops"
}
```

Response includes the report, review score, feedback, revision count
and full agent-wise cost breakdown.

## Project Structure

```text
src/
  agents/     router, researcher, writer, reviewer, supervisor
  core/       config, llm, state, schemas, cost
  prompts/    system prompts for each agent
  tools/      tavily search tool
  graph.py    graph wiring with conditional edges and revision loop
main.py       command line entry point
api.py        FastAPI endpoint
```

## Planned Experiments

- Switch from thinking model to standard model and measure token drop
- Limit Router reason length and measure output token saving
- Compare cost of research topic vs general knowledge topic
- Measure revision loop cost multiplier
- Add response caching for repeated topics
- Add budget cap in rupees per run
