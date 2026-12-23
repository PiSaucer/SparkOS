#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch Make Snake using Python 3 and SunQuestOS compatibility paths."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAKE_DIR = ROOT / "apps" / "make-snake" / "snake"


def find_terminal():
    for candidate in ("lxterminal", "xfce4-terminal", "x-terminal-emulator", "xterm"):
        executable = shutil.which(candidate)
        if executable:
            return executable
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run Kano Make Snake")
    parser.add_argument("--terminal", action="store_true", help="Open inside a terminal window")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    parsed = parser.parse_args(argv)

    env = os.environ.copy()
    py_paths = [
        str(SNAKE_DIR),
        str(ROOT / "compatibility" / "learner"),
        str(ROOT / "core" / "profiles"),
        str(ROOT / "core" / "toolset"),
        str(ROOT / "src"),
    ]
    if env.get("PYTHONPATH"):
        py_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(py_paths)

    snake_cmd = [sys.executable, str(SNAKE_DIR / "__main__.py"), *parsed.args]

    if parsed.terminal:
        term = find_terminal()
        if not term:
            print("No terminal emulator found.", file=sys.stderr)
            return 1
        cmd = [term]
        if Path(term).name == "lxterminal":
            cmd.append("--no-remote")
        cmd.extend(["-e", *snake_cmd])
        return subprocess.call(cmd, cwd=str(SNAKE_DIR), env=env)

    return subprocess.call(snake_cmd, cwd=str(SNAKE_DIR), env=env)


if __name__ == "__main__":
    raise SystemExit(main())
