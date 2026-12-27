import base64
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
name = "local.mcp_center.studio"


def extension_id():
    key = json.loads((root / "extension/manifest.json").read_text())["key"]
    raw = hashlib.sha256(base64.b64decode(key)).hexdigest()[:32]
    return "".join(chr(97 + int(c, 16)) for c in raw)


if __name__ == "__main__":
    import winreg

    folder = root / ".native"
    folder.mkdir(exist_ok=True)
    path = folder / "host.json"
    script = folder / "host.cmd"
    reg = "Software\\Google\\Chrome\\NativeMessagingHosts\\" + name
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg) as h:
        try:
            existing = winreg.QueryValue(h, None)
        except FileNotFoundError:
            existing = None
        if existing and existing != str(path):
            raise SystemExit("Existing host registered elsewhere")
        if "--remove" in sys.argv:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, reg)
            raise SystemExit(0)
        script.write_bytes(
            f'@echo off\r\n"{sys.executable}" -I "{root / "bridge.py"}"\r\n'.encode()
        )
        path.write_text(
            json.dumps(
                {
                    "name": name,
                    "description": "MCP Center Studio",
                    "path": str(script),
                    "type": "stdio",
                    "allowed_origins": ["chrome-extension://" + extension_id() + "/"],
                }
            )
        )
        winreg.SetValueEx(h, "", 0, winreg.REG_SZ, str(path))
    print(extension_id())
