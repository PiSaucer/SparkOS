#!/usr/bin/env python3
"""Check Python 3 compatibility of the SunQuestOS learner experience."""

import importlib
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.dont_write_bytecode = True

paths = [
    ROOT / "compatibility" / "learner",
    ROOT / "core" / "profiles",
    ROOT / "core" / "toolset",
    ROOT / "src",
]

sys.path[:0] = [str(path) for path in paths]

MODULES = [
    "kano_i18n.init",
    "kano_content.extended_paths",
    "kano.logging",
    "kano.utils",
    "kano_avatar.paths",
    "kano_avatar.character_components",
    "kano_avatar.conf_parser",
    "kano_avatar.logic",
    "kano_avatar_gui.CharacterCreator",
]

def main():
    passed = 0
    failed = 0

    for module in MODULES:
        print(f"\n=== {module} ===", flush=True)

        try:
            loaded = importlib.import_module(module)
            print("PASS:", getattr(loaded, "__file__", "built-in"))
            passed += 1
        except Exception:
            traceback.print_exc()
            failed += 1

    print("\n=== Results ===")
    print(f"Passed: {passed}/{len(MODULES)}")
    print(f"Failed: {failed}")

    return int(failed > 0)

if __name__ == "__main__":
    raise SystemExit(main())
