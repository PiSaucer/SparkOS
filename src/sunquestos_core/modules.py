# SPDX-License-Identifier: GPL-2.0-only
"""Local module discovery, enable/disable state, and dependency checks (M6.1, M6.2)."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = ("schema_version", "id", "name", "version", "category", "entry_path", "dependencies")


def _default_root() -> Path:
    env_root = os.environ.get("SUNQUESTOS_ROOT")
    return Path(env_root).resolve() if env_root else Path(__file__).resolve().parents[2]


def _default_config_path() -> Path:
    cfg_home = os.environ.get("XDG_CONFIG_HOME")
    base = Path(cfg_home) if cfg_home else Path.home() / ".config"
    return base / "sunquestos" / "modules.json"


def _load_state(config_path: Path | None = None) -> dict[str, bool]:
    path = Path(config_path) if config_path is not None else _default_config_path()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    enabled = data.get("enabled", {})
    return {str(k): bool(v) for k, v in enabled.items()} if isinstance(enabled, dict) else {}


def set_module_enabled(module_id: str, enabled: bool, config_path: Path | None = None) -> dict[str, bool]:
    path = Path(config_path) if config_path is not None else _default_config_path()
    state = _load_state(path)
    state[module_id] = bool(enabled)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    payload = json.dumps({"schema_version": 1, "enabled": state}, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".modules-", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return state


def validate_manifest(data: dict[str, Any]) -> list[str]:
    errors = []
    if not isinstance(data, dict):
        return ["Manifest must be a JSON object"]
    for field in REQUIRED_FIELDS:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    if data.get("schema_version") != 1:
        errors.append(f"Unsupported schema_version: {data.get('schema_version')!r}")
    if not isinstance(data.get("dependencies"), list):
        errors.append("dependencies must be a list")
    return errors


def discover_modules(root: Path | None = None, config_path: Path | None = None) -> list[dict[str, Any]]:
    base = Path(root).resolve() if root is not None else _default_root()
    modules_dir = base / "modules"
    if not modules_dir.is_dir():
        return []
    state = _load_state(config_path)
    discovered: list[dict[str, Any]] = []
    for manifest_path in sorted(modules_dir.glob("*/module.json")):
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            discovered.append({
                "id": manifest_path.parent.name,
                "status": "invalid",
                "error": str(exc),
                "enabled": False,
            })
            continue
        errors = validate_manifest(data)
        if errors:
            discovered.append({
                "id": data.get("id", manifest_path.parent.name),
                "status": "invalid",
                "error": "; ".join(errors),
                "enabled": False,
            })
            continue
        entry_exists = (base / data["entry_path"]).exists()
        missing_bins = [
            dep for dep in data.get("dependencies", [])
            if dep in ("love", "python3") and shutil.which(dep) is None
        ]
        mod_id = data["id"]
        discovered.append({
            **data,
            "enabled": state.get(mod_id, True),
            "installed": entry_exists,
            "missing_binaries": missing_bins,
            "status": "ready" if (entry_exists and not missing_bins) else "missing",
        })
    return discovered
