#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Launch the SunQuestOS Kano Dashboard."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPTURED = ROOT / "desktop" / "dashboard" / "port" / "captured"
TRACKED_SHARE = ROOT / "desktop" / "dashboard" / "share"
PREPARED_RUNTIME = ROOT / ".local" / "dashboard-runtime"
STANDALONE_RUNTIME = ROOT / ".local" / "dashboard-runtime-repo"
IMPORT_DASHBOARD = ROOT / "scripts" / "import-dashboard.py"


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _build_env() -> dict:
    env = os.environ.copy()
    sys.path.insert(0, str(ROOT / "src"))
    from sunquestos_core.environment import app_environment

    env = app_environment(ROOT, env)
    env["SUNQUESTOS_ROOT"] = str(ROOT)
    if not env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
        runtime_dir = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
        if (runtime_dir / "wayland-0").is_socket():
            env["XDG_RUNTIME_DIR"] = str(runtime_dir)
            env["WAYLAND_DISPLAY"] = "wayland-0"
    if env.get("WAYLAND_DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "wayland")
        env.setdefault("SDL_VIDEODRIVER", "wayland")
    env.setdefault("SAL_USE_VCLPLUGIN", "gtk3")
    env.setdefault("GTK_A11Y", "none")
    return env


def _sync_standalone_runtime(rebuild: bool = False) -> Path:
    if not TRACKED_SHARE.is_dir():
        raise RuntimeError(f"Missing tracked dashboard share tree: {TRACKED_SHARE}")
    manifest_path = CAPTURED / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError(f"Missing dashboard manifest: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if rebuild and STANDALONE_RUNTIME.exists():
        shutil.rmtree(STANDALONE_RUNTIME)

    if not STANDALONE_RUNTIME.is_dir():
        STANDALONE_RUNTIME.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="dashboard-repo-", dir=STANDALONE_RUNTIME.parent) as temp:
            stage = Path(temp) / "runtime"
            stage.mkdir()
            shutil.copytree(TRACKED_SHARE, stage / "share")
            (stage / "share" / "kano-app-catalog").mkdir(parents=True, exist_ok=True)

            for entry in manifest.get("patches", []):
                target = stage / entry["path"]
                if not target.is_file():
                    continue
                patch_file = CAPTURED / entry["patch"]
                if _sha256(target) == entry["original_sha256"]:
                    with tempfile.TemporaryDirectory(prefix="dashboard-patch-") as ptmp:
                        patched = Path(ptmp) / "patched"
                        subprocess.run(
                            ["patch", "--batch", "--forward", "--output", str(patched), str(target), str(patch_file)],
                            check=True,
                        )
                        target.write_bytes(patched.read_bytes())

            # Apply modern QML/Wayland adjustments for standalone runtime without
            # invalidating the captured importer manifest checksums.
            dash_qml = stage / "share/kano-dashboard/KanoDashboard/dashboard.qml"
            if dash_qml.is_file():
                text = dash_qml.read_text(encoding="utf-8")
                text = text.replace('visibility: "FullScreen"', 'visibility: "Maximized"')
                text = text.replace("'kanux-default'", "'clouds'")
                old_conn = (
                    "        Connections {\n"
                    "            target: app_state\n"
                    "            onFade_in: app_wrapper.show()\n"
                    "            onFade_out: app_wrapper.hide()\n"
                    "            onChange_view: app_wrapper.switch_view()\n"
                    "            onPlay_hover_sound: hover_sound.play()\n"
                    "            onPlay_click_sound: click_sound.play()\n"
                    "            onPlay_open_sound: launch_sound.play()\n"
                    "            onOpen_view: open_view_proc.run()\n"
                    "        }"
                )
                new_conn = (
                    "        Connections {\n"
                    "            target: app_state\n"
                    "            function onFade_in() { app_wrapper.show(); }\n"
                    "            function onFade_out() { app_wrapper.hide(); }\n"
                    "            function onChange_view() { app_wrapper.switch_view(); }\n"
                    "            function onPlay_hover_sound() { hover_sound.play(); }\n"
                    "            function onPlay_click_sound() { click_sound.play(); }\n"
                    "            function onPlay_open_sound() { launch_sound.play(); }\n"
                    "            function onOpen_view() { open_view_proc.run(); }\n"
                    "        }"
                )
                text = text.replace(old_conn, new_conn)
                dash_qml.write_text(text, encoding="utf-8")

            stage.rename(STANDALONE_RUNTIME)

    # Always sync tracked glue so edits under captured/glue/ take effect immediately.
    for entry in manifest.get("glue", []):
        src = CAPTURED / "glue" / entry["path"]
        dst = STANDALONE_RUNTIME / entry["path"]
        if not src.is_file():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    return STANDALONE_RUNTIME


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Launch the SunQuestOS Kano Dashboard."
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Rebuild the standalone .local/dashboard-runtime-repo/ directory from tracked files.",
    )
    parser.add_argument(
        "--prepare-only",
        action="store_true",
        help="Prepare the runtime directory without launching the dashboard UI.",
    )
    parser.add_argument(
        "--standalone",
        action="store_true",
        help="Use the tracked open-source files under desktop/dashboard/share/ even if .local/dashboard-runtime/ exists.",
    )
    args = parser.parse_args(argv)

    env = _build_env()

    if not args.standalone and PREPARED_RUNTIME.is_dir():
        if args.prepare_only:
            print(f"Prepared runtime exists: {PREPARED_RUNTIME}")
            return 0
        return subprocess.call(
            [sys.executable, str(IMPORT_DASHBOARD), "run"],
            cwd=str(ROOT),
            env=env,
        )

    runtime = _sync_standalone_runtime(rebuild=args.rebuild)
    if args.prepare_only:
        print(f"Standalone runtime ready: {runtime}")
        return 0

    print(f"[SunQuestOS] Launching dashboard from {runtime}", flush=True)
    return subprocess.call(
        [sys.executable, str(runtime / "preview.py")],
        cwd=str(runtime),
        env=env,
    )


if __name__ == "__main__":
    raise SystemExit(main())
