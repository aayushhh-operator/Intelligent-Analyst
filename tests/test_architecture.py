from pathlib import Path


def test_agents_do_not_import_groq_sdk_directly():
    agents_dir = Path("D:/Multi-Agent Analyst/src/multi_agent_analyst/app/agents")
    for path in agents_dir.glob("*.py"):
        source = path.read_text(encoding="utf-8")
        assert "from groq import" not in source
        assert "Groq(" not in source
