"""Ollama adapter. Unavailable inference raises a clear error, never a fake reply."""
import httpx
from .config import settings

class ModelUnavailable(RuntimeError):
    pass

class OllamaClient:
    def __init__(self):
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.ollama_model

    async def health(self):
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                payload = response.json()
            models = [item.get("name", "") for item in payload.get("models", [])]
            return {"reachable": True, "provider": "ollama", "configured_model": self.model,
                    "model_available": any(n == self.model or n.startswith(self.model + ":") for n in models),
                    "installed_models": models}
        except (httpx.HTTPError, ValueError) as exc:
            return {"reachable": False, "provider": "ollama", "configured_model": self.model,
                    "model_available": False, "error": str(exc)}

    async def chat(self, messages, temperature=0.4):
        try:
            async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
                response = await client.post(f"{self.base_url}/api/chat", json={
                    "model": self.model, "messages": messages, "stream": False,
                    "options": {"temperature": temperature}})
                response.raise_for_status()
                data = response.json()
            answer = data.get("message", {}).get("content", "").strip()
            if not answer:
                raise ModelUnavailable("The model returned an empty response.")
            return answer
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise ModelUnavailable(f"Could not obtain inference from Ollama at {self.base_url} using '{self.model}': {exc}") from exc

ollama = OllamaClient()
