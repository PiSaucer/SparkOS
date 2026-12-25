#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Sprint 5 (M4) offline regression tests for Make Art, Credits, Adventure, and native apps."""

import http.client
import importlib.util
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core import apps as core_apps


def _load_script(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSprint5MakeArt(unittest.TestCase):
    def test_f11_breakfast_json_files_parse_strictly(self):
        for rel in (
            "apps/make-art/lib/challenges/locales/es-AR/worlds/basic/breakfast.json",
            "apps/make-art/www/assets/challenges/descriptors/locales/es-AR/worlds/basic/breakfast.json",
        ):
            with self.subTest(path=rel):
                data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
                self.assertIn("completion_text", data)
                self.assertIn("cover", data)

    def test_resolve_draw_path_blocks_traversal_and_bad_ext(self):
        mod = _load_script("run_make_art", "scripts/run-make-art.py")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "draws"
            base.mkdir()
            with self.assertRaises(ValueError):
                mod.resolve_draw_path(base, "../secret.draw")
            with self.assertRaises(ValueError):
                mod.resolve_draw_path(base, "script.py")
            with self.assertRaises(ValueError):
                mod.resolve_draw_path(base, "a/b.draw")
            self.assertEqual(mod.resolve_draw_path(base, "sun.draw"), base.resolve() / "sun.draw")

    def test_loopback_api_save_load_csrf_and_origin(self):
        mod = _load_script("run_make_art_api", "scripts/run-make-art.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            static = tmp_path / "www"
            static.mkdir()
            (static / "index.html").write_text("ok", encoding="utf-8")
            saves = tmp_path / "saves"
            httpd, token = mod.create_server(static, port=0, save_dir=saves, csrf_token="test-token")
            port = httpd.server_address[1]
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/health")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertTrue(json.loads(resp.read())["ok"])

                # Missing CSRF rejected
                conn.request("POST", "/api/sunquestos/drawings/test.draw", body=b'{"content":"circle 10"}')
                self.assertEqual(conn.getresponse().status, 403)
                conn.close()

                # Foreign origin rejected
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request(
                    "POST",
                    "/api/sunquestos/drawings/test.draw",
                    body=b'{"content":"circle 10"}',
                    headers={"Origin": "https://evil.example", "X-SunQuestOS-CSRF": token},
                )
                self.assertEqual(conn.getresponse().status, 403)
                conn.close()

                # Valid save + list + load
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request(
                    "POST",
                    "/api/sunquestos/drawings/test.draw",
                    body=b'{"content":"circle 10"}',
                    headers={"Origin": f"http://127.0.0.1:{port}", "X-SunQuestOS-CSRF": token},
                )
                self.assertEqual(conn.getresponse().status, 200)
                conn.close()

                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/drawings")
                self.assertEqual(json.loads(conn.getresponse().read())["drawings"], ["test.draw"])
                conn.close()

                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                conn.request("GET", "/api/sunquestos/drawings/test.draw")
                loaded = json.loads(conn.getresponse().read())
                self.assertEqual(loaded["content"], "circle 10")
                conn.close()
            finally:
                httpd.shutdown()
                httpd.server_close()


class TestSprint5CreditsAndApps(unittest.TestCase):
    def test_credits_avoids_world_writable_tmp_actualText(self):
        build_src = (ROOT / "apps/credits/build.py").read_text(encoding="utf-8")
        text_src = (ROOT / "apps/credits/text.py").read_text(encoding="utf-8")
        self.assertNotIn("/tmp/actualText", build_src)
        self.assertNotIn("/tmp/actualText", text_src)
        self.assertIn("SUNQUESTOS_CREDITS_TEXT", build_src)
        self.assertIn("SUNQUESTOS_CREDITS_TEXT", text_src)

    def test_native_app_mappings_and_adventure_message(self):
        for key in ("files", "terminal", "calculator", "geany", "libreoffice", "tux-paint", "make-music"):
            self.assertIn(key, core_apps.NATIVE_APPS)
        self.assertIn("bsdgames", core_apps.unavailable_message("adventure"))


if __name__ == "__main__":
    unittest.main()
