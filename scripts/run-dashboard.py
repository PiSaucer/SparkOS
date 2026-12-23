#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch the SunQuestOS Kano Dashboard."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMPORT_DASHBOARD = ROOT / "scripts" / "import-dashboard.py"


def main():
    env = os.environ.copy()
    env.setdefault("SUNQUESTOS_ROOT", str(ROOT))
    if not env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
        runtime_dir = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
        if (runtime_dir / "wayland-0").is_socket():
            env["XDG_RUNTIME_DIR"] = str(runtime_dir)
            env["WAYLAND_DISPLAY"] = "wayland-0"
    if env.get("WAYLAND_DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "wayland")
        env.setdefault("SDL_VIDEODRIVER", "wayland")
    return subprocess.call(
        [sys.executable, str(IMPORT_DASHBOARD), "run"],
        cwd=str(ROOT),
        env=env,
    )


if __name__ == "__main__":
    raise SystemExit(main())
