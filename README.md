# Multi-Agent Analyst
Commercial-style, Groq-powered multi-agent analytics platform built with LangGraph and strict structured-output contracts.
## Core architecture
- **Provider**: Groq only
- **Model**: `openai/gpt-oss-120b`
- **API key env var**: `GROQ_API_KEY`
- **No direct LLM calls inside agents**: all model access is routed through `app/llm/groq_client.py`
- **Structured outputs**: every AI agent returns validated Pydantic responses
- **Web stack**: FastAPI backend + FastAPI-served frontend
## Repository layout
- `src/multi_agent_analyst/app/llm/`
  - `groq_client.py` (retry/error handling, streaming, logging, token tracking, prompt cache)
  - `prompts.py` (centralized system prompts)
  - `models.py` (Pydantic contracts)
  - `structured_output.py` (schema-guided parsing)
- `src/multi_agent_analyst/app/agents/`
  - Planner, SQL, Execution, Analytics, Visualization, Critic, Report nodes
- `src/multi_agent_analyst/app/pipeline/graph.py`
  - LangGraph flow: User Query → Planner → SQL → Execution → Analytics → Visualization → Critic → Report
- `src/multi_agent_analyst/app/runtime/`
  - query cache, prompt cache, semantic retrieval, context compression, logging
- `src/multi_agent_analyst/api/`
  - FastAPI app, API schemas/service, HTML template, static frontend assets
## Setup
1. Activate environment:
   - PowerShell: `.\\.venv\\Scripts\\Activate.ps1`
2. Install dependencies:
   - `pip install -e .[dev]`
3. Configure secrets in `.env`:
   - `GROQ_API_KEY=<your_key>`
## Run
- `python -m multi_agent_analyst.main --query "Explain metric changes for enterprise revenue"`
## Run web app (frontend + backend)
- Start server:
  - `uvicorn multi_agent_analyst.api.app:app --host 0.0.0.0 --port 8000`
- Open:
  - `http://localhost:8000`
## Test
- `pytest`
