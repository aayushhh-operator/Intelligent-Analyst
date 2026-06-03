from __future__ import annotations

import threading
from typing import Any

from multi_agent_analyst.app.pipeline.graph import build_graph


class PipelineExecutor:
    """Thread-safe lazy wrapper around the LangGraph pipeline."""

    def __init__(self) -> None:
        self._graph = None
        self._lock = threading.Lock()

    def invoke(self, query: str) -> dict[str, Any]:
        graph = self._get_graph()
        result = graph.invoke({"user_query": query})
        return {
            "plan": result.get("plan", {}),
            "sql": result.get("sql", {}),
            "execution": result.get("execution", {}),
            "insights": result.get("insights", {}),
            "visualization": result.get("visualization", {}),
            "critic": result.get("critic", {}),
            "report": result.get("report", {}),
        }

    def _get_graph(self):
        if self._graph is None:
            with self._lock:
                if self._graph is None:
                    self._graph = build_graph()
        return self._graph
