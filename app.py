from __future__ import annotations

from typing import Any, AsyncIterator, Iterable, Mapping, cast

import gradio as gr

from agent import History, stream_response


def _is_message_dict(x: object) -> bool:
    return (
        isinstance(x, Mapping)
        and isinstance(x.get("role"), str)
        and isinstance(x.get("content"), str)
    )


def _normalize_history(history: object) -> History:
    if not history:
        return []

    converted: History = []

    # Gradio kann je nach Konfiguration entweder
    # - list[tuple[user, assistant]] oder
    # - list[{"role": "...", "content": "..."}]
    # liefern. Wir unterstützen beides robust.
    if isinstance(history, list) and history and _is_message_dict(history[0]):
        for msg in cast(list[Mapping[str, Any]], history):
            role = str(msg.get("role", "")).strip()
            content = str(msg.get("content", ""))
            if role in {"user", "assistant"} and content:
                converted.append({"role": cast(Any, role), "content": content})
        return converted

    if isinstance(history, Iterable):
        for item in history:
            if not (isinstance(item, tuple) and len(item) == 2):
                continue
            user_msg, assistant_msg = item
            if isinstance(user_msg, str) and user_msg:
                converted.append({"role": "user", "content": user_msg})
            if isinstance(assistant_msg, str) and assistant_msg:
                converted.append({"role": "assistant", "content": assistant_msg})
    return converted


async def gradio_chat(message: str, history: object) -> AsyncIterator[str]:
    converted = _normalize_history(history)
    try:
        async for token in stream_response(message, converted):
            yield token
    except Exception as e:
        # Gradio zeigt Exceptions sonst als langen Traceback im UI/Terminal.
        yield f"Fehler beim Modell-Aufruf: {e}"


with gr.Blocks() as demo:
    gr.Markdown("## Stefan Schneider-AI Chatbot")
    gr.Markdown("Ein minimalistischer Chatbot mit Pydantic AI (OpenAI) und gestreamter Ausgabe.")
    gr.ChatInterface(
        fn=gradio_chat,
        textbox=gr.Textbox(placeholder="Schreib deine Nachricht…", autofocus=True),
    )


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())

