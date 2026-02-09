"""Fetch a web page and return plain text for the LLM."""
import re
import httpx

try:
    from bs4 import BeautifulSoup
    _HAS_BS4 = True
except ImportError:
    _HAS_BS4 = False
    BeautifulSoup = None  # type: ignore

# Max chars of page content (smaller = faster response; avoid token overflow)
MAX_PAGE_CHARS = 35_000
FETCH_TIMEOUT = 15.0
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Ollama-LocalLLM/1.0"


async def fetch_page_text(url: str) -> str:
    """
    Fetch URL, parse HTML, return plain text. Raises httpx.HTTPError on failure.
    """
    if not _HAS_BS4:
        raise RuntimeError(
            "URL feature needs beautifulsoup4. Run: pip install beautifulsoup4"
        )
    async with httpx.AsyncClient(timeout=FETCH_TIMEOUT, follow_redirects=True) as client:
        r = await client.get(url, headers={"User-Agent": USER_AGENT})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

    # Remove script/style
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    # Collapse whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text).strip()
    if len(text) > MAX_PAGE_CHARS:
        text = text[:MAX_PAGE_CHARS] + "\n\n[... content truncated ...]"
    return text
