from __future__ import annotations

import logging
import time
from collections.abc import Generator
from dataclasses import dataclass

from groq import Groq
from pydantic import BaseModel

from multi_agent_analyst.app.config import get_settings
from multi_agent_analyst.app.llm.structured_output import (
    build_structured_instruction,
    parse_structured_output,
)
from multi_agent_analyst.app.runtime.cache import InMemoryCache, stable_cache_key

# Reasoning models (e.g. openai/gpt-oss-120b) can spend the completion budget on
# internal reasoning and return empty assistant content unless effort is reduced.
_STRUCTURED_REASONING_EFFORT = "low"
_STRUCTURED_MAX_COMPLETION_TOKENS = 4096


@dataclass
class LLMUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResult:
    content: str
    usage: LLMUsage
    model: str


class GroqLLM:
    def __init__(
        self,
        *,
        model: str | None = None,
        max_retries: int = 3,
        retry_backoff_seconds: float = 0.8,
        prompt_cache: InMemoryCache[LLMResult] | None = None,
    ) -> None:
        settings = get_settings()
        self.model = model or settings.groq_model
        self.max_retries = max_retries
        self.retry_backoff_seconds = retry_backoff_seconds
        self.logger = logging.getLogger(self.__class__.__name__)
        self._client = Groq(api_key=settings.groq_api_key or None)
        self._prompt_cache = prompt_cache or InMemoryCache()

    def invoke(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_completion_tokens: int = 1024,
        top_p: float = 1.0,
        reasoning_effort: str = "medium",
    ) -> LLMResult:
        cache_key = self._cache_key(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
            top_p=top_p,
            reasoning_effort=reasoning_effort,
        )
        cached = self._prompt_cache.get(cache_key)
        if cached and cached.content.strip():
            self.logger.info("Prompt cache hit.")
            return cached

        last_result: LLMResult | None = None
        for attempt in range(1, self.max_retries + 1):
            completion = self._with_retries(
                lambda: self._client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=temperature,
                    max_completion_tokens=max_completion_tokens,
                    top_p=top_p,
                    reasoning_effort=reasoning_effort,
                    stream=False,
                )
            )
            content = completion.choices[0].message.content or ""
            usage = LLMUsage(
                prompt_tokens=getattr(completion.usage, "prompt_tokens", 0) or 0,
                completion_tokens=getattr(completion.usage, "completion_tokens", 0) or 0,
                total_tokens=getattr(completion.usage, "total_tokens", 0) or 0,
            )
            last_result = LLMResult(content=content, usage=usage, model=self.model)
            if content.strip():
                self._prompt_cache.set(cache_key, last_result)
                self.logger.info("Groq invoke complete. total_tokens=%s", usage.total_tokens)
                return last_result

            self.logger.warning(
                "Groq returned empty content (attempt %s/%s).",
                attempt,
                self.max_retries,
            )
            if attempt < self.max_retries:
                time.sleep(self.retry_backoff_seconds * attempt)

        raise ValueError("Groq returned empty content after retries.") from None

    def invoke_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_completion_tokens: int = 1024,
        top_p: float = 1.0,
        reasoning_effort: str = "medium",
    ) -> Generator[str, None, None]:
        stream = self._with_retries(
            lambda: self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_completion_tokens=max_completion_tokens,
                top_p=top_p,
                reasoning_effort=reasoning_effort,
                stream=True,
            )
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content or ""
            if delta:
                yield delta

    def invoke_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[BaseModel],
        temperature: float = 0.2,
    ) -> BaseModel:
        structured_instruction = build_structured_instruction(response_model)
        full_user_prompt = f"{user_prompt}\n\n{structured_instruction}"
        cache_key = self._cache_key(
            system_prompt=system_prompt,
            user_prompt=full_user_prompt,
            temperature=temperature,
            max_completion_tokens=_STRUCTURED_MAX_COMPLETION_TOKENS,
            top_p=1.0,
            reasoning_effort=_STRUCTURED_REASONING_EFFORT,
        )

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                result = self.invoke(
                    system_prompt=system_prompt,
                    user_prompt=full_user_prompt,
                    temperature=temperature,
                    max_completion_tokens=_STRUCTURED_MAX_COMPLETION_TOKENS,
                    reasoning_effort=_STRUCTURED_REASONING_EFFORT,
                )
                return parse_structured_output(result.content, response_model)
            except ValueError as exc:
                last_error = exc
                self._prompt_cache.delete(cache_key)
                self.logger.warning(
                    "Structured output parse failed (attempt %s/%s): %s",
                    attempt,
                    self.max_retries,
                    exc,
                )
                if attempt < self.max_retries:
                    time.sleep(self.retry_backoff_seconds * attempt)

        raise ValueError(
            f"Could not parse structured output for {response_model.__name__} after retries."
        ) from last_error

    def _cache_key(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_completion_tokens: int,
        top_p: float,
        reasoning_effort: str,
    ) -> str:
        return stable_cache_key(
            {
                "model": self.model,
                "system": system_prompt,
                "user": user_prompt,
                "temperature": temperature,
                "max_completion_tokens": max_completion_tokens,
                "top_p": top_p,
                "reasoning_effort": reasoning_effort,
            }
        )

    def _with_retries(self, operation):
        attempt = 0
        while True:
            try:
                return operation()
            except Exception as exc:  # noqa: BLE001
                attempt += 1
                self.logger.warning(
                    "Groq call failed (attempt %s/%s): %s",
                    attempt,
                    self.max_retries,
                    exc,
                )
                if attempt >= self.max_retries:
                    self.logger.exception("Groq call failed after retries.")
                    raise
                time.sleep(self.retry_backoff_seconds * attempt)
