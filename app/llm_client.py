"""Client for local Ollama API."""
import json
from typing import AsyncGenerator, Tuple
import httpx
from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT

# Fail fast if Ollama is not reachable (e.g. not running)
OLLAMA_CONNECT_TIMEOUT = 10.0


async def chat(prompt: str, stream: bool = False) -> str:
    """
    Send prompt to local Ollama and return the reply.
    Raises httpx.HTTPError if Ollama is unreachable or model missing.
    """
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": stream,
    }
    timeout = httpx.Timeout(OLLAMA_TIMEOUT, connect=OLLAMA_CONNECT_TIMEOUT)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
        return data.get("response", "").strip()
    except httpx.ConnectError as e:
        raise RuntimeError(
            "Cannot connect to Ollama at " + OLLAMA_BASE_URL + ". Is it running? Run: brew services start ollama"
        ) from e
    except httpx.TimeoutException as e:
        raise RuntimeError(
            "Ollama took too long to respond (timeout). Try again or check Ollama is running."
        ) from e


async def chat_stream(prompt: str) -> AsyncGenerator[str, None]:
    """Stream reply tokens from Ollama. Yields each token as it arrives."""
    api_url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": True}
    timeout = httpx.Timeout(OLLAMA_TIMEOUT, connect=OLLAMA_CONNECT_TIMEOUT)
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", api_url, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    chunk = data.get("response", "")
                    if chunk:
                        yield chunk
                    if data.get("done"):
                        break
                except json.JSONDecodeError:
                    continue


def check_ollama_available() -> Tuple[bool, str]:
    """
    Return (True, "") if Ollama is reachable and the configured model exists.
    Return (False, "error message") otherwise (e.g. connection refused).
    """
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.get(f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags")
            if r.status_code != 200:
                return False, f"Ollama returned status {r.status_code}"
            models = [m.get("name") for m in r.json().get("models", [])]
            if OLLAMA_MODEL in models or any(
                m.startswith(OLLAMA_MODEL.split(":")[0]) for m in models
            ):
                return True, ""
            return False, f"No model named '{OLLAMA_MODEL}'. Run: ollama pull {OLLAMA_MODEL}"
    except httpx.ConnectError as e:
        return False, (
            f"Connection failed to {OLLAMA_BASE_URL}. "
            "Start Ollama first: open the Ollama app or run 'ollama serve' in a terminal, then 'ollama run llama3.2'."
        )
    except Exception as e:
        return False, str(e) or "Cannot reach Ollama"
