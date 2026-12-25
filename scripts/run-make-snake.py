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

    extra_args = list(parsed.args)
    if extra_args and extra_args[0] == "--":
        extra_args = extra_args[1:]
    snake_cmd = [sys.executable, str(SNAKE_DIR / "__main__.py"), *extra_args]

    if parsed.terminal:
        term = find_terminal()
        if not term:
            print("No terminal emulator found.", file=sys.stderr)
            return 1
        cmd = [term]
        term_name = Path(term).name
        if term_name == "lxterminal":
            cmd.extend(["--no-remote", "--geometry=120x44"])
        elif term_name == "xfce4-terminal":
            cmd.append("--geometry=120x44")
        elif term_name == "xterm":
            cmd.extend(["-geometry", "120x44"])
        cmd.extend([
            "-e",
            "sh",
            "-c",
            "dir=\"$1\"; pypath=\"$2\"; shift 2; cd \"$dir\" && PYTHONPATH=\"$pypath\" python3 __main__.py \"$@\"; code=$?; if [ $code -ne 0 ]; then printf '\\nMake Snake exited with error %s. Press Enter to close.' \"$code\"; read _; fi",
            "sunquestos-make-snake",
            str(SNAKE_DIR),
            env["PYTHONPATH"],
            *extra_args,
        ])
        return subprocess.call(cmd, cwd=str(SNAKE_DIR), env=env)

    return subprocess.call(snake_cmd, cwd=str(SNAKE_DIR), env=env)


if __name__ == "__main__":
    raise SystemExit(main())
