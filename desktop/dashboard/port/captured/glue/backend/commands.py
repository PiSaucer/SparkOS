# SPDX-License-Identifier: GPL-2.0-only
"""Dashboard command resolver backed by sunquestos_core.apps."""

import os
import sys
from pathlib import Path

SUNQUESTOS = Path(os.environ.get("SUNQUESTOS_ROOT", str(Path.home() / "Projects/SunQuestOS")))

_SRC = str(SUNQUESTOS / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from sunquestos_core.apps import (  # noqa: E402, F401
    ALIASES,
    NATIVE_APPS,
    WEB_APPS,
    PENDING,
    POWER_ACTIONS,
    normalize,
    unavailable_message,
    resolve as _core_resolve,
)


def resolve(program, args):
    return _core_resolve(program, args, root=SUNQUESTOS)
