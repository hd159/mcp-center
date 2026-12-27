import secrets

import uvicorn
from starlette.responses import PlainTextResponse


class LocalBearer:
    def __init__(self, app, token):
        if (
            len(token) < 32
            or not token.isascii()
            or not token.isprintable()
            or " " in token
        ):
            raise ValueError(
                "Set MCP_CENTER_TOKEN to a random ASCII token of at least 32 characters"
            )
        self.app = app
        self.expected = b"Bearer " + token.encode("ascii")

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            if b"origin" in headers:
                return await PlainTextResponse("Browser origins disabled", 403)(
                    scope, receive, send
                )
            if not secrets.compare_digest(
                headers.get(b"authorization", b""), self.expected
            ):
                return await PlainTextResponse(
                    "Unauthorized", 401, headers={"WWW-Authenticate": "Bearer"}
                )(scope, receive, send)
        await self.app(scope, receive, send)


def serve(server, token, port):
    app = LocalBearer(server.streamable_http_app(), token)
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=port,
        proxy_headers=False,
        access_log=False,
        ws="none",
    )
