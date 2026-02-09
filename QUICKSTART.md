# Quick start – My Local LLM

Simple steps and commands for a new user. Everything runs on your machine.

---

## 1. Install Ollama (one time)

**macOS with Homebrew:**
```bash
brew install ollama
```

**Or download:** https://ollama.com

---

## 2. Start Ollama and load the model (one time per session)

Start the Ollama service:
```bash
brew services start ollama
```

Load the model (first time this downloads it):
```bash
ollama pull llama3.2:1b
```

Optional: warm up the model so the first reply is fast:
```bash
ollama run llama3.2:1b
```
Type `hi`, wait for the reply, then press **Ctrl+C**.

---

## 3. Set up the app (one time)

From the project folder:
```bash
cd MY_LLM
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install beautifulsoup4
```

*(On Windows use `venv\Scripts\activate`.)*

---

## 4. Run the app

```bash
cd MY_LLM
./run.sh
```

Keep that terminal open. In your browser open: **http://127.0.0.1:8000**

---

## 5. Use the web UI

1. Open **http://127.0.0.1:8000**
2. Type your question in **Your prompt** (e.g. *What is a dog?*)
3. (Optional) Paste a web page URL in **Web page URL** if you want the LLM to read that page
4. Click **Send**
5. Wait for the reply (may take 1–2 minutes on some machines)

---

## 6. Use the API from the command line (curl)

**Simple prompt (no URL):**
```bash
curl -s http://127.0.0.1:8000/api/chat -X POST -H "Content-Type: application/json" -d '{"prompt":"What is a dog?"}'
```

**Prompt with a web page URL:**
```bash
curl -s http://127.0.0.1:8000/api/chat -X POST -H "Content-Type: application/json" -d '{"prompt":"Summarize in 3 lines","url":"https://example.com"}'
```

**Talk to Ollama directly (same model as the app):**
```bash
curl -s http://127.0.0.1:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"What is a dog?","stream":false}'
```

The reply is in the JSON: look for the `"response"` field.

---

## Summary

| Step | Command |
|------|---------|
| Start Ollama | `brew services start ollama` |
| Pull model | `ollama pull llama3.2:1b` |
| Run app | `cd MY_LLM && ./run.sh` |
| Open UI | http://127.0.0.1:8000 |
| Example curl | `curl -s http://127.0.0.1:8000/api/chat -X POST -H "Content-Type: application/json" -d '{"prompt":"What is a dog?"}'` |

For more help (errors, timeouts), see **README.md**.
