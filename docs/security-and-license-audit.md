# Security, Dependency & License Audit (Sprint 1 / M0.6)

**Date:** 2026-12-23
**Baseline:** `main` (post-`b38084c11`)

## 1. Secret Scanning (`gitleaks`)

Command run:

```bash
gitleaks detect --source . --no-git --gitleaks-ignore-path .gitleaksignore
```

- **Result:** 0 real secrets detected (~70.4 MB scanned).
- **Documented false positives (`.gitleaksignore`):** 3 occurrences of the Raspberry Pi hardware revision constant `RPI_COMPUTE_3_KEY` (board model string, not a credential):
  - `apps/terminal-quest/kano/utils/__init__.py:168`
  - `core/toolset/kano/utils/hardware.py:24`
  - `core/toolset/tests/fixtures/boards.py:27`

## 2. Dependency Vulnerability Review

- SunQuestOS does **not** ship a root `requirements.txt` or `pyproject.toml` pip lockfile for core runtime dependencies; Python bindings (`gi`, `dbus`, `PIL`, `PyQt5`, `PyQt6`, `pygame`) come from **Raspberry Pi OS / Debian 13 Trixie** APT packages listed in [image/packages.txt](../image/packages.txt).
- Security updates for system packages are tracked via Debian Trixie security archives.
- `pip-audit` is not installed in the offline development environment; when app-specific Python virtual environments are introduced in later milestones, run `pip-audit` against their lockfiles as part of CI.
- **Known legacy binaries flagged for removal/replacement (tracked in M4/M6):**
  - `apps/terminal-quest` bundles a legacy `nano-2.2.6` source/binary tree (tracked under F09 / M4.7).
  - Legacy 32-bit ARM `*.so` plugins from `kano-qt-sdk` are excluded from Git (documented in [licensing.md](licensing.md)).

## 3. License & Redistribution Review Summary

Full details live in [licensing.md](licensing.md) and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). Summary of key findings carried into M9.3:

- **SunQuestOS original code (`src/`, `scripts/`, `compatibility/`, `tests/`):** `GPL-2.0-only`.
- **Upstream Kano code:** Primarily `GPL-2+` with original copyright headers and notices preserved.
- **`All rights reserved` carve-outs requiring review before public OS image/installer redistribution:**
  - `desktop/dashboard/share/kano-dashboard/` (49 `*.png` assets)
  - `core/profiles/` (`icon/*`, `media/*`)
  - `desktop/first-run/` (`debian/copyright` marks `Files: *`)
  - `desktop/shell/` (`icons/*`, `wallpapers/*`)
- **Excluded local-only items:** 4 legacy 32-bit ARM `kano-qt-sdk/**/*.so` plugins, `.local/` runtimes, and 16 `share/kano-app-catalog/*.app` files listed under `review_local_only`.
