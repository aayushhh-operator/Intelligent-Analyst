from __future__ import annotations

import argparse
import json

from multi_agent_analyst.app.pipeline.graph import build_graph


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run Multi-Agent Analyst workflow.")
    parser.add_argument(
        "--query",
        default="Explain the week-over-week revenue decline and identify root causes.",
        help="Business question to investigate.",
    )
    args = parser.parse_args(argv)

    graph = build_graph()
    result = graph.invoke({"user_query": args.query})
    output = {
        "plan": result.get("plan", {}),
        "sql": result.get("sql", {}),
        "execution": result.get("execution", {}),
        "insights": result.get("insights", {}),
        "visualization": result.get("visualization", {}),
        "critic": result.get("critic", {}),
        "report": result.get("report", {}),
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
