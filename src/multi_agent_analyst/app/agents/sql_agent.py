from __future__ import annotations

from multi_agent_analyst.app.llm.models import InvestigationPlan, SQLResponse
from multi_agent_analyst.app.llm.prompts import SQL_SYSTEM_PROMPT


def run_sql_agent(llm, user_query: str, plan: InvestigationPlan) -> SQLResponse:
    prompt = (
        "Generate SQL for business analysis. Include joins and filters.\n"
        f"User query: {user_query}\n"
        f"Plan steps: {plan.steps}"
    )
    return llm.invoke_structured(SQL_SYSTEM_PROMPT, prompt, SQLResponse)
