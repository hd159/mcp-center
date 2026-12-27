import asyncio
import json
import struct
import subprocess
import winreg
from pathlib import Path

from examples.client import call
from scripts.install_chrome import extension_id, name


def native(op, **kwargs):
    path = winreg.QueryValue(
        winreg.HKEY_CURRENT_USER,
        "Software\\Google\\Chrome\\NativeMessagingHosts\\" + name,
    )
    config = json.loads(Path(path).read_text())
    assert config["allowed_origins"] == ["chrome-extension://" + extension_id() + "/"]
    data = json.dumps({"op": op, **kwargs}).encode()
    r = subprocess.run(
        [config["path"], config["allowed_origins"][0]],
        input=struct.pack("<I", len(data)) + data,
        capture_output=True,
        check=True,
        timeout=8,
    )
    assert struct.unpack("<I", r.stdout[:4])[0] == len(r.stdout) - 4
    return json.loads(r.stdout[4:])


async def main():
    for target in ("flow", "gemini"):
        result = await call(
            "browser_prepare", {"target": target, "prompt": "Xin chào!"}
        )
        uid = result["id"]
        try:
            assert any(j["id"] == uid for j in native("list")["jobs"])
            assert native("get", id=uid)["prompt"] == "Xin chào!"
            native("inserted", id=uid)
            native("share", id=uid, text="Phản hồi thử")
            assert (await call("browser_result", {"job_id": uid}))[
                "reply"
            ] == "Phản hồi thử"
        finally:
            native("delete", id=uid)
        assert (await call("browser_result", {"job_id": uid}))["state"] == "missing"
        print(target, "MCP HTTP + native host round trip OK")


if __name__ == "__main__":
    asyncio.run(main())
