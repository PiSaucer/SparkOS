#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch Kano Make Light (Powerup) on Python 3 and GTK 3."""

import os
from pathlib import Path
from runpy import run_path
import sys

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "apps" / "make-light"

sys.dont_write_bytecode = True

sys.path[:0] = [
    str(APP_DIR),
    str(ROOT / "compatibility" / "learner"),
    str(ROOT / "src"),
    str(ROOT / "core" / "profiles"),
    str(ROOT / "core" / "toolset"),
]


def _configure_display_env():
    from sunquestos_core.environment import graphical_environment

    for key, value in graphical_environment(ROOT).items():
        os.environ[key] = value
    if os.environ.get("WAYLAND_DISPLAY"):
        os.environ.setdefault("GDK_BACKEND", "wayland")


def main(argv=None):
    _configure_display_env()

    from sunquestos_core.fonts import load_kano_fonts
    load_kano_fonts()

    from kano_i18n.init import install
    install("make-light")

    if argv is not None:
        sys.argv = [str(APP_DIR / "bin" / "make-light"), *argv]
    else:
        sys.argv[0] = str(APP_DIR / "bin" / "make-light")

    run_path(str(APP_DIR / "bin" / "make-light"), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
