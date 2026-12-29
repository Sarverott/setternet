"""An AI bridge to an OpenAI-compatible endpoint (OpenSpec change add-ai-bridge).

Draft 3 routes the lab's AI through LiteLLM (to the company's models) on the services VM;
Ollama runs local models on the host. Both speak the OpenAI API, so one small client does.

The rules, and why:

- **Allowed hosts only** (`LAB_AI_ALLOWED_HOSTS`), and the host's addresses are resolved and
  checked: never link-local or cloud metadata (SSRF). Residual risk, said plainly: the name
  is resolved again by the HTTP client, so a DNS server that answers differently the second
  time (rebinding) is not stopped here; the allowed hosts are the loopback and the lab's own
  names, whose DNS is the lab's gateway.
- **No redirects** followed, **no proxy** taken from the environment (`trust_env=False`).
- **The key** (`secrets/ai.key`, optional) is sent only after the URL passed the checks.
- **Bounded**: timeouts, and an answer larger than the cap is an error.
- **The answer is data**: printed as text with terminal escape sequences taken out, never run.

httpx is the `ai` extra, imported inside the functions that need it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import config, guard

KEY_FILE = Path("secrets/ai.key")
DEFAULT_BASE = "http://127.0.0.1:11434/v1"
DEFAULT_HOSTS = "127.0.0.1,localhost,*.lab.internal"
CAP = 4 * 1024 * 1024
# CSI and OSC sequences, and every other control character but newline and tab
_ESCAPES = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)?|[\x00-\x08\x0b-\x1f\x7f\x9b]")


class Settings:
    def __init__(self, root: Path):
        self.base = config.get(root, "LAB_AI_BASE_URL", DEFAULT_BASE).rstrip("/")
        self.hosts = [h for h in config.get(root, "LAB_AI_ALLOWED_HOSTS", DEFAULT_HOSTS).split(",") if h.strip()]
        self.model = config.get(root, "LAB_AI_MODEL", "")
        key = root / KEY_FILE
        self.key = key.read_text(encoding="utf-8").strip() if key.is_file() else ""


def printable(text: str) -> str:
    """A model's answer, safe for a terminal: escape sequences and control characters out."""
    return _ESCAPES.sub("", text)


def _client(transport=None):
    import httpx

    return httpx.Client(
        follow_redirects=False,
        trust_env=False,
        timeout=httpx.Timeout(120.0, connect=5.0),
        transport=transport,
        headers={"User-Agent": "seiaic-techlab"},
    )


def _request(settings: Settings, method: str, path: str, body: dict | None = None, transport=None, resolve=guard._resolve) -> dict:
    url = guard.url(f"{settings.base}{path}", settings.hosts, resolve=resolve)
    headers = {"Accept": "application/json"}
    if settings.key:
        headers["Authorization"] = f"Bearer {settings.key}"
    with _client(transport) as client:
        with client.stream(method, url, headers=headers, json=body) as answer:
            if answer.is_redirect:
                raise guard.Refused(f"{url}: answered with a redirect ({answer.status_code}); redirects are not followed")
            data = bytearray()
            for chunk in answer.iter_bytes():
                data += chunk
                if len(data) > CAP:
                    raise guard.Refused(f"{url}: the answer is larger than {CAP} bytes")
            if answer.status_code >= 400:
                raise guard.Refused(f"{url}: HTTP {answer.status_code}: {printable(data[:300].decode(errors='replace'))}")
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        raise guard.Refused(f"{url}: the answer is not JSON") from None


def models(settings: Settings, transport=None, resolve=guard._resolve) -> list[str]:
    answer = _request(settings, "GET", "/models", transport=transport, resolve=resolve)
    # Ollama answers {"data": null} when it has no model
    items = answer.get("data") if isinstance(answer, dict) else None
    return sorted(str(m.get("id", "")) for m in (items or []) if isinstance(m, dict))


def chat(settings: Settings, prompt: str, model: str = "", system: str = "", transport=None, resolve=guard._resolve) -> str:
    model = model or settings.model
    if not model:
        raise guard.Refused("no model: --model, or LAB_AI_MODEL (seiaic-techlab ai models lists them)")
    guard.bounded(prompt, 200_000, "prompt")
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    answer = _request(settings, "POST", "/chat/completions", {"model": model, "messages": messages, "stream": False}, transport, resolve)
    try:
        return printable(str(answer["choices"][0]["message"]["content"]))
    except (KeyError, IndexError, TypeError):
        raise guard.Refused("the answer has no choices[0].message.content") from None
