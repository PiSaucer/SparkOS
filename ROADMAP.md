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
- **Active sprint focus:** Sprint 1 (Audit Baseline, CI & Test Environment) and Sprint 2 (Runtime Reproducibility & Compatibility).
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

### Sprint 1 — Baseline, Tooling, CI & Dashboard Polish (M0) `[IN PROGRESS]`

**Goal:** Reproducible test environment, clean standalone developer dashboard, and CI checks.

- [x] **M0.7a** — Populate `README.md`, `ROADMAP.md`, `docs/architecture.md`, `docs/development.md`, `docs/compatibility.md`, `docs/licensing.md`, `docs/upstream-sources.md`, and `THIRD_PARTY_NOTICES.md` with Generative AI disclosure.
- [x] **M0.7b** — Start APT package manifest at `image/packages.txt` for offline image builder.
- [x] **S1.1** — Make `scripts/run-dashboard.py` standalone with `--help`/`--prepare-only`/`--rebuild`/`--standalone`, fix QML `Connections` warnings, switch settings to `rpcc`, rename Classic Mode to Desktop Mode, show Pi taskbar (`Maximized`), fix `clouds` wallpaper, and hide WhatsApp/Kano World.
- [x] **S1.2** — Fix Credits Python 3 float division, curses refresh/erase, `PYTHONPATH`, and `120×36` terminal geometry.
- [x] **S1.3** — Remove `kano-recovery` references from scripts, patches, and docs (leaving only `AGENTS.md`).
- [ ] **M0.1 / P0** — Document reproducible bootstrap commands, system-Python vs venv policy for `dbus`/`gi`, and Wayland test setup.
- [ ] **M0.2 / P0** — Add a read-only doctor/preflight script checking Python, GI/VTE, `dbus`, PyQt5/6, Pillow, Pygame, LÖVE, terminal, compositor, and runtime resources.
- [ ] **M0.3 / P0** — Add CI (unit tests, import checks, shell/Lua syntax, JSON schemas, `git diff --check`, QML backend tests).
- [ ] **M0.4 / P0** — Create machine-readable component/file inventory (origin, license status, runtime role, owner, test coverage).
- [ ] **M0.5 / P0** — Resolve or explicitly quarantine all 56 legacy Python AST parse failures (F10).
- [ ] **M0.6 / P0** — Run secret scanning, dependency vulnerability scan, and license review.

**Sprint Exit Gate:** One command runs the full root test suite without missing-dependency errors; CI green; all tracked trees classified.

---

### Sprint 2 — Runtime Reproducibility & Shared Compatibility (M1) `[NEXT]`

**Goal:** Deterministic, non-destructive runtime builders and unified launcher contracts.

- [ ] **M1.1 / P0** — Harden `scripts/import-dashboard.py` with atomic staged rebuilds, hash checks, and symlink-escape rejection.
- [ ] **M1.2 / P0** — Audit all 13 tracked QML/JSON patches and 18 Python dashboard files; remove duplicate Adventure branch in `commands.py`.
- [ ] **M1.3 / P0** — Separate local recovery capture from clean installed runtime layout.
- [ ] **M1.4 / P0** — Extend `scripts/import-make-pong.py` to build cleanly from pinned inputs without a pre-built developer port.
- [ ] **M1.5 / P0** — Move Make Pong learner projects out of runtime dir into durable per-user storage; isolate WebChannel commands/paths.
- [ ] **M1.6 / P0** — Add patch-replay regression tests against representative baselines.
- [ ] **M1.7 / P0** — Classify and prune `core/toolset` (retire tracking, `dhcpcd`/`ifplugd`, X11-only defaults).
- [ ] **M1.8 / P0** — Audit `compatibility/bin/kano-profile-cli` and Lua bridge contracts, quoting, timeouts, and error codes.
- [ ] **M1.9 / P1** — Verify `compatibility/learner` (`kano_i18n`, `kano_content`) locales, missing keys, and invalid paths.
- [ ] **M1.10 / P0** — Consolidate app launching into one allowlisted registry in `src/sunquestos_core/`.
- [ ] **M1.11 / P0** — Define and enforce execution limits/policy for learner-generated Python/JS/shell code.
- [ ] **M1.12 / P1** — Evaluate native C/C++ helpers in `core/toolset` (`kano-keys-pressed`, `kano-launcher`, `uinput`) for ARM64 compilation.

**Sprint Exit Gate:** Fresh checkout with empty `.local/` builds approved runtimes and launches apps from any cwd without hardcoded paths.

---

### Sprint 3 — Offline Learner Experience & Account Hardening (M2) `[PLANNED]`

**Goal:** Bulletproof offline identity, accounts, avatar saving, XP, and projects on Raspberry Pi 5.

- [ ] **M2.1 / P0** — Audit all `ProfileStore` and legacy `kano_profile` writers for lock compatibility, merge semantics, and unknown-field preservation.
- [ ] **M2.2 / P0** — Enforce authoritative Linux UID/login/GECOS identity across initialization, rename, and multi-user sessions.
- [ ] **M2.3 / P0** — Version profile/app schemas; add non-destructive backup/export/import and repair tools.
- [ ] **M2.4 / P0** — Add fault-injection tests (interrupted writes, corrupt JSON, cross-process locking, disk full, permissions).
- [ ] **M2.5 / P0** — Complete graphical Pi verification of PolicyKit prompts, `chfn`, `passwd`, admin reset, and SSH login.
- [ ] **M2.6 / P0** — Harden `scripts/rename-learner.py` for autologin variants, partial-failure recovery, and rollback rehearsal.
- [ ] **M2.7 / P0** — Package trusted authorization helpers (no blanket passwordless sudo, no root execution of user-writable checkouts).
- [ ] **M2.8 / P1** — Design learner/user switching and safe account creation/backup workflows.
- [ ] **M2.9 / P0** — Make `kano_avatar` asset staging/validation/publication atomic; repair missing images even when config is unchanged.
- [ ] **M2.10 / P1** — Verify all avatar categories/sprites across Dashboard, Profile, Story Mode, and Pong with cache-busting refresh.
- [ ] **M2.11 / P1** — Polish keyboard navigation, focus, scaling, accessibility labels, and error states in Profile UI.
- [ ] **M2.12 / P0** — Extract deterministic, headless progression service using original `rules/xp.json`, `levels.json`, `app_profiles.json`, and badges.
- [ ] **M2.13 / P1** — Verify identical XP/levels across Dashboard ring, Profile, Story Mode, and game CLI.
- [ ] **M2.14 / P1** — Expand `kano_profile_gui/projects.py` with safe open/preview/export/delete (path-traversal safe).
- [ ] **M2.15 / P1** — Add local achievements event queue; ensure legacy cloud/tracker/login daemons stay disabled.
- [ ] **M2.16 / P0** — Complete full 14-step `AGENTS.md` offline learner acceptance run on Pi 5 and record evidence.

**Sprint Exit Gate:** All 14 `AGENTS.md` learner targets pass on Pi 5 offline with zero data loss.

---

### Sprint 4 — Story Mode & Core Games (M3) `[PLANNED]`

**Goal:** End-to-end playable Story Mode, Pong, Make Pong, and Flappy Judoka with accurate progression.

- [ ] **M3.1 / P0** — Inventory all Story Mode maps, quests, dialogues, and NPC triggers; replace legacy `os.execute`/`io.popen` calls.
- [ ] **M3.2 / P1** — Harden `scripts/run-story-mode.py` supervisor (crash/cancel/timeout handling, no restart loops, clean audio/display restore).
- [ ] **M3.3 / P1** — Play through reachable maps/regions (SD Beach, Terminal Forest, map/codex) and verify save migration.
- [ ] **M3.4 / P1** — Verify Pong input, physics, rematch, completed-only score saving, avatar sprite, and audio.
- [ ] **M3.5 / P1** — Complete all 16 Make Pong lessons, save/reopen/export, runner isolation, and XP sync.
- [ ] **M3.6 / P1** — Verify Flappy Judoka gameplay, monotonic high-score saving, and Story Mode return.
- [ ] **M3.7 / P1** — Connect validated M4 apps (e.g., Make Art) into Story Mode triggers or show honest unavailable status.
- [ ] **M3.8 / P1** — Test clean profile start, corrupt save recovery, power-loss resilience, 720p/1080p, and Pi 5 performance offline.

**Sprint Exit Gate:** Every supported quest/game loop launches, completes, returns to position, and persists offline.

---

### Sprint 5 — Educational Applications (M4) `[PLANNED]`

**Goal:** Complete offline creation, saving, loading, and progression across Make Art, Make Snake, Terminal Quest, Credits, and Adventure.

- [ ] **M4.1 / P0** — Build Make Art offline deterministically; fix `es-AR/worlds/basic/breakfast.json` (F11) and validate all lessons/locales.
- [ ] **M4.2 / P0** — Add safe loopback-only Make Art local API backend (save/load/XP/wallpaper) fixing F14 path containment & origin/CSRF checks.
- [ ] **M4.3 / P1** — Verify Make Art playground, `.draw` save/load, export, and Chromium cleanup offline.
- [ ] **M4.4 / P2** — Mark historical Windows/UWP/Terraform files archival-only.
- [ ] **M4.5 / P1** — Verify Make Snake controls, themes, editor, subprocess safety, and terminal restoration.
- [ ] **M4.6 / P1** — Add local Make Snake export/gallery and `ProfileStore` progression integration.
- [ ] **M4.7 / P0** — Modernize Terminal Quest packaging (`setup.py` → modern build) and replace bundled `nano-2.2.6` binary.
- [ ] **M4.8 / P0** — Remove hardcoded Terminal Quest `.venv` path from dashboard; isolate lesson workspace from real learner home.
- [ ] **M4.9 / P1** — Consolidate Terminal Quest `kano_profile` adapter without shadowing core modules; re-enable modernized tests.
- [ ] **M4.10 / P1** — Audit Credits sources/attribution and write `/tmp/actualText` safely outside installed assets.
- [ ] **M4.11 / P1** — Validate optional Adventure (`bsdgames`) detection and missing-package messaging.
- [ ] **M4.12 / P1** — Verify native desktop app mappings (`files`, `terminal`, `calculator`, `geany`, `libreoffice`, `tuxpaint`, `sonic-pi`, etc.).
- [ ] **M4.13 / P1** — Add module-level offline regression and save/reopen/restart acceptance tests.

**Sprint Exit Gate:** Every shipped educational tile works offline from a clean install with persistent local creations.

---

### Sprint 6 — Desktop, First-Run & Modern Settings (M5) `[PLANNED]`

**Goal:** Cohesive fresh-user desktop, Labwc integration, and modern hardware settings.

- [ ] **M5.1 / P0** — Refactor dashboard `commands.py`, `apps.py`, and `process.py` onto the unified M1 registry.
- [ ] **M5.2 / P1** — Complete dashboard context (avatar, XP ring, Story Mode preview, audio, shares, notifications, updates).
- [ ] **M5.3 / P1** — Make NetworkManager/Wi-Fi status asynchronous (non-blocking Qt thread; handle IPv6, Ethernet, Wi-Fi off).
- [ ] **M5.4 / P0** — Wire logind/PolicyKit power actions with confirmation dialogs and denied-auth handling.
- [ ] **M5.5 / P1** — Finalize Labwc session startup, Desktop Mode switching, shortcuts, notifications, and idle/lock (replace legacy LXDE/X11 globals).
- [ ] **M5.6 / P1** — Decide disposition of legacy C++ `desktop/manager` (`kdesk`).
- [ ] **M5.7 / P1** — Verify DPI/scaling, multi-monitor, keyboard-only navigation, and approved themes/wallpapers.
- [ ] **M5.8 / P0** — Validate `scripts/run-welcome.py` preview vs per-user `--first-run` and XDG autostart (once per user).
- [ ] **M5.9 / P1** — Test all wired welcome stages on hardware; triage remaining legacy stages (blocks, light lab, overscan, etc.).
- [ ] **M5.10 / P1** — Ensure failed Wi-Fi, missing audio, or non-US keyboards never block onboarding.
- [ ] **M5.11 / P0** — Map and/or port active `core/settings` pages cleanly alongside Raspberry Pi Control Centre (`rpcc`).
- [ ] **M5.12 / P0** — Use native NetworkManager, BlueZ, PipeWire/WirePlumber, and Labwc/Wayland APIs (retire legacy daemons).
- [ ] **M5.13 / P0** — Audit boot config/overclock/overscan parsers for Pi 5 KMS layout (read-only first, backup/rollback on write).
- [ ] **M5.14 / P1** — Complete display, audio, input, locale, timezone, opt-in VNC, and device info flows.
- [ ] **M5.15 / P1** — Review parental/udev/systemd/sudo files; ship only narrowly scoped standard OS policies.
- [ ] **M5.16 / P1** — Regression test every settings page for denied permissions, malformed config, and reboot persistence.

**Sprint Exit Gate:** Fresh user completes offline onboarding, switches smoothly between Dashboard and Desktop Mode, and adjusts hardware settings persistently.

---

### Sprint 7 — Modules & Debian Packaging (M6) `[PLANNED]`

**Goal:** Clean Debian installation independent of any developer checkout.

- [ ] **M6.1 / P0** — Define versioned module manifests under `modules/` for Story Mode, Pong, Flappy Judoka, Make Pong, Make Snake, Terminal Quest, etc.
- [ ] **M6.2 / P1** — Implement local module discovery, enable/disable, dependency checks, and graceful missing-module handling.
- [ ] **M6.3 / P0** — Build real `packaging/debian/` packages/metapackage (core, compatibility, desktop, apps, assets, optional modules).
- [ ] **M6.4 / P0** — Package with modern Debian ARM64 toolchain and `image/packages.txt` dependencies; no legacy `.so` or Python 2 deps.
- [ ] **M6.5 / P0** — Finalize FHS/installed layout (admin-owned immutable app files separated from learner data).
- [ ] **M6.6 / P0** — Safe clean-install hooks for autostart, PolicyKit agent, and desktop entries.
- [ ] **M6.7 / P0** — Test `dpkg` install/upgrade/reinstall/remove/offline cache while preserving learner data.
- [ ] **M6.8 / P1** — Generate package SBOMs, copyright manifests, and source bundles.

**Sprint Exit Gate:** Clean Raspberry Pi OS Trixie ARM64 installs SunQuestOS packages without a Git checkout and preserves learner data across upgrades.

---

### Sprint 8 — Bootable Raspberry Pi 5 Image (M7) `[PLANNED]`

**Goal:** Reproducible, flashable Pi 5 image booting straight into offline SunQuestOS.

- [ ] **M7.1 / P0** — Configure `image/pi-gen/` with pinned Raspberry Pi OS Trixie ARM64 base and `image/packages.txt`.
- [ ] **M7.2 / P0** — Embed packaged apps, Labwc session, per-user first-run, audio, networking, and zero developer secrets/keys.
- [ ] **M7.3 / P0** — Secure initial account provisioning (unique credentials, opt-in SSH/VNC, no default shared password).
- [ ] **M7.4 / P0** — Add repeatable image build job outputting SHA-256, package/firmware versions, SBOM, and build logs (outside Git).
- [ ] **M7.5 / P0** — Flash spare SD/NVMe media and verify cold offline boot, GPU/Wayland, audio, Wi-Fi/Ethernet, USB, and reboot.
- [ ] **M7.6 / P1** — Run M2–M5 acceptance flows directly from the flashed image and document backup/recovery.
- [ ] **M7.7 / P1** — Measure and record Pi 5 4 GB idle RAM, peak app RAM, boot time, frame rates, and thermals.

**Sprint Exit Gate:** Fresh flash boots cleanly to an offline educational desktop with verified checksums and reproducible build inputs.

---

### Sprint 9 — Secure Updates & Recovery (M8) `[PLANNED]`

**Goal:** Signed online and USB/offline updates with safe recovery.

- [ ] **M8.1 / P0** — Audit `core/updater` (reuse only safe concepts; never deploy legacy Jessie repos or partition resizers).
- [ ] **M8.2 / P0** — Design signed APT repo + offline USB update bundle format with pinned trust roots and hash verification.
- [ ] **M8.3 / P0** — Implement authorized, disk/power-checked update transactions that never interrupt active learning.
- [ ] **M8.4 / P0** — Preserve learner state and schema backups across upgrades; document real rollback/recovery steps.
- [ ] **M8.5 / P1** — Wire real status/progress/errors into the Dashboard updates backend.
- [ ] **M8.6 / P0** — Fault-inject bad signatures, wrong arch, low disk, and interrupted installs on spare media.
- [ ] **M8.7 / P1** — Verify online + offline bundle upgrade round-trip on Pi 5 with learner projects/avatar/XP intact.

**Sprint Exit Gate:** Verified signed updates work both online and from offline media with tested recovery and zero learner data loss.

---

### Sprint 10 — Security, Legal, Docs & 1.0 Release (M9) `[PLANNED]`

**Goal:** Public release qualification across security, licensing, hardware QA, and documentation.

- [ ] **M9.1 / P0** — Complete threat model (child account, untrusted code, loopback APIs, privilege boundaries, symlinks, supply chain).
- [ ] **M9.2 / P0** — Remediate release-blocking security/dependency findings; confirm zero hidden telemetry or leaked secrets.
- [ ] **M9.3 / P0** — Complete full asset-by-asset licensing/redistribution audit (`All rights reserved` carve-outs, trademarks, notices, SBOM).
- [ ] **M9.4 / P0** — Execute full CI + Pi 5 verification matrix and reconcile every README/roadmap claim against evidence.
- [ ] **M9.5 / P1** — Publish user, educator, developer, packaging, module-author, backup/restore, and troubleshooting guides.
- [ ] **M9.6 / P0** — Finalize signed release artifacts, checksums, changelog, and known limitations.
- [ ] **M9.7 / P1** — Add issue templates, contribution guide, security reporting policy, and release cadence.

**Sprint Exit Gate:** All P0/P1 gates passed and documented for SunQuestOS 1.0.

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
