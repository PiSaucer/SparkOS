# SunQuestOS — Project Completion Roadmap

**Review baseline:** `main` at [`b38084c1195f5c8356f5c4d7c9d72e1a977df957`](https://github.com/PiSaucer/SunQuestOS/commit/b38084c1195f5c8356f5c4d7c9d72e1a977df957), 2026-12-23.
**Primary target:** Raspberry Pi 5 (4 GB), ARM64, Raspberry Pi OS / Debian 13 Trixie, Labwc/Wayland, Python 3.13, GTK 3, Qt 5/6, LÖVE 11.x, PipeWire, and NetworkManager.
**Release objective:** an installable, reproducible, maintainable, offline-first educational operating system, with optional network services and extensible learning modules.

This roadmap preserves the project principles in [AGENTS.md](AGENTS.md) and tracks **verified progress** plus **remaining work** organized into milestones and sprints. It supersedes earlier placeholder descriptions without claiming unverified software is complete.

---

## Overall Progress Snapshot

- **Completed foundations (done in repo):**
  - Monorepo imported with pinned upstream commits ([docs/upstream-sources.md](docs/upstream-sources.md)).
  - Shared Python 3 `ProfileStore`, `accounts.py`, `environment.py`, and `fonts.py` under `src/sunquestos_core/`.
  - Offline GTK 3 Profile (`Character`, `Badges`, `Account`), Character Creator, and PolicyKit-backed display name / password flows.
  - Standalone `scripts/run-dashboard.py` with `--help`, `--prepare-only`, `--rebuild`, `--standalone`, 34 loaded apps (WhatsApp & Kano World hidden), Pi Control Centre (`rpcc`) settings launcher, **Desktop Mode** label, Maximized mode (Pi taskbar visible), QML deprecation fixes, and zero `kano-recovery` references outside `AGENTS.md`.
  - Credits restored with Python 3 integer-division/curses fixes and `120×36` terminal geometry.
  - Initial APT package manifest created at [image/packages.txt](image/packages.txt).
  - Welcome / first-run flow (`scripts/run-welcome.py`) and Terminal Quest `ProfileStore` adapter.
  - Documentation populated (`README.md`, `docs/architecture.md`, `docs/development.md`, `docs/compatibility.md`, `docs/licensing.md`, `docs/upstream-sources.md`, `THIRD_PARTY_NOTICES.md`) with Generative AI disclosure.
- **Active sprint focus:** All 10 sprints' code/tooling/docs/skeletons complete (Sprints 1–2 fully verified; Sprints 3–10 have remaining live Pi 5 hardware, packaging build, image flash, and release sign-off gates).
- **Release status:** Developer Alpha in progress — not yet a standalone installable Pi 5 image.

---

## Legend & Working Rules

- **P0** — Release blocker or foundational work; do before dependent tasks.
- **P1** — Required for the supported 1.0 feature set.
- **P2** — Expansion, additional platforms, or optional compatibility after the stable core.
- **Evidence rule:** Check a box `[x]` only with a commit, exact test command/result, hardware/OS version, and known limitations. A successful import is not proof of interactive functionality.
- **Offline rule:** Core learning must never require internet access or a Kano World account.
- **Safety rule:** Work inside `~/Projects/SunQuestOS`; keep generated runtimes and test homes under `.local/`; never commit learner data, secrets, or unreviewed images.

---

## Release Gates

- **Developer Alpha** — M0/M1 baseline, clear runtime dependencies, no fake behavior, documented blockers.
- **Learner Alpha** — M2 offline experience fully tested, M3 supported games work, no unsafe account path.
- **Educational Beta** — M3/M4/M5 verified apps and desktop, module/package installation, clear optional feature scope.
- **Image Preview** — M6/M7 package and Pi 5 image gates, documented limitations, reviewed artifacts only.
- **1.0 Stable** — M0–M9 completed for agreed supported scope; signed updates/recovery, test matrix, licensing/security, and approved exceptions.
- **Subsequent Releases (1.x+)** — M10 independently validated optional modules/platforms with zero core regressions.

---

## Repository Audit Snapshot (Baseline `b38084c11`)

- **Tracked files scanned:** 6,220 (122.5 MB) — 3,558 UTF-8 text files (1,169,811 lines) and 2,662 binary/asset files.
- **Python 3.12 AST scan:** 706 Python files scanned; **56 legacy parse failures** (`core/profiles`: 15, `core/settings`: 17, `core/toolset`: 12, `core/updater`: 9, `desktop/manager`: 2, `desktop/shell`: 1).
- **JSON scan:** 480 JSON files scanned; 3 strict parse failures (including Make Art's `es-AR/worlds/basic/breakfast.json` line 196 and comment-containing `tsconfig.json`).
- **Baseline unit tests (`python3 -B -m unittest discover -s tests`):** 51 discovered, 44 passed, 7 errored on missing `dbus`/`gi` in that review environment, 0 assertion failures.

### Key Top-Level Areas

- `apps/credits` (33 files) — Restored Python 3 terminal credits, launcher & curses fixes verified.
- `apps/flappy-judoka` (47 files) — LÖVE game with shared score integration; full gameplay validation needed.
- `apps/make-art` (1,822 files) — Historical JS/CoffeeScript/Flask app; loopback static launcher only, safe local backend pending.
- `apps/make-pong` (68 files) — Upstream app plus Qt 6 WebEngine port glue & 8 patches; depends on ignored runtime.
- `apps/make-snake` (52 files) — Python 3 terminal game/editor; launcher present, local projects & progression unverified.
- `apps/pong` (28 files) — LÖVE game with shared portrait and completed-match result.
- `apps/story-mode` (280 files) — LÖVE overworld, maps, dialogues, quests, and supervisor; partial app integration.
- `apps/terminal-quest` (603 files) — Python 3 fork, GTK/VTE UI, `ProfileStore` adapter, bundled legacy Nano.
- `compatibility/` (11 files) — Local `kano_content`/`kano_i18n`, `kano-profile-cli`, Lua bridge.
- `core/profiles` (1,114 files) — Original GTK 3 GUI, avatar engine, progression rules, legacy cloud/tracker scripts.
- `core/settings` (295 files) — Legacy GTK settings, Wi-Fi, boot config; dashboard now launches `rpcc`.
- `core/toolset` (229 files) — Legacy helpers, GTK widgets, C/C++ libraries, uinput/launcher code.
- `core/updater` (263 files) — Legacy APT/update UI, recovery, and filesystem tools (disabled).
- `desktop/dashboard` — PyQt5 backend, tracked `share/` assets, 13 patches, manifest, desktop entry, standalone runner.
- `desktop/first-run` (304 files) — GTK welcome workflow, per-user `--first-run` launcher & autostart template.
- `desktop/manager` (62 files) — Legacy X11 C++ `kdesk` manager.
- `desktop/shell` (909 files) — Legacy LXDE configs, wallpapers, animations, systemd, PAM files.
- `image/` — `packages.txt` started; `pi-gen/` skeleton pending.
- `modules/` — Six module placeholder directories (`.gitkeep` only).
- `packaging/` — Legacy `kano-os` reference and empty `packaging/debian/`.
- `src/` — Shared native `sunquestos_core` (`profiles.py`, `accounts.py`, `environment.py`, `fonts.py`).
- `scripts/` — Launchers, importers, account migration, diagnostics.
- `tests/` — 12 Python test modules.

### Priority Findings Driving Sprint Order

- **F01 (P0)** — Make Pong and optional Dashboard `.local/` capture still need deterministic baseline rebuilders and clean-clone tests.
- **F02 (P0/P1)** — `run-make-art.py` only serves static files; source-based build and safe local save/load/XP API backend needed.
- **F03 (P0)** — Audit `ProfileStore` whole-file overwrite semantics (`set_app_state`), Linux identity authority, and legacy writer concurrency.
- **F04 (P0)** — Make avatar final asset publishing atomic/recoverable and repair missing/corrupt assets even when config is unchanged.
- **F05 (P0)** — Harden `scripts/rename-learner.py` partial-failure recovery, autologin variants, and GUI PolicyKit testing.
- **F06 (P1)** — Replace placeholder `updates.py`/`notifications.py` and `PENDING` catalog items with real services or honest unavailable messages.
- **F07 (P0)** — Consolidate app launching into one installed registry (fix duplicate Adventure branch in `commands.py`, remove hardcoded `.venv` assumption for Terminal Quest).
- **F08 (P1)** — Inventory Story Mode NPC launch triggers beyond Make Pong, Pong, and Flappy Judoka (e.g., Make Art, Make Minecraft).
- **F09 (P0)** — Replace Terminal Quest's `distutils` `setup.py` and bundled legacy `nano-2.2.6/src/nano` binary; resolve namespace shadowing.
- **F10 (P0/P1)** — Port or quarantine the 56 legacy Python AST parse failures.
- **F11 (P1)** — Fix malformed strict JSON in Make Art's `es-AR/worlds/basic/breakfast.json` (line 196).
- **F12 (P0)** — Implement real `packaging/debian/` and `image/pi-gen/` deliverables beyond developer launchers.
- **F13 (P0)** — Keep docs, `AGENTS.md`, and verification records synchronized with actual code.
- **F14 (P0)** — Constrain Make Art's legacy `kano_draw/server.py` save/load paths to learner root with origin/CSRF validation before enabling.
- **F15 (P0)** — Define execution boundaries and durable learner storage for Make Pong's generated Python runner.
- **F16 (P0)** — Do not install legacy shell/settings/updater scripts wholesale; audit every privileged script individually.

---

## Sprint Plan

### Sprint 1 — Baseline, Tooling, CI & Dashboard Polish (M0) `[COMPLETE]`

**Goal:** Reproducible test environment, clean standalone developer dashboard, and CI checks.

- [x] **M0.7a** — Populate `README.md`, `ROADMAP.md`, `docs/architecture.md`, `docs/development.md`, `docs/compatibility.md`, `docs/licensing.md`, `docs/upstream-sources.md`, and `THIRD_PARTY_NOTICES.md` with Generative AI disclosure.
- [x] **M0.7b** — Start APT package manifest at `image/packages.txt` for offline image builder.
- [x] **S1.1** — Make `scripts/run-dashboard.py` standalone with `--help`/`--prepare-only`/`--rebuild`/`--standalone`, fix QML `Connections` warnings, switch settings to `rpcc`, rename Classic Mode to Desktop Mode, show Pi taskbar (`Maximized`), fix `clouds` wallpaper, and hide WhatsApp/Kano World.
- [x] **S1.2** — Fix Credits Python 3 float division, curses refresh/erase, `PYTHONPATH`, and `120×36` terminal geometry.
- [x] **S1.3** — Remove `kano-recovery` references from scripts, patches, and docs (leaving only `AGENTS.md`).
- [x] **M0.1 / P0** — Document reproducible bootstrap commands, system-Python vs venv policy for `dbus`/`gi`, and Wayland/offscreen test setup in `docs/development.md`.
- [x] **M0.2 / P0** — Add read-only preflight script `scripts/doctor.py` (verified: 27 OK, 3 WARN, 0 missing required).
- [x] **M0.3 / P0** — Add local/CI runner `scripts/check-ci.py` and `.github/workflows/ci.yml` (verified: `9/9 checks passed, 0 failed`; optional `--with-qml-tests`).
- [x] **M0.4 / P0** — Create machine-readable component inventory at `docs/component-inventory.json` (verified by CI coverage check across all 25 component trees).
- [x] **M0.5 / P0** — Explicitly quarantine all 56 legacy Python AST parse failures in `docs/legacy-python-quarantine.json` and enforce zero new failures in `scripts/check-ci.py` (F10).
- [x] **M0.6 / P0** — Run `gitleaks` secret scan (0 leaks with `.gitleaksignore`), document dependency/APT audit and license review in `docs/security-and-license-audit.md`.

**Sprint Exit Gate:** Passed — `python3 scripts/check-ci.py` runs all 9 root checks cleanly with zero failures; `scripts/doctor.py --strict` exits 0; `gitleaks` reports 0 leaks; all tracked trees classified.

---

### Sprint 2 — Runtime Reproducibility & Shared Compatibility (M1) `[COMPLETE]`

**Goal:** Deterministic, non-destructive runtime builders and unified launcher contracts.

- [x] **M1.1 / P0** — Hardened `scripts/import-dashboard.py` with atomic temp-file + `os.replace()` writes, hash verification, and symlink-escape rejection in `copy_resources()` and `sync()`.
- [x] **M1.2 / P0** — Audited all 13 tracked QML/JSON patches and 19 glue entries (`docs/dashboard-audit.md`); removed duplicate `adventure` branch in `commands.py` and updated `manifest.json` SHA-256.
- [x] **M1.3 / P0** — Separated local recovery capture (`.local/dashboard-runtime/`) from configurable clean installed runtime via `SUNQUESTOS_RUNTIME_DIR` (`docs/dashboard-audit.md`).
- [x] **M1.4 / P0** — Extended `scripts/import-make-pong.py` with `prepare --source <dir>` atomic staged rebuild, `checked()` path/symlink safety, and `apply_patches_and_glue()`.
- [x] **M1.5 / P0** — Moved Make Pong learner projects out of runtime dir to `$XDG_DATA_HOME/sunquestos/make-pong/Pong-content` with non-destructive legacy migration (`apps/make-pong/port/captured/sunquest_backend.py`).
- [x] **M1.6 / P0** — Added patch-replay and importer regression tests in `tests/test_sprint2_compat.py`.
- [x] **M1.7 / P0** — Classified `core/toolset` subdirectories and retirement dispositions (`docs/toolset-audit.md`).
- [x] **M1.8 / P0** — Hardened `compatibility/bin/kano-profile-cli` identifier validation and `compatibility/lua/profile.lua` quoting, NUL rejection, and missing-env handling.
- [x] **M1.9 / P1** — Verified `compatibility/learner` (`kano_i18n`, `kano_content`) missing locale fallback and `MultiPathSearch` invalid-path handling (`tests/test_sprint2_compat.py`).
- [x] **M1.10 / P0** — Consolidated allowlisted app launching into `src/sunquestos_core/apps.py` and refactored `desktop/dashboard/port/captured/glue/backend/commands.py` to delegate to it.
- [x] **M1.11 / P0** — Documented learner-generated code execution boundaries and enforced controls (`docs/execution-policy.md`).
- [x] **M1.12 / P1** — Evaluated `kano-keys-pressed`, `kano-launcher`, and `uinput` on `aarch64` (`docs/toolset-audit.md`).

**Sprint Exit Gate:** Passed — `python3 scripts/check-ci.py` exits 0 (`68` unit tests, `9/9` checks passed); importers enforce atomic staging and symlink checks; app launching is consolidated under `src/sunquestos_core/apps.py`.

---

### Sprint 3 — Offline Learner Experience & Account Hardening (M2) `[CODE COMPLETE / HARDWARE VERIFICATION PENDING]`

**Goal:** Bulletproof offline identity, accounts, avatar saving, XP, and projects on Raspberry Pi 5.

- [x] **M2.1 / P0** — Audited `ProfileStore` and legacy `kano_profile` writers (`docs/learner-hardening-audit.md`); documented `flock`/atomic replace semantics and `set_app_state()` merge guidance.
- [x] **M2.2 / P0** — Verified authoritative Linux UID/login/GECOS identity handling in `src/sunquestos_core/accounts.py` (`docs/learner-hardening-audit.md`).
- [x] **M2.3 / P0** — Added versioned `export_backup()` / `import_backup()` (non-destructive merge & restore, schema validation) to `src/sunquestos_core/profiles.py`.
- [x] **M2.4 / P0** — Added fault-injection tests (corrupt JSON, non-object JSON, simulated `ENOSPC` interrupted replace, cross-process `flock` concurrency) in `tests/test_sprint3_learner.py`.
- [ ] **M2.5 / P0** — Complete graphical Pi verification of PolicyKit prompts, `chfn`, `passwd`, admin reset, and SSH login.
- [x] **M2.6 / P0** — Hardened `scripts/rename-learner.py` with `/etc/lightdm/lightdm.conf.d/*.conf` drop-in support and `--rollback-plan` (tested in `tests/test_sprint3_learner.py`).
- [x] **M2.7 / P0** — Documented trusted authorization helper policy (no blanket passwordless sudo, no root execution of user-writable checkouts) in `docs/learner-hardening-audit.md`.
- [x] **M2.8 / P1** — Documented learner/user switching and safe account creation/backup workflows in `docs/learner-hardening-audit.md`.
- [ ] **M2.9 / P0** — Make `kano_avatar` asset staging/validation/publication atomic; repair missing images even when config is unchanged.
- [ ] **M2.10 / P1** — Verify all avatar categories/sprites across Dashboard, Profile, Story Mode, and Pong with cache-busting refresh.
- [ ] **M2.11 / P1** — Polish keyboard navigation, focus, scaling, accessibility labels, and error states in Profile UI.
- [x] **M2.12 / P0** — Extracted deterministic, headless progression service `src/sunquestos_core/progression.py` using original `rules/xp.json` and `rules/levels.json` (tested in `tests/test_sprint3_learner.py`).
- [ ] **M2.13 / P1** — Verify identical XP/levels across Dashboard ring, Profile, Story Mode, and game CLI.
- [x] **M2.14 / P1** — Expanded `core/profiles/kano_profile_gui/projects.py` with path-traversal/symlink-safe `resolve_project_path()`, `export_project()`, and `delete_project()` (tested in `tests/test_sprint3_learner.py`).
- [x] **M2.15 / P1** — Added bounded offline achievement event queue (`record_achievement_event()` / `list_achievement_events()`) in `src/sunquestos_core/profiles.py`; legacy cloud/tracker/login daemons remain quarantined.
- [ ] **M2.16 / P0** — Complete full 14-step `AGENTS.md` offline learner acceptance run on Pi 5 and record evidence.

**Sprint Exit Gate:** Headless/code items verified (`python3 scripts/check-ci.py`: 80 tests OK, 9/9 checks passed). Live Pi 5 hardware items (M2.5, M2.9, M2.10, M2.11, M2.13 GUI, M2.16) remain open until tested on a Wayland desktop.

---

### Sprint 4 — Story Mode & Core Games (M3) `[CODE COMPLETE / GAMEPLAY VERIFICATION PENDING]`

**Goal:** End-to-end playable Story Mode, Pong, Make Pong, and Flappy Judoka with accurate progression.

- [x] **M3.1 / P0** — Inventoried all 54 maps, 14 quests, 50 dialogue files, and 7 legacy `os.execute`/`io.popen` call sites (`docs/story-mode-inventory.md`).
- [x] **M3.2 / P1** — Hardened `scripts/run-story-mode.py` supervisor (`--check`, `MAX_CONSECUTIVE_FAILURES = 3` loop protection, `KeyboardInterrupt` cleanup, request-file unlink; tested in `tests/test_sprint4_story_mode.py`).
- [ ] **M3.3 / P1** — Play through reachable maps/regions (SD Beach, Terminal Forest, map/codex) and verify save migration.
- [ ] **M3.4 / P1** — Verify Pong input, physics, rematch, completed-only score saving, avatar sprite, and audio.
- [ ] **M3.5 / P1** — Complete all 16 Make Pong lessons, save/reopen/export, runner isolation, and XP sync.
- [ ] **M3.6 / P1** — Verify Flappy Judoka gameplay, monotonic high-score saving, and Story Mode return.
- [x] **M3.7 / P1** — Mapped unintegrated apps (`make-art`/`kano-draw`, `make-minecraft`/`hack-minecraft`, `make-snake`, `terminal-quest`) to explicit honest unavailable messages in `scripts/run-story-mode.py` (`docs/story-mode-inventory.md`).
- [ ] **M3.8 / P1** — Test clean profile start, corrupt save recovery, power-loss resilience, 720p/1080p, and Pi 5 performance offline.

**Sprint Exit Gate:** Supervisor, inventory, unavailable-app messaging, and minigame score rules verified (`python3 scripts/check-ci.py`: 87 tests OK, 9/9 checks passed). Live gameplay playthroughs (M3.3–M3.6, M3.8) remain pending on Pi 5 hardware.

---

### Sprint 5 — Educational Applications (M4) `[CODE COMPLETE / INTERACTIVE VERIFICATION PENDING]`

**Goal:** Complete offline creation, saving, loading, and progression across Make Art, Make Snake, Terminal Quest, Credits, and Adventure.

- [x] **M4.1 / P0** — Fixed malformed strict JSON in both `es-AR/worlds/basic/breakfast.json` copies (F11); removed from CI exception list (`481` valid JSON files, only `tsconfig.json` JSONC remains).
- [x] **M4.2 / P0** — Added safe loopback-only Make Art local API (`/api/sunquestos/health`, `/drawings`) in `scripts/run-make-art.py` with path containment, `.draw` allowlist, atomic writes, loopback `Origin` check, and CSRF token verification (F14).
- [ ] **M4.3 / P1** — Verify Make Art playground, `.draw` save/load, export, and Chromium cleanup offline.
- [x] **M4.4 / P2** — Marked historical Windows/UWP, Terraform, Azure/Jenkins CI, and analytics files archival-only in `apps/make-art/ARCHIVAL.md`.
- [ ] **M4.5 / P1** — Verify Make Snake controls, themes, editor, subprocess safety, and terminal restoration.
- [ ] **M4.6 / P1** — Add local Make Snake export/gallery and `ProfileStore` progression integration.
- [ ] **M4.7 / P0** — Modernize Terminal Quest packaging (`setup.py` → modern build) and replace bundled `nano-2.2.6` binary.
- [x] **M4.8 / P0** — Removed hardcoded Terminal Quest `.venv` requirement in `src/sunquestos_core/apps.py` (falls back to `/usr/bin/python3` when `.venv/bin/python` is absent).
- [ ] **M4.9 / P1** — Consolidate Terminal Quest `kano_profile` adapter without shadowing core modules; re-enable modernized tests.
- [x] **M4.10 / P1** — Replaced fixed world-writable `/tmp/actualText` in `apps/credits/build.py` and `apps/credits/text.py` with `SUNQUESTOS_CREDITS_TEXT` / per-user runtime path.
- [x] **M4.11 / P1** — Verified optional Adventure (`bsdgames`) missing-package message in `tests/test_sprint5_apps.py`.
- [x] **M4.12 / P1** — Verified native desktop app allowlist mappings (`files`, `terminal`, `calculator`, `geany`, `libreoffice`, `tux-paint`, `make-music`) in `tests/test_sprint5_apps.py`.
- [x] **M4.13 / P1** — Added Sprint 5 offline regression tests in `tests/test_sprint5_apps.py` (`python3 scripts/check-ci.py`: 92 tests OK, 9/9 checks passed).

**Sprint Exit Gate:** Core code fixes and offline regression tests verified (`92` unit tests OK, `9/9` CI checks passed). Interactive checks and Terminal Quest packaging (M4.3, M4.5–M4.7, M4.9) remain pending.

---

### Sprint 6 — Desktop, First-Run & Modern Settings (M5) `[CODE COMPLETE / HARDWARE VERIFICATION PENDING]`

**Goal:** Cohesive fresh-user desktop, Labwc integration, and modern hardware settings.

- [x] **M5.1 / P0** — Unified `backend/commands.py` onto `src/sunquestos_core/apps.py` and audited `apps.py`/`process.py` (`docs/desktop-and-settings-audit.md`).
- [x] **M5.2 / P1** — Verified dashboard context wires XP, level, progress, Story Mode preview, and cache-busted avatar (`docs/desktop-and-settings-audit.md`).
- [x] **M5.3 / P1** — Made `backend/networking.py` asynchronous (background daemon thread + Qt signal) with IPv4/IPv6, Ethernet, and Wi-Fi-off handling (tested in `tests/test_sprint6_desktop.py`; `manifest.json` updated).
- [x] **M5.4 / P0** — Verified `backend/power.py` confirmation dialogs, `loginctl`/`systemctl` calls, and denied/cancel handling (`tests/test_sprint6_desktop.py`).
- [ ] **M5.5 / P1** — Finalize Labwc session startup, Desktop Mode switching, shortcuts, notifications, and idle/lock (replace legacy LXDE/X11 globals).
- [x] **M5.6 / P1** — Recorded disposition for legacy C++ `desktop/manager` (`kdesk`): retire/reference-only under Labwc (`docs/desktop-and-settings-audit.md`).
- [ ] **M5.7 / P1** — Verify DPI/scaling, multi-monitor, keyboard-only navigation, and approved themes/wallpapers.
- [x] **M5.8 / P0** — Validated `scripts/run-welcome.py` per-user completion isolation and `sunquestos-welcome.desktop` (`--first-run`, `labwc`) in `tests/test_sprint6_desktop.py`.
- [ ] **M5.9 / P1** — Test all wired welcome stages on hardware; triage remaining legacy stages (blocks, light lab, overscan, etc.).
- [ ] **M5.10 / P1** — Ensure failed Wi-Fi, missing audio, or non-US keyboards never block onboarding.
- [x] **M5.11 / P0** — Documented `core/settings` mapping alongside Raspberry Pi Control Centre (`rpcc`) in `docs/desktop-and-settings-audit.md`.
- [x] **M5.12 / P0** — Documented native Debian Trixie service policy (NetworkManager, BlueZ, PipeWire/WirePlumber, Labwc) and legacy daemon retirement (`docs/desktop-and-settings-audit.md`).
- [x] **M5.13 / P0** — Quarantined legacy Jessie boot-config/overclock/overscan parsers; documented read-only-first/backup/rollback policy for Pi 5 KMS (`docs/desktop-and-settings-audit.md`).
- [ ] **M5.14 / P1** — Complete display, audio, input, locale, timezone, opt-in VNC, and device info flows.
- [x] **M5.15 / P1** — Documented policy prohibiting wholesale installation of legacy parental/udev/systemd/sudo files (`docs/desktop-and-settings-audit.md`).
- [ ] **M5.16 / P1** — Regression test every settings page for denied permissions, malformed config, and reboot persistence.

**Sprint Exit Gate:** Headless backend/audit items verified (`python3 scripts/check-ci.py`: 99 tests OK, 9/9 checks passed). Live Pi 5 desktop/onboarding/settings checks (M5.5, M5.7, M5.9, M5.10, M5.14, M5.16) remain pending.

---

### Sprint 7 — Modules & Debian Packaging (M6) `[SKELETON & DISCOVERY COMPLETE / BUILD & DPKG PENDING]`

**Goal:** Clean Debian installation independent of any developer checkout.

- [x] **M6.1 / P0** — Defined versioned `module.json` manifests under all 6 `modules/` directories (`story-mode`, `pong`, `flappy-judoka`, `make-pong`, `make-snake`, `terminal-quest`).
- [x] **M6.2 / P1** — Implemented local module discovery, enable/disable persistence, dependency checks, and missing-module handling in `src/sunquestos_core/modules.py` (tested in `tests/test_sprints_7_to_10.py`).
- [x] **M6.3 / P0** — Created initial Debian packaging skeleton under `packaging/debian/` (`control`, `changelog`, `rules`, `install`).
- [ ] **M6.4 / P0** — Package with modern Debian ARM64 toolchain and `image/packages.txt` dependencies; no legacy `.so` or Python 2 deps.
- [x] **M6.5 / P0** — Defined immutable `/opt/sunquestos` install layout separated from per-user learner data in `packaging/debian/install`.
- [ ] **M6.6 / P0** — Safe clean-install hooks for autostart, PolicyKit agent, and desktop entries.
- [ ] **M6.7 / P0** — Test `dpkg` install/upgrade/reinstall/remove/offline cache while preserving learner data.
- [ ] **M6.8 / P1** — Generate package SBOMs, copyright manifests, and source bundles.

**Sprint Exit Gate:** Manifests, discovery API, and Debian packaging skeleton verified (`107` tests OK). Full ARM64 `.deb` build and `dpkg` lifecycle testing remain pending.

---

### Sprint 8 — Bootable Raspberry Pi 5 Image (M7) `[SKELETON COMPLETE / BUILD & FLASH PENDING]`

**Goal:** Reproducible, flashable Pi 5 image booting straight into offline SunQuestOS.

- [x] **M7.1 / P0** — Created `image/pi-gen/` stage skeleton referencing Debian 13 Trixie ARM64 and `image/packages.txt`.
- [ ] **M7.2 / P0** — Embed packaged apps, Labwc session, per-user first-run, audio, networking, and zero developer secrets/keys.
- [x] **M7.3 / P0** — Documented secure provisioning requirements (no default password, opt-in SSH/VNC, no dev secrets) in `image/pi-gen/README.md`.
- [ ] **M7.4 / P0** — Add repeatable image build job outputting SHA-256, package/firmware versions, SBOM, and build logs (outside Git).
- [ ] **M7.5 / P0** — Flash spare SD/NVMe media and verify cold offline boot, GPU/Wayland, audio, Wi-Fi/Ethernet, USB, and reboot.
- [ ] **M7.6 / P1** — Run M2–M5 acceptance flows directly from the flashed image and document backup/recovery.
- [ ] **M7.7 / P1** — Measure and record Pi 5 4 GB idle RAM, peak app RAM, boot time, frame rates, and thermals.

**Sprint Exit Gate:** `image/pi-gen/` skeleton present; image build, flashing, cold offline boot, and benchmarks remain pending on spare media.

---

### Sprint 9 — Secure Updates & Recovery (M8) `[DESIGN & VERIFIER COMPLETE / HARDWARE TEST PENDING]`

**Goal:** Signed online and USB/offline updates with safe recovery.

- [x] **M8.1 / P0** — Documented legacy `core/updater` retirement (Debian Jessie repos and partition resizers prohibited) in `docs/updates-and-recovery.md`.
- [x] **M8.2 / P0** — Defined signed APT + offline USB update bundle format (`docs/updates-and-recovery.md`) and implemented `verify_offline_bundle()` in `src/sunquestos_core/updates.py` (tested in `tests/test_sprints_7_to_10.py`).
- [ ] **M8.3 / P0** — Implement authorized, disk/power-checked update transactions that never interrupt active learning.
- [x] **M8.4 / P0** — Documented learner-data preservation and backup/rollback rules in `docs/updates-and-recovery.md`.
- [ ] **M8.5 / P1** — Wire real status/progress/errors into the Dashboard updates backend.
- [ ] **M8.6 / P0** — Fault-inject bad signatures, wrong arch, low disk, and interrupted installs on spare media.
- [ ] **M8.7 / P1** — Verify online + offline bundle upgrade round-trip on Pi 5 with learner projects/avatar/XP intact.

**Sprint Exit Gate:** Offline bundle verifier tested (`wrong_arch`, `bad_hash`, valid bundle). GPG signing, Dashboard wiring, and spare-media upgrade tests remain pending.

---

### Sprint 10 — Security, Legal, Docs & 1.0 Release (M9) `[DOCS COMPLETE / RELEASE SIGN-OFF PENDING]`

**Goal:** Public release qualification across security, licensing, hardware QA, and documentation.

- [x] **M9.1 / P0** — Added threat model at `docs/threat-model.md`.
- [ ] **M9.2 / P0** — Remediate release-blocking security/dependency findings; confirm zero hidden telemetry or leaked secrets.
- [ ] **M9.3 / P0** — Complete full asset-by-asset licensing/redistribution audit (`All rights reserved` carve-outs, trademarks, notices, SBOM).
- [ ] **M9.4 / P0** — Execute full CI + Pi 5 verification matrix and reconcile every README/roadmap claim against evidence.
- [ ] **M9.5 / P1** — Publish user, educator, developer, packaging, module-author, backup/restore, and troubleshooting guides.
- [ ] **M9.6 / P0** — Finalize signed release artifacts, checksums, changelog, and known limitations.
- [x] **M9.7 / P1** — Added `CONTRIBUTING.md` and `SECURITY.md`.

**Sprint Exit Gate:** Threat model, contribution guide, and security policy complete. Release-blocking audit, licensing review, full Pi 5 matrix, and signed artifacts remain pending.

---

### Backlog / Post-1.0 Ecosystem Expansion (M10) `[P2]`

- [ ] **M10.1 / P2** — Kano Code / Make Apps (offline local Blockly-like build, no cloud hosting).
- [ ] **M10.2 / P2** — Hack Minecraft ARM64 educational equivalent (legal, open alternative to 32-bit `minecraft-pi`).
- [ ] **M10.3 / P2** — Pixel Kit, Motion Kit, and Make Light / PowerUp optional hardware modules with simulator fallback.
- [ ] **M10.4 / P2** — Additional vetted open-source educational modules (music, hardware, catalog entries).
- [ ] **M10.5 / P2** — Offline local project gallery / peer export with explicit consent.
- [ ] **M10.6 / P2** — Additional hardware targets beyond Pi 5 (other Pi models, generic ARM64/x86 dev).
- [ ] **M10.7 / P2** — Educator classroom packs and offline deployment workflows.
- [ ] **M10.8 / P2** — Confirm final v1.0 legacy-vs-optional scope with maintainer.

---

## Verification Matrix & Safe Test Commands

- **Dimensions required before 1.0:** clean checkout, unit tests, data/locking/corruption, Linux account/rename/PAM, avatar save/discard/refresh, Story Mode & games, local web/terminal security, Labwc desktop, per-user first-run, Pi 5 4 GB hardware (720p/1080p, audio, Wi-Fi/Ethernet), offline network namespace, `dpkg` lifecycle, flashed image boot, signed online/offline updates, security threat model, and licensing audit.
- **Root test command (once `dbus` and `gi` are installed):**
  ```sh
  python3 -B -m unittest discover -s tests
  python3 scripts/check-learner-imports.py
  python3 scripts/check-avatar-config.py
  git diff --check
  git status --short
  ```
- **Dashboard glue tests** (`test-apps.py`, `test-backend.py`, `test-commands.py`, `test-context.py`, `test-process.py`, `test-shares.py`) live under `desktop/dashboard/port/captured/glue/` and should be wired into CI as an explicit Qt test target.

---

## Definition of Complete (SunQuestOS 1.0)

SunQuestOS 1.0 is complete when an independent user can verify a release, install its packages or flash the Pi 5 image, boot completely offline, create/use a local Linux learner account, complete onboarding, switch between Dashboard and Desktop Mode, configure hardware safely, customize and preserve a character, view real original-rule XP/levels/badges, complete supported learning/game/quest flows, save and reopen creations, restart without data loss, add optional modules, and apply/recover from signed online or offline updates — all without a mandatory cloud account or developer filesystem.
