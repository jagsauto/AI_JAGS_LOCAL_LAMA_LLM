"""FastAPI app: API + UI for local LLM chat."""
import json
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

from app.llm_client import chat, chat_stream, check_ollama_available
from app.config import OLLAMA_MODEL
from app.fetch_url import fetch_page_text

app = FastAPI(title="My Local LLM", description="Prompt → reply, 100% local.")


class ChatRequest(BaseModel):
    prompt: str
    url: Optional[str] = None  # optional: fetch this page and send its content to the LLM


class ChatResponse(BaseModel):
    prompt: str
    reply: str


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the chat UI."""
    return get_ui_html()


@app.get("/api/health")
async def health():
    """Check if Ollama is available and the model is loaded."""
    ok, message = check_ollama_available()
    return {"ollama_available": ok, "model": OLLAMA_MODEL, "message": message}


async def _build_prompt(prompt: str, url: Optional[str]) -> str:
    """If url is set, fetch page content and prepend it to the prompt."""
    if not (url and url.strip()):
        return prompt.strip()
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        page_text = await fetch_page_text(url)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Could not fetch URL: {e!s}. Check the link or try again.",
        )
    return (
        f"The following is the text content from this web page: {url}\n\n"
        f"---\n{page_text}\n---\n\n"
        f"User request: {prompt.strip()}\n\n"
        "Answer based on the above web page content."
    )


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(body: ChatRequest):
    """Send a prompt to the local LLM and return the reply. Optionally include content from a URL."""
    text = (body.prompt or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    try:
        full_prompt = await _build_prompt(text, body.url)
    except HTTPException:
        raise
    try:
        reply = await chat(full_prompt)
    except Exception as e:
        err = (str(e) or "").strip()
        if not err:
            err = "Connection failed (Ollama not running or timeout)."
        detail = f"LLM unavailable. {err} Start Ollama: brew services start ollama (or ollama serve), then ollama run {OLLAMA_MODEL}"
        raise HTTPException(status_code=503, detail=detail)
    return ChatResponse(prompt=text, reply=reply or "(No response)")


@app.post("/api/chat/stream")
async def api_chat_stream(body: ChatRequest):
    """Stream the reply token-by-token so the UI shows progress instead of hanging on 'Thinking...'."""
    text = (body.prompt or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    async def generate():
        full_prompt = None
        try:
            if body.url and body.url.strip():
                yield json.dumps({"type": "status", "data": "Fetching URL…"}) + "\n"
            full_prompt = await _build_prompt(text, body.url)
            yield json.dumps({"type": "status", "data": "Generating (may take 1–2 min)…"}) + "\n"
            async for chunk in chat_stream(full_prompt):
                yield json.dumps({"type": "token", "data": chunk}) + "\n"
            yield json.dumps({"type": "done"}) + "\n"
        except HTTPException as he:
            yield json.dumps({"type": "error", "data": he.detail}) + "\n"
        except Exception as e:
            yield json.dumps({"type": "error", "data": str(e)}) + "\n"

    return StreamingResponse(generate(), media_type="application/x-ndjson")


def get_ui_html() -> str:
    """Return the chat UI as a single HTML page."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>My Local LLM</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@400;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #0d0f14;
      --surface: #16181e;
      --border: #2a2d36;
      --text: #e6e8ec;
      --muted: #8b8f99;
      --accent: #7dd3fc;
      --accent-dim: #38bdf8;
      --success: #86efac;
      --error: #fca5a5;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Outfit', system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 2rem 1rem;
    }
    h1 {
      font-size: 1.5rem;
      font-weight: 600;
      margin-bottom: 0.5rem;
      letter-spacing: -0.02em;
    }
    .sub {
      font-size: 0.875rem;
      color: var(--muted);
      margin-bottom: 2rem;
    }
    .card {
      width: 100%;
      max-width: 640px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.5rem;
      margin-bottom: 1rem;
    }
    label {
      display: block;
      font-size: 0.8rem;
      color: var(--muted);
      margin-bottom: 0.5rem;
    }
    textarea {
      width: 100%;
      min-height: 100px;
      padding: 0.75rem 1rem;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.9rem;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      color: var(--text);
      resize: vertical;
    }
    textarea::placeholder { color: var(--muted); }
    textarea:focus {
      outline: none;
      border-color: var(--accent);
      box-shadow: 0 0 0 2px rgba(125, 211, 252, 0.15);
    }
    button {
      font-family: inherit;
      font-size: 0.9rem;
      font-weight: 600;
      padding: 0.6rem 1.25rem;
      margin-top: 0.75rem;
      background: var(--accent);
      color: var(--bg);
      border: none;
      border-radius: 8px;
      cursor: pointer;
      transition: background 0.15s, transform 0.1s;
    }
    button:hover { background: var(--accent-dim); }
    button:active { transform: scale(0.98); }
    button:disabled {
      opacity: 0.6;
      cursor: not-allowed;
      transform: none;
    }
    #replyBox {
      white-space: pre-wrap;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.875rem;
      line-height: 1.6;
      padding: 1rem;
      background: var(--bg);
      border-radius: 8px;
      border: 1px solid var(--border);
      min-height: 80px;
    }
    #replyBox.empty { color: var(--muted); }
    #replyBox.error { color: var(--error); border-color: var(--error); }
    #status {
      font-size: 0.8rem;
      color: var(--muted);
      margin-top: 0.5rem;
    }
    #status.ok { color: var(--success); }
  </style>
</head>
<body>
  <h1>My Local LLM</h1>
  <p class="sub">Prompt → reply. Everything runs on your machine.</p>
  <div class="card">
    <label for="url">Web page URL (optional)</label>
    <input type="url" id="url" placeholder="https://example.com/page" style="width:100%; padding:0.6rem 1rem; font-size:0.9rem; background:var(--bg); border:1px solid var(--border); border-radius:8px; color:var(--text); margin-bottom:0.75rem;">
    <label for="prompt">Your prompt</label>
    <textarea id="prompt" placeholder="e.g. Summarize this in 5 lines / Explain the main points..."></textarea>
    <button type="button" id="sendBtn">Send</button>
    <p id="status"></p>
  </div>
  <div class="card">
    <label for="replyBox">Reply</label>
    <div id="replyBox" class="empty">Reply will appear here.</div>
  </div>
  <script>
    const promptEl = document.getElementById('prompt');
    const sendBtn = document.getElementById('sendBtn');
    const replyBox = document.getElementById('replyBox');
    const statusEl = document.getElementById('status');

    async function checkHealth() {
      try {
        const r = await fetch('/api/health');
        const d = await r.json();
        if (d.ollama_available) {
          statusEl.textContent = 'Ready (model: ' + d.model + ')';
          statusEl.className = 'ok';
        } else {
          statusEl.textContent = d.message || ('Ollama not ready. Run: ollama run ' + (d.model || 'llama3.2'));
          statusEl.className = '';
        }
      } catch (e) {
        statusEl.textContent = 'Cannot reach server.';
      }
    }
    checkHealth();

    const urlEl = document.getElementById('url');
    sendBtn.addEventListener('click', async () => {
      const text = promptEl.value.trim();
      if (!text) return;
      const url = urlEl.value.trim() || null;
      sendBtn.disabled = true;
      replyBox.textContent = url ? 'Fetching URL, then thinking…' : 'Thinking…';
      replyBox.classList.remove('empty', 'error');
      try {
        const r = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt: text, url: url })
        });
        const contentType = r.headers.get('content-type') || '';
        let errMsg = r.statusText;
        if (!r.ok) {
          if (contentType.includes('application/json')) {
            const d = await r.json().catch(() => ({}));
            errMsg = (d.detail || errMsg);
            if (Array.isArray(d.detail)) errMsg = d.detail.map(x => x.msg || x).join(' ');
          } else {
            errMsg = (await r.text().catch(() => '')) || errMsg;
          }
          throw new Error(errMsg);
        }
        const data = await r.json().catch(() => null);
        if (!data) throw new Error('Invalid response from server');
        replyBox.textContent = data.reply || '(No response)';
        replyBox.classList.remove('empty');
      } catch (e) {
        replyBox.textContent = 'Error: ' + (e.message || String(e));
        replyBox.classList.add('error');
      }
      sendBtn.disabled = false;
    });
  </script>
</body>
</html>"""
