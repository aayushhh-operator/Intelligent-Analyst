from __future__ import annotations

from multi_agent_analyst.app.llm.models import (
    CriticResponse,
    InsightResponse,
    ReportResponse,
    VisualizationResponse,
)
from multi_agent_analyst.app.llm.prompts import REPORT_SYSTEM_PROMPT


def run_report_agent(
    llm,
    insights: InsightResponse,
    critic: CriticResponse,
    visualization: VisualizationResponse,
) -> ReportResponse:
    prompt = (
        "Generate an executive analytics report with recommendations.\n"
        f"Insights: {insights.insights}\n"
        f"Critic verdict: approved={critic.approved}, issues={critic.issues}\n"
        f"Visualization guidance: {visualization.charts}"
    )
    return llm.invoke_structured(REPORT_SYSTEM_PROMPT, prompt, ReportResponse)
