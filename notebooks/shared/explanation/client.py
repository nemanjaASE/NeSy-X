"""Access to the language model: a local one in Ollama or a cloud service."""

from __future__ import annotations

from collections.abc import Callable

from .. import ollama

# local: Ollama on this computer; no case data leaves it. groq: cloud service, needs LLM_API_KEY.
PROVIDERS = ("local", "groq")
GROQ_URL = "https://api.groq.com/openai/v1"
# Holds the instructions, the brief, the answer and its corrections; a longer conversation would be cut without warning.
LOCAL_CONTEXT = 8192

Complete = Callable[[list[dict]], str]


def connect(provider: str, model: str, *, api_key: str | None = None, temperature: float = 0.1,
            max_tokens: int = 2000, timeout: float = 300.0) -> Complete:
    """Return a function that sends chat messages to the model and returns its answer.

    A thinking mode is turned off, because it would use up the space for the answer.
    Raises ValueError for an unknown provider or a missing key, and LookupError when
    a local model is not downloaded. API errors are raised by the returned function.
    """
    if provider not in PROVIDERS:
        raise ValueError(f"PROVIDER must be one of {sorted(PROVIDERS)}.")
    if provider == "groq" and not api_key:
        raise ValueError("The groq provider needs LLM_API_KEY in notebooks/.env.")
    if provider == "local":
        thinks = ollama.describe(model)["has_thinking_mode"]
        options = {"temperature": temperature, "seed": 42, "num_predict": max_tokens, "num_ctx": LOCAL_CONTEXT}
        return lambda messages: ollama.chat(model, messages, options=options, disable_thinking=thinks,
                                            json_answer=True)["text"]
    from openai import OpenAI

    client = OpenAI(base_url=GROQ_URL, api_key=api_key, timeout=timeout)

    def complete(messages: list[dict]) -> str:
        completion = client.chat.completions.create(
            model=model, messages=messages, temperature=temperature, max_tokens=max_tokens,
            response_format={"type": "json_object"})
        return completion.choices[0].message.content or ""

    return complete
