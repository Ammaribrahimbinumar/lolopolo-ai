# Lolopolo AI

Experimental multilingual AI research project. The repository contains the early model prototype and a static web command center.

## Web command center
The GitHub Pages frontend lives in docs/ and provides Overview, Father AI chat, LOLONET colony, Knowledge Observatory, and backend connection settings.

## Deployment
In repository Settings → Pages → Build and deployment, select GitHub Actions. The workflow deploys docs/ after changes to main.

Expected URL: https://ammaribrahimbinumar.github.io/lolopolo-ai/

## Backend
GitHub Pages hosts only the static frontend; it does not run the model or agent colony. Configure a separately hosted HTTPS backend in Connection settings.

API contract: GET /health; POST /api/chat with {"message":"..."} returning {"reply":"..."}. Configure backend CORS for the Pages origin. Never place private API keys in the frontend.
