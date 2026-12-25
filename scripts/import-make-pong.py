#!/usr/bin/env python3
"""Capture an existing Make Pong port without adding recovered assets to Git."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sunquestos_core.environment import app_environment

CAPTURED = ROOT / "apps/make-pong/port/captured"
RUNTIME = ROOT / ".local/make-pong-runtime"
GLUE = ("preview.py", "sunquest_backend.py", "sunquest_transport.py")
RUNTIME_DIRS = ("make-pong", "kano-blocks", "kano-toolset", "kano-media",
                "fonts", "assets", "kano-profile", "user-content")
REQUIRED_DIRS = ("make-pong", "kano-blocks", "kano-toolset")
PATCH_PATHS = (
    "make-pong/pong/index.html",
    "make-pong/pong/src/code.js",
    "make-pong/pong/src/project.js",
    "kano-blocks/src/tooltip.js",
    "kano-blocks/src/stats.js",
    "kano-blocks/src/pointer.js",
    "kano-blocks/src/generated/kano-blocks-dist.js",
    "kano-blocks/src/generated/blockly_compressed.js",
    "kano-toolset/js/backend-api.js",
)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def checked(root, value):
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError(f"Unsafe path: {value}")
    target = root / rel
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes tree: {value}")
    return target


def _atomic_write_bytes(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        raise RuntimeError(f"Refusing to overwrite symlink: {target}")
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", dir=target.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def ignore_backups(directory, names):
    return [name for name in names if
            name in {".git", "__pycache__", ".venv", "node_modules", ".kanoprofile"}
            or name.endswith((".pyc", ".pyo", ".log", ".bak", ".backup", "~", ".swp"))
            or ".pre-" in name or name.endswith(".migrated")]


def check_ignored():
    result = subprocess.run(
        ["git", "check-ignore", "-q", "--", str(RUNTIME.relative_to(ROOT)) + "/"],
        cwd=ROOT, check=False)
    if result.returncode != 0:
        raise RuntimeError("Expected .local/make-pong-runtime/ to be ignored by Git")


def base_file(rootfs, relative):
    candidate = rootfs / "usr/share" / relative
    if candidate.is_file() and candidate.resolve().is_relative_to(rootfs):
        return candidate
    return None


def write_patch(original, modified, relative, output):
    result = subprocess.run(
        ["diff", "-u", "--label", "a/" + relative, "--label", "b/" + relative,
         str(original), str(modified)], capture_output=True, check=False)
    if result.returncode not in (0, 1):
        raise RuntimeError(f"diff failed for {relative}: {result.stderr.decode(errors='replace')}")
    if result.returncode == 1:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(result.stdout)
        return True
    return False


def capture(source, rootfs):
    check_ignored()
    source = source.resolve()
    rootfs = rootfs.resolve()
    if not rootfs.is_dir():
        raise RuntimeError(f"Recovered root filesystem not found: {rootfs}")
    if CAPTURED.exists() or RUNTIME.exists():
        raise RuntimeError("Capture already exists. Refusing to overwrite either source or learner data.")
    for name in GLUE:
        if not (source / name).is_file():
            raise RuntimeError(f"Missing {source / name}")
    for name in REQUIRED_DIRS:
        if not (source / name).is_dir():
            raise RuntimeError(f"Missing {source / name}")
    if not (source / "make-pong/pong/index.html").is_file():
        raise RuntimeError("Make Pong HTML entry point is missing")

    ROOT.joinpath(".local").mkdir(exist_ok=True)
    CAPTURED.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="make-pong-import-", dir=ROOT / ".local") as work:
        work = Path(work)
        runtime = work / "runtime"
        captured = work / "captured"
        runtime.mkdir()
        captured.mkdir()

        # Copy the working runtime and locally generated games, never the entire OS image.
        for name in RUNTIME_DIRS:
            src = source / name
            if src.is_dir():
                shutil.copytree(src, runtime / name, symlinks=True, ignore=ignore_backups)
        for name in GLUE:
            data = (source / name).read_bytes()
            compile(data, name, "exec")
            (captured / name).write_bytes(data)
            (runtime / name).write_bytes(data)

        manifest = {
            "source": "Existing developer Make Pong port on Raspberry Pi OS",
            "baseline": "Locally extracted Kano OS Jessie filesystem",
            "glue": list(GLUE),
            "patches": [],
            "local_only_modified_files": [],
        }
        # Capture all changed text sources for which the recovered package
        # provides a baseline, not just the files seen during debugging.
        candidates = set(PATCH_PATHS)
        for top in REQUIRED_DIRS:
            for path in sorted((runtime / top).rglob("*")):
                if not path.is_symlink() and path.is_file() and path.suffix.lower() in {
                    ".js", ".html", ".css", ".py", ".sh"
                }:
                    candidates.add(path.relative_to(runtime).as_posix())

        for relative in sorted(candidates):
            modified = runtime / relative
            if not modified.is_file():
                print(f"Not present in port: {relative}")
                continue
            if modified.is_symlink() or not modified.resolve().is_relative_to(runtime):
                manifest["local_only_modified_files"].append(relative)
                continue
            original = base_file(rootfs, relative)
            if original is None:
                manifest["local_only_modified_files"].append(relative)
                continue
            original_hash = sha256(original)
            modified_hash = sha256(modified)
            if original_hash == modified_hash:
                continue
            patch = Path("patches") / (relative + ".patch")
            if write_patch(original, modified, relative, captured / patch):
                manifest["patches"].append({
                    "path": relative,
                    "patch": patch.as_posix(),
                    "original_sha256": original_hash,
                    "ported_sha256": modified_hash,
                })

        manifest["local_only_modified_files"] = sorted(set(manifest["local_only_modified_files"]))
        (captured / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

        # Install both trees only after copying and validation have succeeded.
        runtime.rename(RUNTIME)
        try:
            captured.rename(CAPTURED)
        except BaseException:
            RUNTIME.rename(runtime)
            raise

    print(f"Runtime (ignored): {RUNTIME}")
    print(f"Source to review: {CAPTURED}")
    print(f"Captured {len(manifest['patches'])} source patches")
    if manifest["local_only_modified_files"]:
        print("Other new/changed legacy sources retained locally; review manifest.json:")
        for name in manifest["local_only_modified_files"]:
            print("  " + name)
    unknown = sorted(p.name for p in source.iterdir()
                     if p.name not in RUNTIME_DIRS + GLUE
                     and p.name not in ignore_backups(str(source), [p.name]))
    if unknown:
        print("Other top-level files were left in the original port:")
        for name in unknown:
            print("  " + name)
    print("Original port and ~/.kanoprofile were not modified. No files were staged or committed.")


def apply_patches_and_glue(runtime, captured):
    manifest = json.loads((captured / "manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["patches"]:
        relative = entry["path"]
        target = checked(runtime, relative)
        if not target.is_file() or target.is_symlink():
            raise RuntimeError(f"Missing runtime file: {relative}")
        actual = sha256(target)
        if actual == entry["ported_sha256"]:
            continue
        if actual != entry["original_sha256"]:
            raise RuntimeError(f"Unexpected local modification: {relative}. Preserve it before proceeding.")
        patch = checked(captured, entry["patch"])
        with tempfile.TemporaryDirectory(prefix="make-pong-patch-") as temp:
            output = Path(temp) / "patched"
            subprocess.run(
                ["patch", "--batch", "--forward", "--output", str(output), str(target), str(patch)],
                cwd=runtime, check=True)
            data = output.read_bytes()
            if hashlib.sha256(data).hexdigest() != entry["ported_sha256"]:
                raise RuntimeError(f"Patch result did not match captured hash: {relative}")
            _atomic_write_bytes(target, data)
    for name in GLUE:
        src = checked(captured, name)
        data = src.read_bytes()
        compile(data, name, "exec")
        _atomic_write_bytes(checked(runtime, name), data)


def prepare(source):
    """Build .local/make-pong-runtime from a clean baseline directory + tracked patches/glue."""
    check_ignored()
    source = source.resolve()
    if RUNTIME.exists():
        raise RuntimeError("Runtime already exists. Move it aside before preparing.")
    if not (CAPTURED / "manifest.json").is_file():
        raise RuntimeError("Captured Make Pong manifest not found.")
    for name in REQUIRED_DIRS:
        if not (source / name).is_dir():
            raise RuntimeError(f"Missing {name} in baseline source: {source}")
    ROOT.joinpath(".local").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="make-pong-prepare-", dir=ROOT / ".local") as work:
        runtime = Path(work) / "runtime"
        runtime.mkdir()
        for name in RUNTIME_DIRS:
            if name == "user-content":
                continue
            src = source / name
            if src.is_dir():
                shutil.copytree(src, runtime / name, symlinks=True, ignore=ignore_backups)
        apply_patches_and_glue(runtime, CAPTURED)
        runtime.rename(RUNTIME)
    print(f"Prepared Make Pong runtime at {RUNTIME}")


def run():
    check_ignored()
    if not RUNTIME.is_dir() or not CAPTURED.is_dir():
        raise RuntimeError("Run the capture or prepare command first.")
    apply_patches_and_glue(RUNTIME, CAPTURED)

    env = app_environment(ROOT)
    if not env.get("DISPLAY") and not env.get("WAYLAND_DISPLAY"):
        runtime_dir = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
        if (runtime_dir / "wayland-0").is_socket():
            env["XDG_RUNTIME_DIR"] = str(runtime_dir)
            env["WAYLAND_DISPLAY"] = "wayland-0"
    if env.get("WAYLAND_DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "wayland")
    return subprocess.run(
        ["/usr/bin/python3", str(RUNTIME / "preview.py")],
        cwd=RUNTIME, env=env, check=False).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("capture", help="Copy the existing port and record its source changes")
    default = ROOT / ".local" / "make-pong-import"
    imp.add_argument("--source", type=Path, default=default / "make-pong-port")
    imp.add_argument("--rootfs", type=Path, default=default / "rootfs")
    prep = sub.add_parser("prepare", help="Stage runtime from baseline sources + tracked patches/glue")
    prep.add_argument("--source", type=Path, required=True)
    sub.add_parser("run", help="Run the captured port from inside SunQuestOS")
    args = parser.parse_args()
    try:
        if args.command == "capture":
            capture(args.source, args.rootfs)
            return 0
        if args.command == "prepare":
            prepare(args.source)
            return 0
        return run()
    except (OSError, RuntimeError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
