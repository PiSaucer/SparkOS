#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch Sonic Pi routed through PipeWire's JACK bridge (pw-jack)."""

import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    sys.path.insert(0, str(ROOT / "src"))
    from sunquestos_core.environment import graphical_environment

    env = graphical_environment(ROOT)

    sonic_pi = shutil.which("sonic-pi", path=env.get("PATH"))
    if not sonic_pi:
        print("Sonic Pi (/usr/bin/sonic-pi) is not installed.", file=sys.stderr)
        return 1

    # Sonic Pi is a Qt5 application; prefer Wayland when available, with xcb fallback.
    pw_jack = shutil.which("pw-jack", path=env.get("PATH"))
    extra = list(sys.argv[1:] if argv is None else argv)

    if pw_jack:
        shim_dir = str(ROOT / "compatibility" / "sonic-pi" / "bin")
        env["PATH"] = os.pathsep.join([shim_dir, env.get("PATH", "")])
        cmd = [pw_jack, sonic_pi, *extra]
    else:
        cmd = [sonic_pi, *extra]

    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    raise SystemExit(main())
