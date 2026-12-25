# Dashboard Port Audit & Runtime Layout (Sprint 2 / M1.2, M1.3)

## Tracked Glue Files (19 entries in `manifest.json`)

- `preview.py` — PyQt5 / Qt Quick entry point.
- `run.sh` — Legacy shell entry point retained for reference.
- `backend/__init__.py` — Package marker.
- `backend/apps.py` — Catalog loader (`kano-app-catalog`).
- `backend/commands.py` — **Refactored (M1.10):** now delegates to `src/sunquestos_core/apps.py`. Duplicate unreachable `adventure` branch removed (M1.2).
- `backend/context.py` — QML root context properties (`kano_profile`, avatar refresh timestamp, settings).
- `backend/networking.py` — Local network status bridge (async refactor tracked in M5.3).
- `backend/notifications.py` — Notification placeholder (tracked in F06).
- `backend/power.py` — Power actions disabled in dev preview (logind/PolicyKit tracked in M5.4).
- `backend/process.py` — Managed subprocess lifecycle for allowlisted commands.
- `backend/registry.py` — QML type registration (`Kano.Process`, `Kano.Apps`, `Kano.Share`, `Notifications`).
- `backend/shares.py` — Local shares model.
- `backend/updates.py` — Update status placeholder (tracked in F06 / M8.5).
- `test-apps.py`, `test-backend.py`, `test-commands.py`, `test-context.py`, `test-process.py`, `test-shares.py` — Headless Qt glue verification scripts (wired via `scripts/check-ci.py --with-qml-tests`).

## Tracked QML / JSON Patches (13 entries in `manifest.json`)

All 13 patches under `desktop/dashboard/port/captured/patches/` have been verified to be well-formed unified diffs (`--- `/`+++ `) with pinned `original_sha256` and `ported_sha256` digests:

1. `share/kano-dashboard/dashboard.json.patch`
2. `share/kano-dashboard/KanoDashboard/dashboard.qml.patch` (flagged in `hardcoded_path_review` — review for install layout in M6)
3. `share/kano-dashboard/KanoDashboard/wallpaper.qml.patch`
4. `share/kano-dashboard/KanoDashboard/Views/Home/content.qml.patch`
5. `share/kano-dashboard/KanoDashboard/Widgets/PowerMenu/power_button.qml.patch`
6. `share/kano-dashboard/KanoDashboard/Widgets/Templates/menu_widget.qml.patch`
7. `share/kano-dashboard/KanoDashboard/Widgets/Templates/raw_process.qml.patch`
8. `share/kano-dashboard/KanoDashboard/Widgets/Templates/switch_mode_process.qml.patch`
9. `share/kano-qt-sdk/Kano/Apps/qmldir.patch`
10. `share/kano-qt-sdk/Kano/Process/qmldir.patch`
11. `share/kano-qt-sdk/Kano/Share/qmldir.patch`
12. `share/kano-dashboard/KanoDashboard/Widgets/UserProgress/avatar.qml.patch`
13. `share/kano-dashboard/KanoDashboard/Widgets/StoryMode/story_mode.qml.patch`

## Recovery Capture vs. Clean Installed Runtime Layout (M1.3)

- **Local recovery capture (development only):** `.local/dashboard-runtime/` (git-ignored). Populated by `scripts/import-dashboard.py capture` or `prepare`. Holds local-only `review_local_only` assets (`share/kano-app-catalog/*.app`).
- **Clean installed / configurable runtime:** Set `SUNQUESTOS_RUNTIME_DIR=/path/to/runtime` (e.g., `/usr/lib/sunquestos/dashboard-runtime` for future Debian packaging in M6) so `scripts/import-dashboard.py` targets an immutable admin-owned runtime rather than `.local/`.
- **Atomic writes & symlink safety (M1.1):** `scripts/import-dashboard.py` validates every symlink target stays within the source/runtime tree, checks `original_sha256` / `ported_sha256`, and writes patched files and glue atomically via temp file + `os.replace()`.
