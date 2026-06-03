import multi_agent_analyst.main as main_module


class _FakeGraph:
    def invoke(self, _state):
        return {
            "plan": {"steps": ["step_a"]},
            "sql": {"sql": "select 1"},
            "execution": {"row_count": 1, "rows": [{"value": 1}]},
            "insights": {"insights": ["insight_a"]},
            "visualization": {"charts": ["line_chart"]},
            "critic": {"approved": True, "issues": []},
            "report": {"summary": "ok", "recommendations": ["next_step"]},
        }


def test_main_runs(capsys, monkeypatch):
    monkeypatch.setattr(main_module, "build_graph", lambda: _FakeGraph())
    main_module.main([])
    captured = capsys.readouterr()
    assert '"summary": "ok"' in captured.out
