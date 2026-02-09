#!/bin/bash
# Start Ollama so your local LLM app can connect. Run this once, then use http://localhost:8000

set -e

if ! command -v ollama &>/dev/null; then
  echo "Ollama not found. Install it with:"
  echo "  brew install ollama"
  echo "Then run this script again."
  exit 1
fi

# Try to start as a background service (no need to keep a terminal open)
if command -v brew &>/dev/null; then
  echo "Starting Ollama in the background (brew services)..."
  brew services start ollama
  echo "Waiting for Ollama to be ready..."
  for i in {1..15}; do
    if curl -s http://127.0.0.1:11434/api/tags &>/dev/null; then
      echo "Ollama is running at http://127.0.0.1:11434"
      echo "Pull a model if needed: ollama run llama3.2"
      exit 0
    fi
    sleep 1
  done
fi

# Fallback: user must run ollama serve in a terminal
echo "Could not start Ollama automatically."
echo ""
echo "Do this manually:"
echo "  1. Open a new Terminal window"
echo "  2. Run:  ollama serve"
echo "  3. Leave that window open"
echo "  4. In another terminal run:  ollama run llama3.2"
echo "  5. Refresh http://localhost:8000"
exit 1
