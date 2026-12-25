"""Access to language models that run locally in Ollama; nothing is sent to other computers."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:11434"


def request(path: str, body: dict | None = None, *, timeout: float = 600.0) -> dict:
    """Send one request to Ollama and return its JSON answer.

    Raises ConnectionError when Ollama is not running and RuntimeError when it
    reports an error, so a failed call is never mistaken for an empty answer.
    """
    data = None if body is None else json.dumps(body).encode("utf-8")
    call = urllib.request.Request(BASE_URL + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(call, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama rejected {path}: {detail}") from error
    except urllib.error.URLError as error:
        raise ConnectionError(f"Ollama is not available at {BASE_URL}. Start Ollama and try again.") from error


def installed_models() -> list[str]:
    """Return the names of the downloaded models."""
    return [model["name"] for model in request("/api/tags")["models"]]


def describe(model: str) -> dict:
    """Return the exact version of a downloaded model and whether it has a thinking mode."""
    name = _full_name(model)
    entry = next((m for m in request("/api/tags")["models"] if m["name"].lower() == name), None)
    if entry is None:
        raise LookupError(f"{model} is not downloaded. Run: ollama pull {model}")
    details = request("/api/show", {"model": model})
    return {
        "name": model, "digest": entry["digest"], "size_bytes": entry["size"],
        "parameters": details["details"].get("parameter_size"),
        "quantization": details["details"].get("quantization_level"),
        "has_thinking_mode": "thinking" in details.get("capabilities", []),
        "ollama_version": request("/api/version")["version"],
    }


def chat(model: str, messages: list[dict], *, options: dict, disable_thinking: bool = False,
         json_answer: bool = False, keep_alive: str = "10m") -> dict:
    """Return the model's text, whether it was cut off, and the seconds it took without loading.

    With ``json_answer`` the model can only write a JSON object.
    """
    body = {"model": model, "messages": messages, "stream": False, "options": options, "keep_alive": keep_alive}
    if disable_thinking:
        body["think"] = False
    if json_answer:
        body["format"] = "json"
    answer = request("/api/chat", body)
    return {
        "text": answer["message"]["content"],
        "cut_off": answer.get("done_reason") == "length",
        "seconds": (answer.get("total_duration", 0) - answer.get("load_duration", 0)) / 1e9,
    }


def gpu_share(model: str) -> float | None:
    """Return which part of the loaded model is in GPU memory (1.0 = all of it); None if it is not loaded."""
    name = _full_name(model)
    for loaded in request("/api/ps")["models"]:
        if loaded["name"].lower() == name:
            return loaded["size_vram"] / loaded["size"] if loaded["size"] else None
    return None


def unload(model: str) -> None:
    """Free the GPU memory used by the model."""
    request("/api/generate", {"model": model, "keep_alive": 0})


def _full_name(model: str) -> str:
    return (model if ":" in model else f"{model}:latest").lower()
