from multi_agent_analyst.app.llm.groq_client import GroqLLM
from multi_agent_analyst.app.runtime.cache import InMemoryCache


class _FakeCompletion:
    def __init__(self, content: str) -> None:
        self.choices = [_FakeChoice(content)]
        self.usage = _FakeUsage()


class _FakeChoice:
    def __init__(self, content: str) -> None:
        self.message = _FakeMessage(content)


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


class _FakeUsage:
    prompt_tokens = 1
    completion_tokens = 1
    total_tokens = 2


class _FakeGroqClient:
    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)
        self.chat = self
        self.completions = self

    def create(self, **_kwargs):
        content = self._responses.pop(0)
        return _FakeCompletion(content)


def test_invoke_does_not_cache_empty_content():
    fake_client = _FakeGroqClient(["", '{"steps":["ok"]}'])
    llm = GroqLLM(prompt_cache=InMemoryCache())
    llm._client = fake_client  # noqa: SLF001

    result = llm.invoke("system", "user", reasoning_effort="low")
    assert result.content == '{"steps":["ok"]}'
    assert len(fake_client._responses) == 0
