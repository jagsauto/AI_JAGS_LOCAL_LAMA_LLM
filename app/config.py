"""App configuration."""
import os

# Use 127.0.0.1 to avoid IPv6 localhost issues on some Macs
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
# 5 min default so URL pages (large prompts) have time to complete
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "300.0"))
