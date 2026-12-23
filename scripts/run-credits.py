#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch the restored Kano OS Credits (with SunQuestOS attribution)."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREDITS_DIR = ROOT / "apps" / "credits"


def find_terminal():
    for candidate in ("lxterminal", "xfce4-terminal", "x-terminal-emulator", "xterm"):
        executable = shutil.which(candidate)
        if executable:
            return executable
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run SunQuestOS / Kano OS Credits")
    parser.add_argument("--terminal", action="store_true", help="Open inside a terminal window")
    parsed = parser.parse_args(argv)

    if not CREDITS_DIR.is_dir():
        print("Credits assets were not found.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    py_paths = [
        str(CREDITS_DIR),
        str(ROOT / "core" / "toolset"),
        str(ROOT / "compatibility" / "learner"),
        str(ROOT / "src"),
    ]
    if env.get("PYTHONPATH"):
        py_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(py_paths)

    if parsed.terminal:
        term = find_terminal()
        if not term:
            print("No terminal emulator found.", file=sys.stderr)
            return 1
        cmd = [term]
        term_name = Path(term).name
        if term_name == "lxterminal":
            cmd.extend(["--no-remote", "--geometry=120x36"])
        elif term_name == "xfce4-terminal":
            cmd.append("--geometry=120x36")
        elif term_name == "xterm":
            cmd.extend(["-geometry", "120x36"])
        cmd.extend([
            "-e",
            "sh",
            "-c",
            "cd \"$1\" && PYTHONPATH=\"$2\" python3 build.py && PYTHONPATH=\"$2\" python3 main.py; code=$?; if [ $code -ne 0 ]; then printf '\\nCredits exited with error %s. Press Enter to close.' \"$code\"; read _; fi",
            "sunquestos-credits",
            str(CREDITS_DIR),
            env["PYTHONPATH"],
        ])
        return subprocess.call(cmd, cwd=str(CREDITS_DIR), env=env)

    rc = subprocess.call([sys.executable, "build.py"], cwd=str(CREDITS_DIR), env=env)
    if rc != 0:
        return rc
    return subprocess.call([sys.executable, "main.py"], cwd=str(CREDITS_DIR), env=env)


if __name__ == "__main__":
    raise SystemExit(main())
