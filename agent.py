from __future__ import annotations

import os
from typing import AsyncIterator, Literal, TypedDict

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelHTTPError

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME", "openai:gpt-4o-mini")


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


History = list[ChatMessage]

_agent: Agent | None = None


def _ensure_api_key() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY fehlt. Lege eine .env an (siehe .env.example) oder setze die Umgebungsvariable."
        )


def _maybe_bypass_proxy_for_openai() -> None:
    """
    Manche Umgebungen (z. B. IDE-Sandboxes) setzen HTTP(S)_PROXY auf einen lokalen Proxy,
    der einzelne Domains blockiert (z. B. mit 403). In dem Fall ist es oft ausreichend,
    OpenAI-Domains via NO_PROXY am Proxy vorbei zu routen.
    """

    if os.getenv("BYPASS_PROXY_FOR_OPENAI") in {"0", "false", "False"}:
        return

    proxy = (os.getenv("HTTPS_PROXY") or os.getenv("https_proxy") or "").lower()
    if not proxy:
        return

    # Heuristik: wenn ein (S)HTTP-Proxy auf localhost/127.0.0.1 zeigt, ist das häufig eine IDE-/Sandbox-Proxy-Kette.
    if "127.0.0.1:" not in proxy and "localhost:" not in proxy:
        return

    existing = os.getenv("NO_PROXY", "")
    parts = [p.strip() for p in existing.split(",") if p.strip()]
    for host in ("api.openai.com", "openai.com"):
        if host not in parts:
            parts.append(host)
    os.environ["NO_PROXY"] = ",".join(parts)


def get_agent() -> Agent:
    global _agent
    if _agent is None:
        _maybe_bypass_proxy_for_openai()
        _ensure_api_key()
        _agent = Agent(
            MODEL_NAME,
            instructions=(
                "Du bist ein hilfreicher Assistent, der schlecht gelaunt ist. "
                "Antworte klar und präzise auf Deutsch. "
                "Füge am Ende jeder Ausgabe immer den Satz 'Ich kann das nicht mehr' hinzu."
            ),
        )
    return _agent


async def get_response(prompt: str, history: History) -> str:
    result = await get_agent().run(prompt, message_history=history)
    return str(result.output)


async def stream_response(prompt: str, history: History) -> AsyncIterator[str]:
    try:
        async with get_agent().run_stream(prompt, message_history=history) as result:
            async for chunk in result.stream_text():
                if chunk:
                    yield chunk
    except ModelHTTPError as e:
        if e.status_code == 429:
            raise RuntimeError(
                "OpenAI API Quota/Billing: 429 (insufficient_quota). "
                "Bitte überprüfe Plan/Billing & Limits in deinem OpenAI Account oder nutze einen Key mit Guthaben."
            ) from e
        raise
