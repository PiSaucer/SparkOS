#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only environment preflight/doctor script for SunQuestOS.

Checks Python version, GUI/system bindings (GI/GTK/VTE, dbus, PyQt5/6,
Pillow, Pygame), external binaries (LÖVE, luac, terminal, browser, patch,
gitleaks), Wayland/X11 compositor environment, and key repository/runtime
resources. Never modifies files or system state.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent


def _check_python_module(name: str, required: bool, package_hint: str) -> dict[str, Any]:
    try:
        mod = importlib.import_module(name)
        version = getattr(mod, "__version__", None) or getattr(mod, "PYQT_VERSION_STR", None)
        return {
            "name": name,
            "kind": "python-module",
            "status": "ok",
            "required": required,
            "detail": f"installed ({version})" if version else "installed",
            "hint": package_hint,
        }
    except Exception as exc:
        return {
            "name": name,
            "kind": "python-module",
            "status": "missing" if required else "warn",
            "required": required,
            "detail": f"{type(exc).__name__}: {exc}",
            "hint": package_hint,
        }


def _check_gi_namespace(namespace: str, version: str, required: bool, package_hint: str) -> dict[str, Any]:
    label = f"gi:{namespace} {version}"
    try:
        import gi

        gi.require_version(namespace, version)
        importlib.import_module(f"gi.repository.{namespace}")
        return {
            "name": label,
            "kind": "gi-typelib",
            "status": "ok",
            "required": required,
            "detail": "available",
            "hint": package_hint,
        }
    except Exception as exc:
        return {
            "name": label,
            "kind": "gi-typelib",
            "status": "missing" if required else "warn",
            "required": required,
            "detail": f"{type(exc).__name__}: {exc}",
            "hint": package_hint,
        }


def _check_binary(names: tuple[str, ...], label: str, required: bool, package_hint: str) -> dict[str, Any]:
    for name in names:
        path = shutil.which(name)
        if path:
            return {
                "name": label,
                "kind": "binary",
                "status": "ok",
                "required": required,
                "detail": path,
                "hint": package_hint,
            }
    return {
        "name": label,
        "kind": "binary",
        "status": "missing" if required else "warn",
        "required": required,
        "detail": f"not found (tried: {', '.join(names)})",
        "hint": package_hint,
    }


def _check_path(rel_path: str, label: str, required: bool, hint: str) -> dict[str, Any]:
    target = REPO_ROOT / rel_path
    exists = target.exists()
    return {
        "name": label,
        "kind": "resource",
        "status": "ok" if exists else ("missing" if required else "warn"),
        "required": required,
        "detail": str(rel_path) if exists else f"missing: {rel_path}",
        "hint": hint,
    }


def _check_display() -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    xdg_runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    wayland_display = os.environ.get("WAYLAND_DISPLAY")
    display = os.environ.get("DISPLAY")
    socket_path = Path(xdg_runtime) / (wayland_display or "wayland-0")

    if wayland_display:
        detail = f"WAYLAND_DISPLAY={wayland_display} (socket exists: {socket_path.exists()})"
        status = "ok"
    elif socket_path.exists():
        detail = f"WAYLAND_DISPLAY unset, detected socket at {socket_path}"
        status = "ok"
    elif display:
        detail = f"X11 DISPLAY={display}"
        status = "ok"
    else:
        detail = f"no Wayland/X11 session detected (checked {socket_path})"
        status = "warn"

    results.append({
        "name": "display/compositor",
        "kind": "environment",
        "status": status,
        "required": False,
        "detail": detail,
        "hint": "Export WAYLAND_DISPLAY=wayland-0 and XDG_RUNTIME_DIR=/run/user/$(id -u) for GUI apps",
    })
    return results


def run_checks() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    py_ok = sys.version_info >= (3, 11)
    checks.append({
        "name": "python3",
        "kind": "runtime",
        "status": "ok" if py_ok else "missing",
        "required": True,
        "detail": f"{sys.version.split()[0]} ({sys.executable})",
        "hint": "Python 3.11+ required (Raspberry Pi OS Trixie ships 3.13)",
    })

    # Python modules
    checks.extend([
        _check_python_module("gi", True, "apt install python3-gi"),
        _check_python_module("dbus", True, "apt install python3-dbus"),
        _check_python_module("PIL", True, "apt install python3-pil"),
        _check_python_module("PyQt5.QtQuick", True, "apt install python3-pyqt5 python3-pyqt5.qtquick"),
        _check_python_module("PyQt5.QtMultimedia", False, "apt install python3-pyqt5.qtmultimedia"),
        _check_python_module("PyQt6.QtWebEngineWidgets", False, "apt install python3-pyqt6.qtwebengine"),
        _check_python_module("PyQt6.QtWebChannel", False, "apt install python3-pyqt6.qtwebchannel"),
        _check_python_module("PyQt6.QtMultimedia", False, "apt install python3-pyqt6.qtmultimedia"),
        _check_python_module("pygame", False, "apt install python3-pygame"),
    ])

    # GI typelibs
    checks.extend([
        _check_gi_namespace("Gtk", "3.0", True, "apt install gir1.2-gtk-3.0"),
        _check_gi_namespace("Vte", "2.91", False, "apt install gir1.2-vte-2.91"),
    ])

    # External binaries
    checks.extend([
        _check_binary(("love",), "love", True, "apt install love"),
        _check_binary(("luac",), "luac", False, "apt install lua5.3 or lua5.4"),
        _check_binary(("bash",), "bash", True, "standard shell"),
        _check_binary(("patch",), "patch", True, "apt install patch"),
        _check_binary(("lxterminal", "x-terminal-emulator", "kitty", "foot"), "terminal", False, "apt install lxterminal"),
        _check_binary(("chromium", "chromium-browser", "firefox"), "browser", False, "apt install chromium"),
        _check_binary(("gitleaks",), "gitleaks", False, "optional secret scanner"),
    ])

    # Display / compositor
    checks.extend(_check_display())

    # Repository & runtime resources
    checks.extend([
        _check_path("src/sunquestos_core/profiles.py", "shared-profiles-core", True, "core profile store"),
        _check_path("core/profiles/rules/avatar_generator/conf.json", "avatar-config", True, "character generator rules"),
        _check_path("core/profiles/rules/xp.json", "xp-rules", True, "original Kano XP rules"),
        _check_path("core/profiles/rules/levels.json", "levels-rules", True, "original Kano level rules"),
        _check_path("desktop/dashboard/share/kano-dashboard", "dashboard-share", True, "tracked dashboard assets"),
        _check_path("desktop/dashboard/port/captured/glue", "dashboard-glue", True, "tracked dashboard glue"),
        _check_path("apps/story-mode", "story-mode", True, "Story Mode LÖVE app"),
        _check_path(".local/dashboard-runtime", "local-dashboard-runtime", False, "built via scripts/import-dashboard.py or run-dashboard.py"),
        _check_path(".local/make-pong-runtime", "local-make-pong-runtime", False, "built via scripts/import-make-pong.py"),
        _check_path("image/packages.txt", "apt-manifest", True, "APT dependency manifest"),
    ])

    missing_required = [c for c in checks if c["status"] == "missing" and c["required"]]
    warnings = [c for c in checks if c["status"] == "warn"]
    return {
        "repo_root": str(REPO_ROOT),
        "checks": checks,
        "summary": {
            "total": len(checks),
            "ok": sum(1 for c in checks if c["status"] == "ok"),
            "warn": len(warnings),
            "missing_required": len(missing_required),
        },
    }


def _print_text(report: dict[str, Any]) -> None:
    print(f"SunQuestOS Doctor (repo: {report['repo_root']})")
    print("-" * 64)
    for item in report["checks"]:
        tag = {"ok": "OK  ", "warn": "WARN", "missing": "MISS"}[item["status"]]
        req = "*" if item["required"] else " "
        print(f"[{tag}]{req} {item['name']:<28} {item['detail']}")
        if item["status"] != "ok" and item.get("hint"):
            print(f"        hint: {item['hint']}")
    summary = report["summary"]
    print("-" * 64)
    print(
        f"Total: {summary['total']} | OK: {summary['ok']} | "
        f"Warnings: {summary['warn']} | Missing required: {summary['missing_required']}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only preflight check for SunQuestOS.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any required dependency is missing.",
    )
    args = parser.parse_args(argv)

    report = run_checks()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_text(report)

    if args.strict and report["summary"]["missing_required"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
