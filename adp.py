import json
from uuid import uuid4

import httpx


async def parse_sse(lines):
    event = ""
    data = []
    size = 0
    async for line in lines:
        size += len(line) + 1
        if size > 8_000_000:
            raise ValueError("ADP response too large")
        if line.startswith("event:"):
            event = line[6:].strip()
        elif line.startswith("data:"):
            data.append(line[5:].lstrip())
        elif not line:
            if event in {
                "error",
                "response.failed",
                "response.error",
                "response.cancelled",
            }:
                raise ValueError("ADP rejected request. Check app status and credits.")
            if event == "response.completed":
                try:
                    r = json.loads("\n".join(data))["Response"]
                    text = "\n".join(
                        c["Text"]
                        for m in r["Messages"]
                        for c in m["Contents"]
                        if c.get("Type") == "text" and c.get("Text")
                    )
                    stats = r.get("StatInfo") or {}
                    usage = {
                        k: stats[k]
                        for k in ("InputTokens", "OutputTokens", "TotalTokens")
                        if k in stats
                    }
                except (KeyError, TypeError, ValueError, AttributeError):
                    raise ValueError("Invalid ADP completion") from None
                if not text.strip() or r.get("Status") in {
                    "failed",
                    "error",
                    "cancelled",
                }:
                    raise ValueError("ADP returned no successful text answer")
                return {"text": text, "usage": usage}
            data = []
            event = ""
    raise ValueError("ADP stream ended before completion")


class TencentADP:
    key_name = "ADP_APP_KEY"
    description = "Tencent ADP published app, text chat via HTTP SSE"

    async def ask(self, key, prompt, session):
        payload = {
            "AppKey": key,
            "VisitorId": "mcp-" + session,
            "RequestId": str(uuid4()),
            "ConversationId": session,
            "Contents": [{"Type": "text", "Text": prompt}],
            "Stream": "enable",
            "Incremental": True,
            "SearchNetwork": "disable",
        }
        async with (
            httpx.AsyncClient(timeout=75, trust_env=False) as client,
            client.stream(
                "POST", "https://wss.lke.tencentcloud.com/adp/v2/chat", json=payload
            ) as r,
        ):
            r.raise_for_status()
            if "text/event-stream" not in r.headers.get("content-type", ""):
                raise ValueError(
                    "Expected ADP event stream. Check AppKey and publication."
                )
            return await parse_sse(r.aiter_lines())
