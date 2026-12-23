# SPDX-License-Identifier: GPL-2.0-only
"""Configure an application process without modifying system paths."""

import os
from pathlib import Path


def app_environment(root, existing=None):
    root = Path(root).resolve()
    env = dict(os.environ if existing is None else existing)
    env["SUNQUESTOS_COMPAT_ROOT"] = str(root / "compatibility")
    python_path = [str(root / "src")]
    if env.get("PYTHONPATH"):
        python_path.extend(env["PYTHONPATH"].split(os.pathsep))
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(python_path))
    return env
