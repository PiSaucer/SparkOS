# SPDX-License-Identifier: GPL-2.0-only
"""Offline update bundle manifest verification (M8.2, M8.6).

Validates schema, architecture, path containment, symlink rejection, file size,
and SHA-256 checksums for USB/offline SunQuestOS update bundles.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


ALLOWED_ARCHES = frozenset({"arm64", "all"})


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_offline_bundle(bundle_dir: Path | str, expected_arch: str = "arm64") -> dict[str, Any]:
    """Verify an offline update bundle directory and return its manifest.

    Raises ValueError on malformed manifests, wrong architecture, path traversal,
    symlinked payloads, missing files, size mismatches, or SHA-256 mismatches.
    """
    base = Path(bundle_dir).resolve()
    manifest_path = base / "manifest.json"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        raise ValueError("Missing or invalid bundle manifest.json")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Bundle manifest must be a JSON object")
    if data.get("schema_version") != 1:
        raise ValueError(f"Unsupported bundle schema_version: {data.get('schema_version')!r}")
    arch = data.get("architecture")
    if arch not in ALLOWED_ARCHES or (arch != "all" and arch != expected_arch):
        raise ValueError(f"Incompatible bundle architecture: {arch!r} (expected {expected_arch})")
    packages = data.get("packages")
    if not isinstance(packages, list) or not packages:
        raise ValueError("Bundle manifest must list at least one package")

    for entry in packages:
        if not isinstance(entry, dict):
            raise ValueError("Invalid package entry in bundle manifest")
        filename = entry.get("filename")
        expected_hash = entry.get("sha256")
        expected_size = entry.get("size")
        if not isinstance(filename, str) or not filename or "/" in filename or "\\" in filename or ".." in filename:
            raise ValueError(f"Unsafe package filename: {filename!r}")
        if not isinstance(expected_hash, str) or len(expected_hash) != 64:
            raise ValueError(f"Invalid SHA-256 digest for {filename}")
        pkg_path = base / filename
        if pkg_path.is_symlink() or not pkg_path.is_file() or not pkg_path.resolve().is_relative_to(base):
            raise ValueError(f"Missing or unsafe package file: {filename}")
        if expected_size is not None and pkg_path.stat().st_size != int(expected_size):
            raise ValueError(f"Size mismatch for {filename}")
        actual_hash = _sha256(pkg_path)
        if actual_hash != expected_hash.lower():
            raise ValueError(f"SHA-256 mismatch for {filename}")

    return data
