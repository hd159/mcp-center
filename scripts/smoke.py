import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    config = StdioServerParameters(
        command=sys.executable,
        env={"ADP_APP_KEY": os.environ["ADP_APP_KEY"]}
        if "--live" in sys.argv and "ADP_APP_KEY" in os.environ
        else None,
        args=["-Es", str(Path(__file__).resolve().parents[1] / "center.py")],
    )
    async with (
        stdio_client(config) as (reader, writer),
        ClientSession(reader, writer) as client,
    ):
        await client.initialize()
        names = {t.name for t in (await client.list_tools()).tools}
        assert {"ask", "list_providers"} <= names
        print(sorted(names))
        if "--live" in sys.argv:
            r = await client.call_tool(
                "ask", {"provider": "tencent-adp", "prompt": "Reply only OK"}
            )
            if r.isError:
                raise RuntimeError(r.content[0].text)
            result = json.loads(r.content[0].text)
            print(result["text"], result["usage"])
            assert result["text"].strip() == "OK"


if __name__ == "__main__":
    asyncio.run(main())
