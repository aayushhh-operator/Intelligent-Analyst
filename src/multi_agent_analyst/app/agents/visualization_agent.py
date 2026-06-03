from __future__ import annotations

from multi_agent_analyst.app.llm.models import ExecutionResponse, VisualizationResponse
from multi_agent_analyst.app.llm.prompts import VISUALIZATION_SYSTEM_PROMPT


def run_visualization_agent(llm, execution: ExecutionResponse) -> VisualizationResponse:
    prompt = (
        "Recommend BI visualizations based on dataset trends.\n"
        f"Rows: {execution.rows}"
    )
    return llm.invoke_structured(VISUALIZATION_SYSTEM_PROMPT, prompt, VisualizationResponse)
