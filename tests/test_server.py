import base64
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from isard_mcp.desktops import desktops, find_desktop


class IsardTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.conf = self.root / "isardvdi-cli"
        self.conf.mkdir(mode=0o700)
        (self.conf / "config").write_text("URL=https://example.invalid\n")
        claims = base64.urlsafe_b64encode(b'{"exp":4102444800}').decode().rstrip("=")
        (self.conf / "token").write_text(f"e30.{claims}.fake")
        self.env = {
            "PATH": f"{self.root}:{os.environ['PATH']}",
            "XDG_CONFIG_HOME": str(self.root),
            "ISARDVDI_KEYRING": "0",
            "ISARDVDI_SSO_HELPER": str(self.root / "sso.py"),
        }
        (self.root / "sso.py").write_text(
            f"from pathlib import Path\nPath({str(self.root / 'login')!r}).touch()"
        )
        curl = self.root / "curl"
        curl.write_text("""#!/bin/bash
[[ "$*" == *"-X GET "* && "${!#}" == https://example.invalid/api/v4/items/desktops ]] || exit 1
cat "$XDG_CONFIG_HOME/response"
""")
        curl.chmod(0o700)
        self.enter_env = patch.dict(os.environ, self.env)
        self.enter_env.start()
        self.addCleanup(self.enter_env.stop)
        self.row = {"id": "desk1", "name": "Lab", "status": "Stopped", "ip": None}
        self.respond([self.row | {"private": "hidden"}])

    def respond(self, rows, status=200):
        (self.root / "response").write_text(json.dumps({"desktops": rows}) + f"\n{status}")

    async def test_stdio(self):
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "isard_mcp.server"], env=self.env
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            self.assertEqual({tool.name for tool in tools}, {"isard_list", "isard_status"})
            self.assertTrue(all(tool.annotations.readOnlyHint for tool in tools))
            result = await client.call_tool("isard_list", {})
            self.assertFalse(result.isError, result.content)
            self.assertEqual(result.structuredContent["result"], [self.row])
            result = await client.call_tool("isard_status", {"desktop_id": "desk1"})
            self.assertEqual(result.structuredContent, self.row)

    def test_exact_id_only(self):
        for value in ["Lab", "desk", "--help", "../"]:
            with self.assertRaises(ValueError):
                find_desktop(value)

    def test_empty_and_malformed(self):
        self.respond([])
        self.assertEqual(desktops(), [])
        self.respond([{"id": "desk1"}])
        with self.assertRaisesRegex(RuntimeError, "Invalid desktop"):
            desktops()

    def test_never_refresh_or_expose_errors(self):
        self.respond(["sensitive"], 401)
        with self.assertRaisesRegex(RuntimeError, "Cannot list") as error:
            desktops()
        self.assertNotIn("sensitive", str(error.exception))
        self.assertTrue((self.conf / "token").exists())
        (self.conf / "token").unlink()
        with self.assertRaises(RuntimeError):
            desktops()
        self.assertFalse((self.root / "login").exists())
