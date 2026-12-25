#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch the recovered Kano Make Art web app offline via a safe loopback server (M4.2 / F14)."""

import argparse
import functools
import http.server
import json
import os
import secrets
import shutil
import signal
import socketserver
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
MAX_DRAW_BYTES = 1024 * 1024  # 1 MiB


def default_save_dir() -> Path:
    data_home = os.environ.get("XDG_DATA_HOME")
    base = Path(data_home) if data_home else Path.home() / ".local" / "share"
    return base / "sunquestos" / "make-art"


def resolve_draw_path(save_dir: Path, name: str) -> Path:
    """Resolve a .draw filename strictly inside save_dir (reject traversal/symlinks)."""
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("Invalid drawing filename")
    if "/" in name or "\\" in name or name in {".", ".."}:
        raise ValueError("Unsafe drawing filename")
    if not name.endswith(".draw"):
        raise ValueError("Only .draw files are allowed")
    base = save_dir.resolve()
    candidate = base / name
    if candidate.is_symlink():
        raise ValueError("Refusing to access symlink")
    if not candidate.resolve().is_relative_to(base):
        raise ValueError("Path escapes Make Art save directory")
    return candidate


def _atomic_write_text(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp_name = tempfile.mkstemp(prefix=".make-art-", dir=target.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def find_static_dir():
    candidates = [
        ROOT / ".local" / "make-art-runtime" / "www",
        ROOT / "apps" / "make-art" / "www",
        Path("/usr/share/kano-draw"),
    ]
    for path in candidates:
        if (path / "index.html").is_file():
            return path
    return None


def find_browser():
    for candidate in ("chromium", "chromium-browser", "firefox"):
        executable = shutil.which(candidate)
        if executable:
            return executable
    return None


class MakeArtHandler(http.server.SimpleHTTPRequestHandler):
    save_dir: Path = default_save_dir()
    csrf_token: str = ""

    def log_message(self, format, *args):
        pass

    def _is_loopback_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        parsed = urlparse(origin)
        return parsed.scheme in ("http", "https") and parsed.hostname in ("127.0.0.1", "localhost")

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/sunquestos/health":
            self._send_json(200, {"ok": True, "offline": True})
            return
        if parsed.path == "/api/sunquestos/drawings":
            if not self._is_loopback_origin():
                self._send_json(403, {"error": "forbidden origin"})
                return
            self.save_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
            items = sorted(
                p.name for p in self.save_dir.iterdir()
                if p.is_file() and not p.is_symlink() and p.suffix == ".draw"
            )
            self._send_json(200, {"drawings": items})
            return
        if parsed.path.startswith("/api/sunquestos/drawings/"):
            if not self._is_loopback_origin():
                self._send_json(403, {"error": "forbidden origin"})
                return
            name = unquote(parsed.path[len("/api/sunquestos/drawings/"):])
            try:
                target = resolve_draw_path(self.save_dir, name)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not target.is_file():
                self._send_json(404, {"error": "not found"})
                return
            self._send_json(200, {"name": target.name, "content": target.read_text(encoding="utf-8")})
            return
        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/sunquestos/drawings/"):
            self._send_json(404, {"error": "not found"})
            return
        if not self._is_loopback_origin():
            self._send_json(403, {"error": "forbidden origin"})
            return
        token = self.headers.get("X-SunQuestOS-CSRF", "")
        if not self.csrf_token or not secrets.compare_digest(token, self.csrf_token):
            self._send_json(403, {"error": "missing or invalid csrf token"})
            return
        name = unquote(parsed.path[len("/api/sunquestos/drawings/"):])
        try:
            target = resolve_draw_path(self.save_dir, name)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "invalid content-length"})
            return
        if length < 0 or length > MAX_DRAW_BYTES:
            self._send_json(413, {"error": "payload too large"})
            return
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
            content = data["content"]
            if not isinstance(content, str):
                raise ValueError("content must be a string")
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})
            return
        _atomic_write_text(target, content)
        self._send_json(200, {"ok": True, "name": target.name})


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_server(static_dir: Path, port: int = 0, save_dir: Path | None = None, csrf_token: str | None = None):
    token = csrf_token if csrf_token is not None else secrets.token_urlsafe(24)
    target_save = Path(save_dir) if save_dir is not None else default_save_dir()

    class BoundHandler(MakeArtHandler):
        pass

    BoundHandler.save_dir = target_save
    BoundHandler.csrf_token = token
    handler = functools.partial(BoundHandler, directory=str(static_dir))
    return ReusableTCPServer(("127.0.0.1", port), handler), token


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run Kano Make Art offline")
    parser.add_argument("--port", type=int, default=0, help="Loopback port (0 = auto)")
    parser.add_argument("--no-browser", action="store_true", help="Serve without opening a browser")
    parser.add_argument("--check", action="store_true", help="Verify assets and browser exist")
    args = parser.parse_args(argv)

    static_dir = find_static_dir()
    if static_dir is None:
        print("Make Art static assets (kano-draw) were not found.", file=sys.stderr)
        return 1

    browser = find_browser()
    if args.check:
        print(f"assets={static_dir}")
        print(f"browser={browser or 'missing'}")
        return 0 if browser else 1

    if not args.no_browser and browser is None:
        print("No supported browser (chromium/firefox) was found.", file=sys.stderr)
        return 1

    httpd, _token = create_server(static_dir, port=args.port)
    with httpd:
        port = httpd.server_address[1]
        url = f"http://127.0.0.1:{port}/index.html"
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        if args.no_browser:
            print(url, flush=True)
            stop = threading.Event()
            signal.signal(signal.SIGINT, lambda *_: stop.set())
            signal.signal(signal.SIGTERM, lambda *_: stop.set())
            stop.wait()
        else:
            cmd = [browser]
            if Path(browser).name in ("chromium", "chromium-browser"):
                cmd.extend([
                    "--ozone-platform=wayland",
                    f"--app={url}",
                    "--start-maximized",
                ])
            else:
                cmd.append(url)
            env = os.environ.copy()
            env.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
            try:
                subprocess.call(cmd, env=env)
            finally:
                httpd.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
