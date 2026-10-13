"""Exercise configuration preservation and MCP protocol behavior without network."""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader("csmap_setup", str(Path(__file__).resolve().parents[1] / "csmap"))
spec = importlib.util.spec_from_loader(loader.name, loader)
setup = importlib.util.module_from_spec(spec)
loader.exec_module(setup)


class ConfigurationTests(unittest.TestCase):
    def test_all_clients_preserve_settings_and_are_idempotent(self):
        with tempfile.TemporaryDirectory(prefix="csmap space ") as tmp:
            root = Path(tmp)
            (root / ".cursor").mkdir()
            (root / ".codex").mkdir()
            original = {"other": "keep", "mcpServers": {"existing": {"command": "keep"}}}
            for path in (root / ".mcp.json", root / ".cursor/mcp.json"):
                path.write_text(json.dumps(original))
            (root / ".codex/config.toml").write_text('# preserve this comment\nmodel = "keep"\n[mcp_servers.other]\ncommand = "keep"\n')
            changes = setup.plan_configs(setup.CLIENTS, "/node path/node", root)
            setup.write_configs(changes)
            self.assertEqual(setup.plan_configs(setup.CLIENTS, "/node path/node", root), [])
            self.assertEqual(len(list(root.rglob("*.csmap-backup-*"))), 3)
            for path in (root / ".mcp.json", root / ".cursor/mcp.json"):
                parsed = json.loads(path.read_text())
                self.assertEqual(parsed["mcpServers"]["existing"], original["mcpServers"]["existing"])
                self.assertEqual(parsed["other"], "keep")
                self.assertIn("csmap space", parsed["mcpServers"][setup.NAME]["args"][0])
            text = (root / ".codex/config.toml").read_text()
            self.assertIn("# preserve this comment", text)
            parsed = tomllib.loads(text)
            self.assertEqual(parsed["model"], "keep")
            self.assertEqual(parsed["mcp_servers"]["other"]["command"], "keep")

    def test_collision_refuses_all_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".cursor").mkdir()
            path = root / ".cursor/mcp.json"
            text = json.dumps({"mcpServers": {setup.NAME: {"url": "https://other.example"}}})
            path.write_text(text)
            with self.assertRaises(ValueError):
                setup.plan_configs(setup.CLIENTS, "/node", root)
            self.assertEqual(path.read_text(), text)
            self.assertFalse((root / ".mcp.json").exists())

    def test_malformed_settings_refused(self):
        for text in ("[]", '{"mcpServers": []}', "{bad json"):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / ".mcp.json").write_text(text)
                with self.assertRaises(ValueError):
                    setup.plan_configs(["claude"], "/node", root)

    def test_concurrent_edit_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            changes = setup.plan_configs(["claude"], "/node", root)
            (root / ".mcp.json").write_text('{"new": true}')
            with self.assertRaises(ValueError):
                setup.write_configs(changes)
            self.assertEqual(json.loads((root / ".mcp.json").read_text()), {"new": True})

    def test_shared_endpoint_and_transport(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "archive.json").write_text(json.dumps({"url": "https://example.org/mcp", "transport": "http-only"}))
            entry = setup.connection("/node", root)
            self.assertEqual(entry["args"][1:], ["https://example.org/mcp", "--transport", "http-only"])
            (root / "archive.json").write_text('{"url": "http://example.org/mcp", "transport": "http-only"}')
            with self.assertRaises(ValueError):
                setup.connection("/node", root)


class ProtocolTests(unittest.TestCase):
    def mock_bridge(self, source, timeout=3):
        return setup.probe(sys.executable, ["-u", "-c", source], timeout)

    def test_initialize_and_paginated_tools(self):
        source = '''
import sys, json
initialized = False
for line in sys.stdin:
    m = json.loads(line)
    if m['method'] == 'initialize':
        result = {'serverInfo': {'name': 'mock'}, 'capabilities': {'tools': {}}}
    elif m['method'] == 'notifications/initialized':
        initialized = True
        continue
    elif m['method'] == 'tools/list':
        assert initialized
        result = {'tools': [{'name': 'second'}]} if m['params'].get('cursor') else {'tools': [{'name': 'first'}], 'nextCursor': 'p2'}
    else:
        raise RuntimeError('Unexpected method')
    print(json.dumps({'jsonrpc': '2.0', 'id': m['id'], 'result': result}), flush=True)
'''
        info, tools = self.mock_bridge(source)
        self.assertEqual(info["name"], "mock")
        self.assertEqual([t["name"] for t in tools], ["first", "second"])

    def test_timeout(self):
        with self.assertRaisesRegex(ValueError, "timed out"):
            self.mock_bridge("import time; time.sleep(5)", timeout=0.2)

    def test_server_error(self):
        source = '''
import sys, json
m=json.loads(sys.stdin.readline())
print(json.dumps({'id': m['id'], 'error': {'message': 'unavailable'}}), flush=True)
'''
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.mock_bridge(source)

    def test_early_exit(self):
        with self.assertRaisesRegex(ValueError, "exited"):
            self.mock_bridge("pass")

    def test_oauth_failure_has_actionable_message(self):
        with self.assertRaisesRegex(ValueError, "Confirm the endpoint"):
            self.mock_bridge("import sys; print('HTTP 404: Invalid OAuth error response', file=sys.stderr, flush=True)")


class CredentialTests(unittest.TestCase):
    def test_login_stores_private_local_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(sys.stdin, "isatty", return_value=True), patch.object(setup.getpass, "getpass", return_value="test-only-key"):
                setup.login(root)
            self.assertEqual((root / ".csmap-key").read_text().strip(), "test-only-key")
            if os.name != "nt":
                self.assertEqual((root / ".csmap-key").stat().st_mode & 0o777, 0o600)

    def test_missing_key_is_actionable(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "csmap login"):
                setup.require_key(Path(tmp))

    @unittest.skipUnless(shutil.which("node"), "Node required for bridge test")
    def test_bridge_passes_key_in_environment_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy2(setup.ROOT / "bridge.mjs", root / "bridge.mjs")
            (root / ".csmap-key").write_text("test-only-key\n")
            proxy = root / "node_modules/mcp-remote/dist/proxy.js"
            proxy.parent.mkdir(parents=True)
            proxy.write_text("if(process.env.CSMAP_API_KEY !== 'test-only-key') process.exit(2);\n"
                             "if(process.argv.some(arg => arg.includes('test-only-key'))) process.exit(3);\n"
                             "if(!process.argv.includes('Authorization: Bearer ${CSMAP_API_KEY}')) process.exit(4);\n"
                             "console.log('credential forwarding passed');\n")
            environment = os.environ.copy()
            environment.pop("CSMAP_API_KEY", None)
            result = subprocess.run([shutil.which("node"), str(root / "bridge.mjs"), setup.URL,
                                     "--transport", "sse-only"], env=environment,
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("test-only-key", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
