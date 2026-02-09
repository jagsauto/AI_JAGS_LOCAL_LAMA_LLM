# My Local LLM – API & UI

A fully local chat app: type a prompt, get a reply from your own LLM. No cloud, no API keys.

**New user?** See **[QUICKSTART.md](QUICKSTART.md)** for simple steps and example curl commands.

## What you need

1. **Ollama** (runs the LLM on your machine)  
   - Install: https://ollama.com  
   - Then in a terminal: `ollama run llama3.2` (or `llama2`, `mistral`, etc.)  
   - Leave Ollama running in the background.

2. **Python 3.10+**

## Setup

```bash
cd MY_LLM
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

**Option 1 – run script (easiest)**  
```bash
cd MY_LLM
./run.sh
```
Keep that Terminal window **open**. Then open **http://127.0.0.1:8000** in your browser.

**Option 2 – manual**  
```bash
cd MY_LLM
source venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Again, keep the Terminal open and go to **http://127.0.0.1:8000**.

- **UI:** http://127.0.0.1:8000 or http://localhost:8000  
- **API:** http://localhost:8000/docs (Swagger)  
- **Chat endpoint:** `POST /api/chat` with body `{"prompt": "Your question"}`  

Everything runs on your machine; no data is sent elsewhere.

---

## "Connection failed to http://localhost:11434"

That means **Ollama is not running** (or not installed). Fix it:

1. **Install Ollama**  
   - macOS: [ollama.com](https://ollama.com) → download and open the app.  
   - Or: `brew install ollama`

2. **Start Ollama**  
   - Either open the **Ollama** app from Applications, or in a terminal run:
   ```bash
   ollama serve
   ```
   Leave it running.

3. **Pull and run a model** (in another terminal):
   ```bash
   ollama run llama3.2
   ```
   First time this downloads the model. After that, the model is ready.

4. **Restart your MY_LLM app** and reload the page. The UI status should show "Ready".

---

## "Ollama took too long to respond (timeout)" / simple questions hang

Often the **model isn’t loaded yet**. The first request can time out while Ollama loads the model from disk. Fix it:

1. **Pre-load the model** (do this once after starting Ollama):
   ```bash
   ollama run llama3.2
   ```
   Type something like `hi` and wait for a reply. Then press **Ctrl+C** to exit. The model stays in memory.

2. **Keep Ollama running** (if you use the app):
   ```bash
   brew services start ollama
   ```
   Or leave a terminal open with `ollama serve`.

3. Use **http://127.0.0.1:8000** again; even “what is dog?” should answer in a few seconds once the model is loaded.

---

## "This site can't be reached" / ERR_CONNECTION_TIMED_OUT

The app is a **server**. It must be **running** in a Terminal before the site will load.

1. **Start the server** (and leave that Terminal window open):
   ```bash
   cd /path/to/MY_LLM
   ./run.sh
   ```
   Or: `source venv/bin/activate && uvicorn app.main:app --reload --port 8000`

2. Wait until you see: `Uvicorn running on http://127.0.0.1:8000` (or similar).

3. **Then** open in your browser: **http://127.0.0.1:8000**

4. If you close the Terminal or press Ctrl+C, the server stops and the site will time out again. Start it again with step 1.
