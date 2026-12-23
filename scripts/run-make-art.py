#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch the recovered Kano Make Art web app offline via a local loopback server."""

import argparse
import functools
import http.server
import os
import shutil
import signal
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_static_dir():
    candidates = [
        ROOT / ".local" / "make-art-runtime" / "www",
        ROOT.parent / "kano-recovery" / "rootfs" / "usr" / "share" / "kano-draw",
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


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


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

    handler = functools.partial(QuietHandler, directory=str(static_dir))
    with ReusableTCPServer(("127.0.0.1", args.port), handler) as httpd:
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
