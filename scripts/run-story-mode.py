#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Supervisor for Kano Story Mode and integrated educational games (M3.2)."""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core.environment import app_environment
from sunquestos_core.profiles import ProfileStore

STORY = ROOT / "apps" / "story-mode"
MAX_CONSECUTIVE_FAILURES = 3

APPS = {
    "make-pong": (
        [
            "/usr/bin/python3",
            str(ROOT / "scripts/import-make-pong.py"),
            "run",
        ],
        ROOT,
    ),
    "pong": (
        ["love", "."],
        ROOT / "apps/pong",
    ),
    "flappy-judoka": (
        ["love", "."],
        ROOT / "apps/flappy-judoka",
    ),
}

UNAVAILABLE_APPS = {
    "make-art": "Make Art offline save/load backend is pending (M4.2).",
    "kano-draw": "Make Art offline save/load backend is pending (M4.2).",
    "make-minecraft": "Hack Minecraft requires an ARM64 replacement for 32-bit minecraft-pi.",
    "hack-minecraft": "Hack Minecraft requires an ARM64 replacement for 32-bit minecraft-pi.",
    "make-snake": "Make Snake Story Mode trigger integration is pending (M4.6).",
    "terminal-quest": "Terminal Quest Story Mode trigger integration is pending (M4.8).",
}


def check_environment():
    problems = []
    if not STORY.is_dir():
        problems.append(f"Missing Story Mode directory: {STORY}")
    if not shutil.which("love"):
        problems.append("Missing 'love' binary (apt install love)")
    for name, (command, directory) in APPS.items():
        if not directory.is_dir():
            problems.append(f"Missing directory for {name}: {directory}")
        if not command:
            problems.append(f"Empty command for {name}")
    return problems


def build_environment():
    env = app_environment(ROOT)
    if not env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
        runtime_dir = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
        if (runtime_dir / "wayland-0").is_socket():
            env["XDG_RUNTIME_DIR"] = str(runtime_dir)
            env["WAYLAND_DISPLAY"] = "wayland-0"
    if env.get("WAYLAND_DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "wayland")
        env.setdefault("SDL_VIDEODRIVER", "wayland")
    return env


def run_supervisor(runner=subprocess.run, max_failures=MAX_CONSECUTIVE_FAILURES, max_iterations=None):
    env = build_environment()
    print(
        f"[SunQuestOS] Display: WAYLAND_DISPLAY={env.get('WAYLAND_DISPLAY', '')} "
        f"DISPLAY={env.get('DISPLAY', '')} SDL_VIDEODRIVER={env.get('SDL_VIDEODRIVER', '')}",
        flush=True,
    )
    try:
        ProfileStore().initialize()
    except (OSError, ValueError, TypeError) as error:
        print(f"[SunQuestOS] Cannot initialize local profile: {error}", file=sys.stderr)
        return 1

    consecutive_failures = 0
    iterations = 0

    with tempfile.TemporaryDirectory(prefix="sunquestos-story-") as temporary:
        request = Path(temporary) / "launch-request"
        story_env = env.copy()
        story_env["SUNQUESTOS_LAUNCH_REQUEST"] = str(request)

        try:
            while max_iterations is None or iterations < max_iterations:
                iterations += 1
                request.unlink(missing_ok=True)
                print("[SunQuestOS] Starting Story Mode", flush=True)

                started = time.monotonic()
                result = runner(["love", "."], cwd=STORY, env=story_env)
                elapsed = time.monotonic() - started

                if result.returncode != 0:
                    print(f"[SunQuestOS] Story Mode exited with: {result.returncode}", flush=True)
                    return result.returncode

                if not request.is_file():
                    print("[SunQuestOS] Story Mode closed", flush=True)
                    return 0

                app = request.read_text(encoding="utf-8", errors="replace").strip()
                if not app:
                    print("[SunQuestOS] Empty launch request ignored", flush=True)
                    continue

                if app in UNAVAILABLE_APPS:
                    print(f"[SunQuestOS] {app} unavailable: {UNAVAILABLE_APPS[app]}", flush=True)
                    consecutive_failures += 1
                elif app not in APPS:
                    print(f"[SunQuestOS] Application not supported: {app}", flush=True)
                    consecutive_failures += 1
                else:
                    command, directory = APPS[app]
                    print(f"[SunQuestOS] Launching {app}", flush=True)
                    app_result = runner(command, cwd=directory, env=env)
                    print(f"[SunQuestOS] {app} exited: {app_result.returncode}", flush=True)
                    if app_result.returncode != 0:
                        consecutive_failures += 1
                    elif elapsed >= 1.0:
                        consecutive_failures = 0

                if consecutive_failures >= max_failures:
                    print(
                        f"[SunQuestOS] Stopping supervisor after {consecutive_failures} "
                        "consecutive failures to avoid a restart loop.",
                        file=sys.stderr,
                        flush=True,
                    )
                    return 1

                print("[SunQuestOS] Returning to Story Mode", flush=True)
        except KeyboardInterrupt:
            print("[SunQuestOS] Story Mode supervisor interrupted", flush=True)
            return 130
        finally:
            request.unlink(missing_ok=True)

    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate Story Mode paths and dependencies without launching.",
    )
    args = parser.parse_args(argv)

    if args.check:
        problems = check_environment()
        if problems:
            for item in problems:
                print(f"FAIL: {item}", file=sys.stderr)
            return 1
        print(f"PASS: Story Mode supervisor ready ({len(APPS)} integrated apps, {len(UNAVAILABLE_APPS)} marked unavailable)")
        return 0

    return run_supervisor()


if __name__ == "__main__":
    sys.exit(main())
