from __future__ import annotations


def compress_context(text: str, max_chars: int = 1500) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 3] + "..."
