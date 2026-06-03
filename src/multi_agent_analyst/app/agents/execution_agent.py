from __future__ import annotations

from multi_agent_analyst.app.llm.models import ExecutionResponse, SQLResponse


def run_execution_agent(sql_response: SQLResponse) -> ExecutionResponse:
    checksum = sum(ord(ch) for ch in sql_response.sql) % 5 + 3
    rows = [
        {
            "segment": f"segment_{idx + 1}",
            "current_value": 100 - (idx * 8),
            "prior_value": 110 - (idx * 5),
            "delta_pct": round((((100 - (idx * 8)) / (110 - (idx * 5))) - 1) * 100, 2),
        }
        for idx in range(checksum)
    ]
    return ExecutionResponse(row_count=len(rows), rows=rows)
