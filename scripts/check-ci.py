#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Unified CI / local verification runner for SunQuestOS (Roadmap M0.3).

Runs:
  1. Root unit test suite (python3 -B -m unittest discover -s tests)
  2. Learner import diagnostics (scripts/check-learner-imports.py)
  3. Avatar config diagnostics (scripts/check-avatar-config.py)
  4. Python 3 AST parse check (enforcing docs/legacy-python-quarantine.json)
  5. Shell script syntax check (bash -n on tracked *.sh files)
  6. Lua script syntax check (luac -p on tracked *.lua files, if luac present)
  7. JSON strict syntax check (explicitly allowing known F11/JSONC Make Art files)
  8. Component inventory coverage check (docs/component-inventory.json)
  9. git diff --check
 10. Optional headless QML backend tests (--with-qml-tests)
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import warnings
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

# JSONC files with comments (not strict JSON). F11 breakfast.json errors fixed in M4.1.
KNOWN_JSON_EXCEPTIONS = frozenset({
    "apps/make-art/tsconfig.json",
    "apps/kano-code/tsconfig.json",
})

# Uses `goto continue` (valid in Lua 5.2+ / LuaJIT / LÖVE 11.x; not supported by system luac 5.1).
LUAJIT_ONLY_FILES = frozenset({
    "apps/story-mode/game/gameWorld/map/evolutionManager.lua",
})


def _tracked_files() -> list[str]:
    out = subprocess.check_output(["git", "ls-files"], cwd=REPO_ROOT, text=True)
    return [line.strip() for line in out.splitlines() if line.strip()]


def _run_step(name: str, cmd: list[str], env: dict[str, str] | None = None, cwd: Path | None = None) -> bool:
    print(f"\n=== {name} ===")
    proc = subprocess.run(cmd, cwd=cwd or REPO_ROOT, env=env)
    if proc.returncode != 0:
        print(f"FAIL: {name} (exit {proc.returncode})")
        return False
    print(f"PASS: {name}")
    return True


def check_python_ast() -> bool:
    print("\n=== Python 3 AST check (with quarantine) ===")
    quarantine_path = REPO_ROOT / "docs" / "legacy-python-quarantine.json"
    if not quarantine_path.exists():
        print(f"FAIL: Missing quarantine file: {quarantine_path}")
        return False
    quarantine = json.loads(quarantine_path.read_text(encoding="utf-8"))
    quarantined = {entry["path"] for entry in quarantine.get("entries", [])}

    unexpected_failures: list[str] = []
    seen_failures: set[str] = set()

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for rel in _tracked_files():
            p = REPO_ROOT / rel
            if not p.is_file():
                continue
            if p.suffix == ".py":
                is_py = True
            elif p.suffix == "":
                try:
                    first = p.open("rb").readline(128)
                    is_py = first.startswith(b"#!") and b"python" in first
                except OSError:
                    is_py = False
            else:
                is_py = False
            if not is_py:
                continue
            try:
                ast.parse(p.read_bytes(), filename=rel)
            except (SyntaxError, ValueError) as exc:
                seen_failures.add(rel)
                if rel not in quarantined:
                    line = getattr(exc, "lineno", None)
                    msg = getattr(exc, "msg", str(exc))
                    unexpected_failures.append(f"{rel}:{line}: {msg}")

    resolved = sorted(quarantined - seen_failures)
    if resolved:
        print(f"NOTE: {len(resolved)} quarantined file(s) now parse cleanly and can be removed from quarantine:")
        for rel in resolved:
            print(f"  - {rel}")

    if unexpected_failures:
        print(f"FAIL: {len(unexpected_failures)} unquarantined Python AST failure(s):")
        for item in unexpected_failures:
            print(f"  {item}")
        return False

    print(f"PASS: Python 3 AST check (0 new failures; {len(seen_failures)} quarantined)")
    return True


def check_shell_syntax() -> bool:
    print("\n=== Shell syntax check (bash -n) ===")
    bash = shutil.which("bash")
    if not bash:
        print("FAIL: bash not found")
        return False
    failures: list[str] = []
    checked = 0
    for rel in _tracked_files():
        if not rel.endswith(".sh"):
            continue
        p = REPO_ROOT / rel
        if not p.is_file():
            continue
        checked += 1
        proc = subprocess.run([bash, "-n", str(p)], capture_output=True, text=True)
        if proc.returncode != 0:
            failures.append(f"{rel}: {proc.stderr.strip()}")
    if failures:
        print(f"FAIL: {len(failures)} shell syntax error(s):")
        for item in failures:
            print(f"  {item}")
        return False
    print(f"PASS: Shell syntax check ({checked} files)")
    return True


def check_lua_syntax() -> bool:
    print("\n=== Lua syntax check (luac -p) ===")
    luac = shutil.which("luac")
    if not luac:
        print("SKIP: luac not installed")
        return True
    failures: list[str] = []
    checked = 0
    skipped = 0
    for rel in _tracked_files():
        if not rel.endswith(".lua"):
            continue
        p = REPO_ROOT / rel
        if not p.is_file():
            continue
        if rel in LUAJIT_ONLY_FILES:
            skipped += 1
            continue
        checked += 1
        proc = subprocess.run([luac, "-p", str(p)], capture_output=True, text=True)
        if proc.returncode != 0:
            failures.append(f"{rel}: {proc.stderr.strip()}")
    if failures:
        print(f"FAIL: {len(failures)} Lua syntax error(s):")
        for item in failures:
            print(f"  {item}")
        return False
    print(f"PASS: Lua syntax check ({checked} files valid, {skipped} LuaJIT-only skipped)")
    return True


def check_json_files() -> bool:
    print("\n=== JSON syntax check ===")
    failures: list[str] = []
    checked = 0
    skipped = 0
    for rel in _tracked_files():
        if not rel.endswith(".json"):
            continue
        p = REPO_ROOT / rel
        if not p.is_file():
            continue
        if rel in KNOWN_JSON_EXCEPTIONS:
            skipped += 1
            continue
        checked += 1
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"{rel}: {exc}")
    if failures:
        print(f"FAIL: {len(failures)} invalid JSON file(s):")
        for item in failures:
            print(f"  {item}")
        return False
    print(f"PASS: JSON syntax check ({checked} files valid, {skipped} known exceptions)")
    return True


def check_component_inventory() -> bool:
    print("\n=== Component inventory coverage check ===")
    inv_path = REPO_ROOT / "docs" / "component-inventory.json"
    if not inv_path.exists():
        print(f"FAIL: Missing {inv_path}")
        return False
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    listed = {c["path"] for c in inv.get("components", [])}

    discovered: set[str] = set()
    for rel in _tracked_files():
        parts = rel.split("/")
        if len(parts) == 1 or parts[-1] == ".gitkeep":
            continue
        if parts[0] in ("apps", "compatibility", "core", "desktop", "packaging") and len(parts) > 2:
            discovered.add("/".join(parts[:2]))
        elif parts[0].startswith("."):
            continue
        else:
            discovered.add(parts[0])

    missing = sorted(discovered - listed)
    if missing:
        print(f"FAIL: Unclassified component directories: {', '.join(missing)}")
        return False
    print(f"PASS: Component inventory covers all {len(discovered)} component trees")
    return True


def check_qml_backend_tests() -> bool:
    print("\n=== Dashboard QML backend tests ===")
    runtime = REPO_ROOT / ".local" / "dashboard-runtime"
    glue_dir = REPO_ROOT / "desktop" / "dashboard" / "port" / "captured" / "glue"
    if not runtime.exists():
        print(f"SKIP: {runtime} not prepared (run scripts/import-dashboard.py prepare first)")
        return True
    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["PYTHONPATH"] = f"{glue_dir}{os.pathsep}{env.get('PYTHONPATH', '')}".rstrip(os.pathsep)
    ok = True
    for script in ("test-backend.py", "test-process.py", "test-shares.py"):
        path = glue_dir / script
        if path.exists():
            ok = _run_step(f"QML glue: {script}", [sys.executable, str(path)], env=env, cwd=runtime) and ok
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run SunQuestOS CI verification checks.")
    parser.add_argument(
        "--with-qml-tests",
        action="store_true",
        help="Also run headless QML backend tests if .local/dashboard-runtime exists.",
    )
    args = parser.parse_args(argv)

    py = sys.executable
    results = [
        _run_step("Unit tests", [py, "-B", "-m", "unittest", "discover", "-s", "tests"]),
        _run_step("Learner import check", [py, "scripts/check-learner-imports.py"]),
        _run_step("Avatar config check", [py, "scripts/check-avatar-config.py"]),
        check_python_ast(),
        check_shell_syntax(),
        check_lua_syntax(),
        check_json_files(),
        check_component_inventory(),
        _run_step("git diff --check", ["git", "-c", "core.whitespace=cr-at-eol", "diff", "--check"]),
    ]
    if args.with_qml_tests:
        results.append(check_qml_backend_tests())

    passed = sum(1 for r in results if r)
    failed = len(results) - passed
    print(f"\n=== Summary: {passed}/{len(results)} checks passed, {failed} failed ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
