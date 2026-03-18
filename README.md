# pydantic-ai-gradio-chatbot

Kleine Chatbot-App mit **Pydantic AI** (OpenAI-Backend) und einer **gestreamten Gradio-UI**.

## Voraussetzungen

- Python **3.12** (getestet mit 3.12.10)
- Ein OpenAI API Key in `OPENAI_API_KEY`

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
```

Umgebungsvariablen anlegen:

```bash
cp .env.example .env
```

Dann in `.env` deinen Key setzen:

```bash
OPENAI_API_KEY=...
```

Optional: anderes Modell wählen (Pydantic-AI Model-String):

```bash
MODEL_NAME=openai:gpt-4o-mini
```

## Start

```bash
. .venv/bin/activate
python app.py
```

Danach die lokale URL öffnen, die Gradio ausgibt.

## Projektstruktur

- `agent.py`: Agent-Logik (Pydantic AI), `get_response` und `stream_response`
- `app.py`: Gradio-UI (`ChatInterface`) mit Streaming
- `requirements.txt`: Dependencies
- `.env.example`: Vorlage für Umgebungsvariablen

## Hinweise

- Ohne gesetztes `OPENAI_API_KEY` startet die UI, aber beim ersten Prompt kommt eine verständliche Fehlermeldung.

## Troubleshooting

### `ProxyError: 403 Forbidden` / `Connection error`

Wenn du eine Fehlermeldung wie **`httpx.ProxyError: 403 Forbidden`** siehst, ist sehr wahrscheinlich ein Proxy in deiner Umgebung aktiv (z. B. `HTTPS_PROXY=http://127.0.0.1:63425`), der den OpenAI-Request blockiert.

- **Fix (empfohlen)**: Die App setzt in dem Fall automatisch `NO_PROXY` so, dass `api.openai.com`/`openai.com` am Proxy vorbei gehen.
- **Automatik ausschalten**: setze `BYPASS_PROXY_FOR_OPENAI=0`.
