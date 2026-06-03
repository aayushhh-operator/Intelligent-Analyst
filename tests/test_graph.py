from pathlib import Path


def test_graph_declares_required_workflow_order():
    graph_file = Path("D:/Multi-Agent Analyst/src/multi_agent_analyst/app/pipeline/graph.py")
    source = graph_file.read_text(encoding="utf-8")
    assert 'graph.add_edge("planner", "sql")' in source
    assert 'graph.add_edge("sql", "execution")' in source
    assert 'graph.add_edge("execution", "analytics")' in source
    assert 'graph.add_edge("analytics", "visualization")' in source
    assert 'graph.add_edge("visualization", "critic")' in source
    assert 'graph.add_edge("critic", "report")' in source
