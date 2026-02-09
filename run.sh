#!/bin/bash
# Start the My Local LLM app. Keep this Terminal window open while using the site.
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
  echo "No venv found. Run first: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
  exit 1
fi

source venv/bin/activate

# Quick check: if Ollama isn't running or model isn't loaded, first request will timeout
if ! curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 http://127.0.0.1:11434/api/tags 2>/dev/null | grep -q 200; then
  echo "  ⚠ Ollama may not be running. Start it first: brew services start ollama"
  echo "  Then load the model once: ollama run llama3.2  (type 'hi', wait for reply, then Ctrl+C)"
  echo ""
fi

echo "Starting server..."
echo "  → Open in browser: http://127.0.0.1:8000"
echo "  → Keep this window open. Press Ctrl+C to stop."
echo ""
exec uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
