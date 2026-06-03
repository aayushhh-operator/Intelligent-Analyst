from __future__ import annotations

from multi_agent_analyst.app.llm.models import ExecutionResponse, InsightResponse
from multi_agent_analyst.app.llm.prompts import ANALYTICS_SYSTEM_PROMPT
from multi_agent_analyst.app.runtime.compression import compress_context


def run_analytics_agent(llm, execution: ExecutionResponse, user_query: str) -> InsightResponse:
    prompt = (
        "Identify anomalies, explain metric changes, and perform root-cause reasoning.\n"
        f"User query: {user_query}\n"
        f"Execution rows: {compress_context(str(execution.rows), 1200)}"
    )
    return llm.invoke_structured(ANALYTICS_SYSTEM_PROMPT, prompt, InsightResponse)
