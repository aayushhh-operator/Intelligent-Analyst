from fastapi.testclient import TestClient

from multi_agent_analyst.api.app import create_app


class _FakeExecutor:
    def invoke(self, _query: str):
        return {
            "plan": {"steps": ["profile revenue"]},
            "sql": {"sql": "select * from metrics"},
            "execution": {"row_count": 1, "rows": [{"metric": "revenue"}]},
            "insights": {"insights": ["enterprise segment declined"]},
            "visualization": {"charts": ["line chart"]},
            "critic": {"approved": True, "issues": []},
            "report": {"summary": "Revenue declined due to conversion drop", "recommendations": ["Fix checkout funnel"]},
        }


def test_health_route():
    client = TestClient(create_app(executor=_FakeExecutor()))
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "groq_configured" in payload


def test_index_route():
    client = TestClient(create_app(executor=_FakeExecutor()))
    response = client.get("/")
    assert response.status_code == 200
    assert "Multi-Agent Analyst" in response.text


def test_analyze_route():
    client = TestClient(create_app(executor=_FakeExecutor()))
    response = client.post("/api/analyze", json={"query": "Explain revenue decline"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["report"]["summary"] == "Revenue declined due to conversion drop"
    assert payload["duration_ms"] >= 0
