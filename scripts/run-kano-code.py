#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch SunQuestOS Kano Code offline via a safe loopback server with local gallery & email sharing."""

import argparse
import functools
import http.server
import json
import os
import re
import secrets
import shutil
import signal
import socketserver
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
KANO_CODE_DIR = ROOT / "apps" / "kano-code"
SHELL_HTML = Path(__file__).resolve().parent / "kano_code_shell.html"
MAX_PROJECT_BYTES = 1024 * 1024  # 1 MiB
SAFE_NAME = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}\.kcode$")


def default_save_dir() -> Path:
    data_home = os.environ.get("XDG_DATA_HOME")
    base = Path(data_home) if data_home else Path.home() / ".local" / "share"
    return base / "sunquestos" / "kano-code"


def sanitize_filename(raw: str) -> str:
    """Normalize a user project name into a safe .kcode filename."""
    if not isinstance(raw, str):
        raise ValueError("Invalid project name")
    name = raw.strip()
    if not name or "\x00" in name or "/" in name or "\\" in name or ".." in name:
        raise ValueError("Unsafe project name")
    if not name.endswith(".kcode"):
        name += ".kcode"
    if not SAFE_NAME.fullmatch(name):
        raise ValueError("Use letters, digits, dots, dashes, or underscores (max 80 chars)")
    return name


def resolve_project_path(save_dir: Path, name: str) -> Path:
    filename = sanitize_filename(name)
    base = save_dir.resolve()
    candidate = base / filename
    if candidate.is_symlink():
        raise ValueError("Refusing to access symlink")
    if not candidate.resolve().is_relative_to(base):
        raise ValueError("Path escapes Kano Code gallery directory")
    return candidate


def _atomic_write_json(target: Path, payload: dict) -> None:
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp_name = tempfile.mkstemp(prefix=".kano-code-", dir=target.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def list_projects(save_dir: Path) -> list[dict]:
    save_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    items: list[dict] = []
    for path in sorted(save_dir.iterdir()):
        if not path.is_file() or path.is_symlink() or not path.name.endswith(".kcode"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        items.append({
            "filename": path.name,
            "title": str(data.get("title") or path.stem),
            "description": str(data.get("description") or ""),
            "language": str(data.get("language") or "javascript"),
            "updated_at": str(data.get("updated_at") or ""),
            "size": path.stat().st_size,
        })
    return items


def build_mailto_url(title: str, filename: str, description: str = "") -> str:
    subject = f"SunQuestOS Kano Code project: {title}"
    body = (
        f"Hi! I made a Kano Code project called '{title}'.\n"
        f"{description}\n\n"
        f"Attach the file '{filename}' to share it.\n"
    )
    return f"mailto:?subject={quote(subject)}&body={quote(body)}"


def find_browser():
    for candidate in ("chromium", "chromium-browser", "firefox"):
        executable = shutil.which(candidate)
        if executable:
            return executable
    return None


class KanoCodeHandler(http.server.SimpleHTTPRequestHandler):
    save_dir: Path = default_save_dir()
    csrf_token: str = ""
    shell_html_path: Path = SHELL_HTML
    kano_code_dist: Path = KANO_CODE_DIR / "dist"

    def log_message(self, format, *args):
        pass

    def _is_loopback_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        parsed = urlparse(origin)
        return parsed.scheme in ("http", "https") and parsed.hostname in ("127.0.0.1", "localhost")

    def _check_csrf(self) -> bool:
        token = self.headers.get("X-SunQuestOS-CSRF", "")
        return bool(self.csrf_token) and secrets.compare_digest(token, self.csrf_token)

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_shell(self) -> None:
        html = self.shell_html_path.read_text(encoding="utf-8")
        html = html.replace("__SUNQUESTOS_CSRF_TOKEN__", self.csrf_token)
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._send_shell()
            return

        if path == "/api/sunquestos/health":
            self._send_json(200, {
                "ok": True,
                "offline": True,
                "upstream_present": (KANO_CODE_DIR / "package.json").is_file(),
                "dist_built": self.kano_code_dist.is_dir(),
                "save_dir": str(self.save_dir),
                "email_client": shutil.which("xdg-email") is not None,
            })
            return

        if path == "/api/sunquestos/projects":
            if not self._is_loopback_origin():
                self._send_json(403, {"error": "forbidden origin"})
                return
            self._send_json(200, {"projects": list_projects(self.save_dir)})
            return

        if path.startswith("/api/sunquestos/projects/") and path.endswith("/download"):
            if not self._is_loopback_origin():
                self._send_json(403, {"error": "forbidden origin"})
                return
            raw_name = unquote(path[len("/api/sunquestos/projects/"):-len("/download")])
            try:
                target = resolve_project_path(self.save_dir, raw_name)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not target.is_file():
                self._send_json(404, {"error": "not found"})
                return
            body = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="{target.name}"')
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/api/sunquestos/projects/"):
            if not self._is_loopback_origin():
                self._send_json(403, {"error": "forbidden origin"})
                return
            raw_name = unquote(path[len("/api/sunquestos/projects/"):])
            try:
                target = resolve_project_path(self.save_dir, raw_name)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not target.is_file():
                self._send_json(404, {"error": "not found"})
                return
            try:
                data = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                self._send_json(500, {"error": str(exc)})
                return
            data["filename"] = target.name
            self._send_json(200, data)
            return

        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if not self._is_loopback_origin():
            self._send_json(403, {"error": "forbidden origin"})
            return
        if not self._check_csrf():
            self._send_json(403, {"error": "missing or invalid csrf token"})
            return

        if path.startswith("/api/sunquestos/projects/") and path.endswith("/email"):
            raw_name = unquote(path[len("/api/sunquestos/projects/"):-len("/email")])
            try:
                target = resolve_project_path(self.save_dir, raw_name)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not target.is_file():
                self._send_json(404, {"error": "not found"})
                return
            data = json.loads(target.read_text(encoding="utf-8"))
            title = str(data.get("title") or target.stem)
            description = str(data.get("description") or "")
            mailto = build_mailto_url(title, target.name, description)
            xdg_email = shutil.which("xdg-email")
            launched = False
            if xdg_email:
                try:
                    subprocess.Popen(
                        [
                            xdg_email,
                            "--subject", f"SunQuestOS Kano Code project: {title}",
                            "--body", f"I made a Kano Code project called '{title}'.\n{description}",
                            "--attach", str(target),
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    launched = True
                except OSError:
                    launched = False
            self._send_json(200, {
                "ok": True,
                "launched": launched,
                "file": str(target),
                "mailto": mailto,
            })
            return

        if not path.startswith("/api/sunquestos/projects/"):
            self._send_json(404, {"error": "not found"})
            return

        raw_name = unquote(path[len("/api/sunquestos/projects/"):])
        try:
            target = resolve_project_path(self.save_dir, raw_name)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "invalid content-length"})
            return
        if length < 0 or length > MAX_PROJECT_BYTES:
            self._send_json(413, {"error": "payload too large"})
            return

        try:
            incoming = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(incoming, dict):
                raise ValueError("project must be a JSON object")
            code = incoming.get("code", "")
            if not isinstance(code, str):
                raise ValueError("code must be a string")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})
            return

        now = datetime.now(timezone.utc).isoformat()
        existing = {}
        if target.is_file():
            try:
                existing = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                existing = {}

        record = {
            "schema_version": 1,
            "format": "sunquestos-kano-code-project",
            "title": str(incoming.get("title") or target.stem)[:120],
            "description": str(incoming.get("description") or "")[:500],
            "language": str(incoming.get("language") or "javascript")[:32],
            "code": code,
            "created_at": str(existing.get("created_at") or now),
            "updated_at": now,
        }
        _atomic_write_json(target, record)
        self._send_json(200, {"ok": True, "filename": target.name, "project": record})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/sunquestos/projects/"):
            self._send_json(404, {"error": "not found"})
            return
        if not self._is_loopback_origin():
            self._send_json(403, {"error": "forbidden origin"})
            return
        if not self._check_csrf():
            self._send_json(403, {"error": "missing or invalid csrf token"})
            return
        raw_name = unquote(parsed.path[len("/api/sunquestos/projects/"):])
        try:
            target = resolve_project_path(self.save_dir, raw_name)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        if not target.is_file():
            self._send_json(404, {"error": "not found"})
            return
        target.unlink()
        self._send_json(200, {"ok": True, "filename": target.name})


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_server(port: int = 0, save_dir: Path | None = None, csrf_token: str | None = None):
    token = csrf_token if csrf_token is not None else secrets.token_urlsafe(24)
    target_save = Path(save_dir) if save_dir is not None else default_save_dir()

    class BoundHandler(KanoCodeHandler):
        pass

    BoundHandler.save_dir = target_save
    BoundHandler.csrf_token = token
    static_root = KANO_CODE_DIR if KANO_CODE_DIR.is_dir() else ROOT
    handler = functools.partial(BoundHandler, directory=str(static_root))
    return ReusableTCPServer(("127.0.0.1", port), handler), token


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run SunQuestOS Kano Code offline")
    parser.add_argument("--port", type=int, default=0, help="Loopback port (0 = auto)")
    parser.add_argument("--no-browser", action="store_true", help="Serve without opening a browser")
    parser.add_argument("--check", action="store_true", help="Verify shell, assets, and browser exist")
    args = parser.parse_args(argv)

    browser = find_browser()
    if args.check:
        print(f"shell={SHELL_HTML} (exists={SHELL_HTML.is_file()})")
        print(f"upstream={KANO_CODE_DIR} (exists={KANO_CODE_DIR.is_dir()})")
        print(f"dist_built={(KANO_CODE_DIR / 'dist').is_dir()}")
        print(f"save_dir={default_save_dir()}")
        print(f"browser={browser or 'missing'}")
        return 0 if (SHELL_HTML.is_file() and browser) else 1

    if not SHELL_HTML.is_file():
        print(f"Missing Kano Code offline shell: {SHELL_HTML}", file=sys.stderr)
        return 1
    if not args.no_browser and browser is None:
        print("No supported browser (chromium/firefox) was found.", file=sys.stderr)
        return 1

    httpd, _token = create_server(port=args.port)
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
