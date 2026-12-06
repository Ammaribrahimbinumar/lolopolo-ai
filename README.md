# Lolopolo AI

Experimental multilingual AI research project combining a small from-scratch Transformer prototype with a growing AI runtime and web command center.

## Web command center
The GitHub Pages frontend lives in docs/ and provides Overview, Father AI chat, LOLONET colony, Knowledge Observatory, and backend connection settings.

Expected URL: https://ammaribrahimbinumar.github.io/lolopolo-ai/

## V0.1 model prototype
The original small decoder-only Transformer and smoke test are preserved in model/ and training/. It is an educational/research baseline, not yet a capable general-purpose language model.

## V0.2 backend foundation
The backend in backend/ adds:
- Father AI chat through a configured local Ollama model.
- Bounded dynamic specialist-agent creation and retirement.
- A researcher/critic/verifier multi-perspective debate endpoint.
- SQLite knowledge records with source, confidence, status and metadata.
- FastAPI OpenAPI documentation and automated tests.

See backend/README.md for Windows setup and API usage. Specialist agents currently share one inference model; they are role-conditioned workers, not separately trained neural networks.

## Deployment and security
GitHub Pages hosts only the static frontend; it does not run the model or agent colony. Run or deploy the backend separately, configure the frontend's backend URL, and allow the exact Pages origin through CORS. Use HTTPS and server-side secrets for remote deployments. Never expose an unauthenticated local model server to the public internet or put private API keys in the static frontend.

The V0.2 implementation is being developed on the v0.2-runtime-foundation branch and proposed in a pull request before merging to main.
