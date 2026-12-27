from collections import OrderedDict
from urllib.parse import urlsplit

import httpx


class Compatible:
    """Chat Completions with explicit server-side destination and model."""

    key_name = "MCP_OPENAI_KEY"

    def __init__(self, url, model, local=False):
        u = urlsplit(url)
        if (
            u.scheme not in {"http", "https"}
            or not u.hostname
            or u.username is not None
            or u.query
            or u.fragment
            or not model
            or (
                (local or u.scheme == "http")
                and u.hostname not in {"127.0.0.1", "::1", "localhost"}
            )
        ):
            raise ValueError(
                "Configure a model and an HTTPS base URL, or loopback for local mode"
            )
        self.url = url.rstrip("/") + "/chat/completions"
        self.model = model
        self.local = local
        self.description = f"Chat Completions ({model})"
        self.history = OrderedDict()

    async def ask(self, key, prompt, session):
        messages = [*self.history.get(session, []), {"role": "user", "content": prompt}]
        headers = {} if self.local else {"Authorization": "Bearer " + key}
        async with httpx.AsyncClient(timeout=75, trust_env=False) as client:
            r = await client.post(
                self.url,
                headers=headers,
                json={"model": self.model, "messages": messages, "stream": False},
            )
            r.raise_for_status()
        try:
            body = r.json()
            text = body["choices"][0]["message"]["content"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError
            stats = body.get("usage") or {}
            usage = {
                dst: stats[src]
                for src, dst in [
                    ("prompt_tokens", "InputTokens"),
                    ("completion_tokens", "OutputTokens"),
                    ("total_tokens", "TotalTokens"),
                ]
                if isinstance(stats.get(src), int)
            }
        except (ValueError, TypeError, KeyError, IndexError, AttributeError):
            raise ValueError("Invalid or empty Chat Completions response") from None
        messages.append({"role": "assistant", "content": text})
        messages = messages[-12:]
        while sum(len(m["content"]) for m in messages) > 64000:
            messages = messages[2:]
        self.history[session] = messages
        self.history.move_to_end(session)
        if len(self.history) > 64:
            self.history.popitem(last=False)
        return {"text": text, "usage": usage}
