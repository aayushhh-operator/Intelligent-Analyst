from __future__ import annotations

from multi_agent_analyst.app.llm.models import InvestigationPlan
from multi_agent_analyst.app.llm.prompts import PLANNER_SYSTEM_PROMPT
from multi_agent_analyst.app.runtime.compression import compress_context
from multi_agent_analyst.app.runtime.retrieval import SemanticRetriever


def run_planner(
    llm,
    retriever: SemanticRetriever,
    user_query: str,
) -> InvestigationPlan:
    docs = retriever.retrieve(user_query, top_k=3)
    context = "\n".join(f"{d.title}: {d.content}" for d in docs)
    compressed_context = compress_context(context, max_chars=1000)
    prompt = (
        "Create a concise business investigation plan for this query.\n"
        f"Query: {user_query}\n"
        f"Relevant context: {compressed_context}"
    )
    return llm.invoke_structured(PLANNER_SYSTEM_PROMPT, prompt, InvestigationPlan)
