from __future__ import annotations

import json
import re
from typing import TypeVar

from pydantic import BaseModel

TModel = TypeVar("TModel", bound=BaseModel)

_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*\n?(.*?)\n?```\s*$", re.DOTALL | re.IGNORECASE)


def build_structured_instruction(model_cls: type[TModel]) -> str:
    schema = model_cls.model_json_schema()
    compact_schema = json.dumps(schema, separators=(",", ":"))
    return (
        "Return only valid JSON matching this JSON schema. "
        "Do not add markdown or explanations.\n"
        f"SCHEMA:{compact_schema}"
    )


def parse_structured_output(content: str, model_cls: type[TModel]) -> TModel:
    payload = _extract_json(content)
    return model_cls.model_validate(payload)


def _strip_markdown_fence(text: str) -> str:
    stripped = text.strip()
    match = _FENCE_PATTERN.match(stripped)
    if match:
        return match.group(1).strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return stripped


def _extract_json(content: str) -> dict:
    text = _strip_markdown_fence(content)
    if not text:
        raise ValueError("No valid JSON object found in model output.")

    try:
        raw = json.loads(text)
        if isinstance(raw, dict):
            return raw
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    start = text.find("{")
    while start >= 0:
        try:
            raw, _ = decoder.raw_decode(text, start)
            if isinstance(raw, dict):
                return raw
        except json.JSONDecodeError:
            pass
        start = text.find("{", start + 1)

    raise ValueError("No valid JSON object found in model output.")
