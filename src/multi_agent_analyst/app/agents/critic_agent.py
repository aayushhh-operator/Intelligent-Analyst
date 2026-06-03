from __future__ import annotations

from multi_agent_analyst.app.llm.models import CriticResponse, InsightResponse, SQLResponse
from multi_agent_analyst.app.llm.prompts import CRITIC_SYSTEM_PROMPT


def run_critic_agent(llm, sql: SQLResponse, insights: InsightResponse) -> CriticResponse:
    prompt = (
        "Critique findings, validate evidence, and identify hallucination risks.\n"
        f"SQL used: {sql.sql}\n"
        f"Insights: {insights.insights}"
    )
    return llm.invoke_structured(CRITIC_SYSTEM_PROMPT, prompt, CriticResponse)
