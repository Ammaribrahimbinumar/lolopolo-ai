# Lolopolo AI backend — V0.2 foundation

This runnable service provides Father AI inference through a locally hosted Ollama model, bounded dynamic specialist agents, a three-perspective debate endpoint, and a SQLite knowledge store with provenance metadata.

## Honest capability boundary

The tiny V0.1 Transformer is a research prototype, not a capable conversational foundation model. This backend therefore uses an explicitly configured Ollama model for useful inference. It does not pretend the V0.1 model is already intelligent, and it does not fabricate replies when inference is offline. Specialist agents currently share the configured model and differ by role instructions; they are not separate trained neural networks.

## Run on Windows PowerShell

From the repository root:

~~~powershell
py -3.11 -m venv .venv-backend
.\\.venv-backend\\Scripts\\Activate.ps1
pip install -r backend\\requirements.txt
$env:LOLOPOLO_MODEL = "qwen2.5:3b"
$env:LOLOPOLO_CORS_ORIGINS = "https://ammaribrahimbinumar.github.io,http://localhost:3000"
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
~~~

Install Ollama separately, start it, then pull the selected model:

~~~powershell
ollama pull qwen2.5:3b
~~~

If the model is too large for the machine, select a smaller Ollama model and set LOLOPOLO_MODEL to its exact installed name. Keep model files and the SQLite database on the L: drive where possible. Use a separate backend environment initially so the existing V0.1 environment remains intact.

## API

- GET /health — service, model reachability and installed-model status.
- POST /api/chat — JSON with message and optional language.
- GET /api/agents — current in-memory agent registry.
- POST /api/agents — create researcher, critic, verifier, planner or translator.
- DELETE /api/agents/{id} — retire an agent.
- POST /api/colony/debate — researcher, critic and verifier perspectives concurrently.
- GET and POST /api/knowledge — provenance-aware SQLite records.
- GET /docs — interactive OpenAPI docs.

Knowledge records default to unverified. Confidence is metadata, not proof. Debate outputs are perspectives, not validated truth. No model weights are modified by this service.

## Configuration

- LOLOPOLO_OLLAMA_URL (default http://127.0.0.1:11434)
- LOLOPOLO_MODEL (default qwen2.5:3b)
- LOLOPOLO_TIMEOUT (default 90 seconds)
- LOLOPOLO_DB (default data/lolopolo.sqlite3)
- LOLOPOLO_CORS_ORIGINS (comma-separated exact origins)

Never put provider secrets in the static GitHub Pages frontend. For remote deployment, use HTTPS, authentication, request limits and server-side secrets. Do not expose an unauthenticated Ollama service to the public internet.

## Tests

~~~powershell
$env:PYTHONPATH = "backend"
pytest backend\\tests -q
~~~
