"""YouTube Video RAG Chatbot Application."""

import os

from dotenv import load_dotenv

load_dotenv()


def ensure_local_no_proxy() -> None:
    """Ensure local Ollama hosts bypass HTTP/HTTPS proxy environment variables."""
    local_hosts = ("localhost", "127.0.0.1", "::1", "host.docker.internal", "ollama")
    for var in ("NO_PROXY", "no_proxy"):
        existing = os.environ.get(var, "")
        items = [item.strip() for item in existing.split(",") if item.strip()]
        for host in local_hosts:
            if host not in items:
                items.append(host)
        os.environ[var] = ",".join(items)


ensure_local_no_proxy()


