import asyncio
import json
import os
import secrets
import socket
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from mcp_center.providers.compatible import Compatible
from mcp_center.web_transport import LocalBearer


class MockAPI(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if (
            self.path != "/v1/chat/completions"
            or self.headers.get("Authorization") != "Bearer fixture"
            or body["model"] != "fixture"
        ):
            self.send_error(400)
            return
        data = json.dumps(
            {
                "choices": [{"message": {"content": str(len(body["messages"]))}}],
                "usage": {"total_tokens": 8},
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


async def check(url, token, live=False):
    async with httpx.AsyncClient(trust_env=False, timeout=90) as http:
        assert (await http.post(url)).status_code == 401
        assert (
            await http.post(url, headers={"Authorization": "Bearer bad"})
        ).status_code == 401
        http.headers["Authorization"] = "Bearer " + token
        assert (
            await http.post(url, headers={"Origin": "https://example.org"})
        ).status_code == 403
        async with (
            streamable_http_client(url, http_client=http) as (reader, writer, _),
            ClientSession(reader, writer) as client,
        ):
            await client.initialize()
            assert {"ask", "list_providers"} <= {
                t.name for t in (await client.list_tools()).tools
            }

            async def tool(name, **args):
                result = await client.call_tool(name, args)
                if result.isError:
                    raise RuntimeError(result.content[0].text)
                return json.loads(result.content[0].text)

            providers = await tool("list_providers")
            if live:
                assert providers["tencent-adp"]["configured"]
                result = await tool(
                    "ask", provider="tencent-adp", prompt="Reply only OK"
                )
                print(result["text"], result["usage"])
                assert result["text"].strip() == "OK"
            else:
                assert providers["openai-compatible"]["configured"]
                first = await tool("ask", provider="openai-compatible", prompt="one")
                second = await tool(
                    "ask",
                    provider="openai-compatible",
                    prompt="two",
                    conversation_id=first["conversation_id"],
                )
                assert first["text"] == "1" and second["text"] == "3"
                assert second["usage"]["TotalTokens"] == 8
    print("HTTP MCP, bearer, origin, discovery and calls OK")


class HTTPTests(unittest.TestCase):
    def test_config(self):
        with self.assertRaises(ValueError):
            LocalBearer(None, "")
        for url, local in [
            ("http://example.com", False),
            ("https://example.com", True),
            ("https://user@example.com", False),
        ]:
            with self.assertRaises(ValueError):
                Compatible(url, "test", local)

    def test_http(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), MockAPI) as backend:
            threading.Thread(target=backend.serve_forever, daemon=True).start()
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            token = secrets.token_urlsafe(32)
            env = dict(
                os.environ,
                MCP_CENTER_TOKEN=token,
                MCP_OPENAI_KEY="fixture",
                MCP_OPENAI_MODEL="fixture",
                MCP_OPENAI_LOCAL="0",
                MCP_OPENAI_BASE_URL=f"http://127.0.0.1:{backend.server_port}/v1",
            )
            proc = subprocess.Popen(
                [
                    sys.executable,
                    "-Es",
                    str(Path(__file__).resolve().parents[1] / "center.py"),
                    "--http",
                    "--port",
                    str(port),
                ],
                env=env,
            )
            try:
                for _ in range(200):
                    if proc.poll() is not None:
                        self.fail("HTTP service exited")
                    try:
                        socket.create_connection(
                            ("127.0.0.1", port), timeout=0.1
                        ).close()
                        break
                    except OSError:
                        time.sleep(0.05)
                        continue
                asyncio.run(check(f"http://127.0.0.1:{port}/mcp", token))
            finally:
                backend.shutdown()
                proc.terminate()
                proc.wait(timeout=10)
