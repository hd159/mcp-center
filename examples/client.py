"""Standalone MCP client example for a trusted application backend."""

import argparse
import asyncio
import json
import os
import sys

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def token():
    value = os.getenv("MCP_CENTER_TOKEN")
    if not value and sys.platform == "win32":
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            value = winreg.QueryValueEx(h, "MCP_CENTER_TOKEN")[0]
    if not value:
        raise RuntimeError("Set MCP_CENTER_TOKEN")
    return value


async def call(tool, arguments, port=8765):
    async with (
        httpx.AsyncClient(
            headers={"Authorization": "Bearer " + token()}, trust_env=False, timeout=110
        ) as http,
        streamable_http_client(f"http://127.0.0.1:{port}/mcp", http_client=http) as (
            reader,
            writer,
            _,
        ),
        ClientSession(reader, writer) as client,
    ):
        await client.initialize()
        result = await client.call_tool(tool, arguments)
        if result.isError:
            raise RuntimeError(result.content[0].text)
        return json.loads(result.content[0].text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--provider")
    parser.add_argument("--prompt")
    parser.add_argument("--conversation-id")
    args = parser.parse_args()
    if bool(args.provider) != bool(args.prompt):
        parser.error("Use --provider and --prompt together")
    params = (
        {
            "provider": args.provider,
            "prompt": args.prompt,
            "conversation_id": args.conversation_id,
        }
        if args.provider
        else {}
    )
    print(
        json.dumps(
            asyncio.run(call("ask" if params else "list_providers", params, args.port)),
            indent=2,
        )
    )
