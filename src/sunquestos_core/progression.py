# SPDX-License-Identifier: GPL-2.0-only
"""Deterministic, headless Kano progression service (Roadmap M2.12, M2.13).

Reads the original Kano progression tables under core/profiles/rules/
(levels.json and xp.json) with zero GTK, i18n, or network dependencies so the
Dashboard, Profile, Story Mode, and CLI compute identical XP and levels.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

from .profiles import ProfileStore


def default_rules_dir() -> Path:
    env_root = os.environ.get("SUNQUESTOS_ROOT")
    base = Path(env_root).resolve() if env_root else Path(__file__).resolve().parents[2]
    return base / "core" / "profiles" / "rules"


def load_rules(rules_dir: Path | None = None) -> tuple[dict[int, int], dict[str, Any]]:
    directory = Path(rules_dir) if rules_dir is not None else default_rules_dir()
    raw_levels = json.loads((directory / "levels.json").read_text(encoding="utf-8"))
    levels = {int(k): int(v) for k, v in raw_levels.items()}
    xp_rules = json.loads((directory / "xp.json").read_text(encoding="utf-8"))
    return levels, xp_rules


def _numeric_level(value: Any) -> int:
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return max(0, int(value))
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return 0


def app_xp(app: str, state: dict[str, Any], xp_rules: dict[str, Any]) -> int:
    """Compute XP earned in a single app from the original rules/xp.json table."""
    rules = xp_rules.get(app)
    if not isinstance(rules, dict) or not isinstance(state, dict):
        return 0

    total = 0.0

    level_table = rules.get("level")
    if isinstance(level_table, dict):
        completed = _numeric_level(state.get("level", 0))
        for step, reward in level_table.items():
            if str(step).isdigit() and int(step) <= completed:
                total += float(reward)

    groups_table = rules.get("groups")
    saved_groups = state.get("groups")
    if isinstance(groups_table, dict) and isinstance(saved_groups, dict):
        for group_name, step_rewards in groups_table.items():
            if not isinstance(step_rewards, dict):
                continue
            group_val = saved_groups.get(group_name, 0)
            if isinstance(group_val, dict):
                completed = _numeric_level(group_val.get("challengeNo", 0))
            else:
                completed = _numeric_level(group_val)
            for step, reward in step_rewards.items():
                if str(step).isdigit() and int(step) <= completed:
                    total += float(reward)

    multipliers = rules.get("multipliers")
    if isinstance(multipliers, dict):
        for key, factor in multipliers.items():
            raw = state.get(key, 0)
            if isinstance(raw, (int, float)) and not isinstance(raw, bool) and raw > 0:
                total += float(raw) * float(factor)

    return max(0, int(math.floor(total)))


def calculate_xp(store: ProfileStore, rules_dir: Path | None = None) -> int:
    """Compute deterministic total XP across all locally stored app states."""
    _, xp_rules = load_rules(rules_dir)
    total = 0
    for app in store.list_apps():
        total += app_xp(app, store.read_app(app), xp_rules)
    return total


def calculate_level(xp: int, rules_dir: Path | None = None) -> tuple[int, int, int, float]:
    """Return (level, level_min_xp, next_level_xp, progress_ratio) from rules/levels.json."""
    levels, _ = load_rules(rules_dir)
    ordered = sorted(levels.items(), key=lambda pair: pair[0])
    safe_xp = max(0, int(xp))

    current_level, current_min = ordered[0]
    next_min = current_min
    for lvl, threshold in ordered:
        if safe_xp >= threshold:
            current_level = lvl
            current_min = threshold
        else:
            next_min = threshold
            break
    else:
        next_min = current_min

    if next_min <= current_min:
        progress = 1.0
    else:
        progress = min(1.0, max(0.0, (safe_xp - current_min) / (next_min - current_min)))

    return current_level, current_min, next_min, progress


def summary(store: ProfileStore, rules_dir: Path | None = None) -> dict[str, Any]:
    levels, _ = load_rules(rules_dir)
    xp = calculate_xp(store, rules_dir)
    level, min_xp, next_xp, progress = calculate_level(xp, rules_dir)
    return {
        "xp": xp,
        "level": level,
        "level_min_xp": min_xp,
        "next_level_xp": next_xp,
        "progress": progress,
        "max_level": max(levels.keys()),
    }
