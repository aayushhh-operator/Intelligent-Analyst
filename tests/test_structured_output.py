import pytest

from multi_agent_analyst.app.llm.models import InvestigationPlan, SQLResponse
from multi_agent_analyst.app.llm.structured_output import parse_structured_output


def test_parse_structured_output_parses_embedded_json():
    content = 'Response: {"steps":["Profile KPI trend","Isolate segment drop"]}'
    parsed = parse_structured_output(content, InvestigationPlan)
    assert parsed.steps == ["Profile KPI trend", "Isolate segment drop"]


def test_parse_structured_output_strips_markdown_fence():
    content = '```json\n{"sql":"SELECT 1"}\n```'
    parsed = parse_structured_output(content, SQLResponse)
    assert parsed.sql == "SELECT 1"


def test_parse_structured_output_rejects_empty_content():
    with pytest.raises(ValueError, match="No valid JSON object found"):
        parse_structured_output("", InvestigationPlan)


def test_parse_structured_output_handles_sql_with_braces_in_strings():
    content = '{"sql":"SELECT CASE WHEN x > 0 THEN 1 END FROM t"}'
    parsed = parse_structured_output(content, SQLResponse)
    assert "CASE WHEN" in parsed.sql
