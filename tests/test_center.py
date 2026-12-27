import json
import unittest
from unittest.mock import patch
from uuid import UUID

import center
from mcp_center.providers.adp import parse_sse


async def stream(s):
    for line in s.splitlines():
        yield line


class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_final(self):
        response = {
            "Messages": [{"Contents": [{"Type": "text", "Text": "xin chào"}]}],
            "StatInfo": {"TotalTokens": 3},
        }
        s = (
            "event: text.delta\ndata: {}\n\nevent: response.completed\ndata: "
            + json.dumps({"Response": response})
            + "\n\n"
        )
        self.assertEqual(
            await parse_sse(stream(s)),
            {"text": "xin chào", "usage": {"TotalTokens": 3}},
        )

    async def test_bad_stream(self):
        for event in ("response.failed", "error", "text.delta", "response.completed"):
            with self.assertRaises(ValueError):
                await parse_sse(stream(f"event: {event}\ndata: {{}}\n\n"))

    async def test_reject(self):
        with patch.object(center, "secret", return_value=""):
            for name, prompt in [
                ("unknown", "x"),
                ("tencent-adp", " "),
                ("tencent-adp", "x"),
            ]:
                with self.assertRaises(ValueError):
                    await center.ask(name, prompt)

    async def test_routing(self):
        class Fake:
            key_name = "FAKE_KEY"
            description = "test"

            async def ask(self, key, prompt, session):
                return {"text": prompt, "usage": {}}

        with (
            patch.dict(center.providers, {"fake": Fake()}),
            patch.object(center, "secret", return_value="hidden"),
        ):
            a = await center.ask("fake", "one")
            b = await center.ask("fake", "two", UUID(a["conversation_id"]))
            self.assertEqual(a["conversation_id"], b["conversation_id"])
            self.assertNotIn("hidden", str(center.list_providers()))
            self.assertEqual(b["text"], "two")
