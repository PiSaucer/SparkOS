#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Tests for offline Kano Code Blockly server, local gallery, and app registry."""

import http.client
import importlib.util
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core import apps as core_apps


def _load_kano_code():
    spec = importlib.util.spec_from_file_location("run_kano_code", ROOT / "scripts/run-kano-code.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestKanoCodeOfflineServer(unittest.TestCase):
    def test_sanitize_and_traversal_rejection(self):
        mod = _load_kano_code()
        self.assertEqual(mod.sanitize_filename("my-game"), "my-game.kcode")
        for bad in ("../evil.kcode", "a/b.kcode", "a\\b.kcode", "", ".."):
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    mod.sanitize_filename(bad)

    def test_blockly_shell_and_gallery_roundtrip(self):
        mod = _load_kano_code()
        with tempfile.TemporaryDirectory() as tmp:
            saves = Path(tmp) / "gallery"
            httpd, token = mod.create_server(port=0, save_dir=saves, csrf_token="test-csrf")
            port = httpd.server_address[1]
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)

                # Shell loads the real upstream @kano/code editor (or fallback) with NO email, warning, or offline labels
                conn.request("GET", "/index.html")
                html = conn.getresponse().read().decode("utf-8")
                self.assertIn("test-csrf", html)
                self.assertIn("My Gallery", html)
                self.assertNotIn("Share by Email", html)
                self.assertNotIn("Node/yarn not installed", html)
                self.assertNotIn("Local Workspace", html)
                self.assertTrue("importmap" in html or "when app starts" in html)

                # Health check
                conn.request("GET", "/api/sunquestos/health")
                health = json.loads(conn.getresponse().read())
                self.assertTrue(health["ok"])
                self.assertTrue(health["offline"])

                # Save without CSRF rejected
                conn.request("POST", "/api/sunquestos/projects/hello.kcode", body=b'{"title":"Hello","code":"1+1"}')
                self.assertEqual(conn.getresponse().status, 403)
                conn.close()

                # Save with foreign origin rejected
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request(
                    "POST",
                    "/api/sunquestos/projects/hello.kcode",
                    body=b'{"title":"Hello","code":"1+1"}',
                    headers={"Origin": "https://evil.example", "X-SunQuestOS-CSRF": token},
                )
                self.assertEqual(conn.getresponse().status, 403)
                conn.close()

                # Save project with blocks_xml
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                payload = json.dumps({
                    "title": "Hello Blocks",
                    "description": "My first block project",
                    "language": "blocks",
                    "blocks_xml": "<xml><block type='kano_start'></block></xml>",
                    "code": "say('Hello!');",
                }).encode("utf-8")
                conn.request(
                    "POST",
                    "/api/sunquestos/projects/hello.kcode",
                    body=payload,
                    headers={"Origin": f"http://127.0.0.1:{port}", "X-SunQuestOS-CSRF": token},
                )
                saved = json.loads(conn.getresponse().read())
                self.assertTrue(saved["ok"])
                self.assertEqual(saved["filename"], "hello.kcode")
                conn.close()

                # Load round-trips blocks_xml
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/projects/hello.kcode")
                loaded = json.loads(conn.getresponse().read())
                self.assertIn("kano_start", loaded["blocks_xml"])
                conn.close()

                # Gallery lists project
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/projects")
                listing = json.loads(conn.getresponse().read())
                self.assertEqual(len(listing["projects"]), 1)
                self.assertEqual(listing["projects"][0]["title"], "Hello Blocks")
                conn.close()

                # Download attachment header
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/projects/hello.kcode/download")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertIn("attachment;", resp.getheader("Content-Disposition", ""))
                self.assertIn(b"Hello Blocks", resp.read())
                conn.close()

                # Delete project
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request(
                    "DELETE",
                    "/api/sunquestos/projects/hello.kcode",
                    headers={"Origin": f"http://127.0.0.1:{port}", "X-SunQuestOS-CSRF": token},
                )
                self.assertEqual(conn.getresponse().status, 200)
                conn.close()
                self.assertFalse((saves / "hello.kcode").exists())
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_app_registry_maps_make_apps_and_kano_code(self):
        self.assertNotIn("make-apps", core_apps.PENDING)
        self.assertEqual(core_apps.normalize("make-apps", []), "kano-code")
        argv, _cwd = core_apps.resolve("make-apps", [], root=ROOT)
        self.assertTrue(argv[1].endswith("scripts/run-kano-code.py"))


if __name__ == "__main__":
    unittest.main()
