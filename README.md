# SunQuestOS

SunQuestOS is an open-source educational operating system dedicated to restoring, modernizing, and extending the original Kano OS experience for modern Raspberry Pi hardware, starting with the Raspberry Pi 5.

Core educational functionality runs entirely offline using local learner profiles and native Linux accounts—no Kano World account or mandatory cloud services are required.

## Project Goals

- Preserve the original Kano interface, artwork, games, progression, and interaction patterns.
- Restore and modernize Kano Dashboard, Profile, Character Creator, Story Mode, and educational apps.
- Support modern Raspberry Pi hardware (Raspberry Pi 5, ARM64, Raspberry Pi OS / Debian 13 Trixie, Labwc Wayland).
- Operate offline for core learning functionality with no Kano World account requirement.
- Preserve local learner profiles, creations, XP, levels, and achievements.
- Keep builds, runtimes, and development workflows reproducible.
- Preserve upstream source history, copyright notices, and attribution.

## Quick Start: Running the Dashboard

From a SunQuestOS checkout on a Raspberry Pi desktop session (or over SSH pointing at an active Wayland session):

```bash
python3 scripts/run-dashboard.py
```

`scripts/run-dashboard.py` supports `--help`, `--prepare-only`, `--rebuild`, and `--standalone`. It automatically configures `SUNQUESTOS_ROOT`, detects `wayland-0` if neither `WAYLAND_DISPLAY` nor `DISPLAY` is set, sets `QT_QPA_PLATFORM=wayland` and `SDL_VIDEODRIVER=wayland`, and launches either:

- `.local/dashboard-runtime/` (when present, via `scripts/import-dashboard.py run`), or
- `.local/dashboard-runtime-repo/` (auto-built from the tracked open-source files under `desktop/dashboard/share/` + `desktop/dashboard/port/captured/`).

### Preparing the Dashboard Runtime (First-Time Setup)

The dashboard files are tracked directly in `desktop/dashboard/share/` (`kano-dashboard`, `kano-qt-sdk`, `kano-app-launcher`, `kano-widgets`), each with its preserved `COPYRIGHT` file (including the recovered `kano-dashboard` PNG artwork; see [Licensing & Redistribution](docs/licensing.md)).

Legacy 32-bit ARM `*.so` plugins from `kano-qt-sdk` and local-only `kano-app-catalog/*.app` metadata are **not** committed to Git. To assemble a complete `.local/dashboard-runtime/` from your own local dashboard port source:

```bash
python3 scripts/import-dashboard.py prepare --source /path/to/dashboard-port
```

See [Development Guide](docs/development.md) for SSH/Wayland environment variables, runtime capture/prepare details, and `.desktop` launcher installation, and [Licensing & Redistribution](docs/licensing.md) for full asset licensing notes.

## Running Restored Applications

All launchers resolve paths dynamically from the repository root:

- **Dashboard** — `python3 scripts/run-dashboard.py`
  PyQt5 / Qt Quick shell; syncs tracked glue into `.local/dashboard-runtime/`.
- **Profile** — `python3 scripts/run-profile.py --profile`
  Full GTK 3 learner profile (Character, Badges, Account).
- **Character Creator** — `python3 scripts/run-profile.py --character-editor`
  Standalone original Kano Character Creator.
- **Account Settings** — `python3 scripts/run-profile.py --account-settings`
  Opens Profile directly on the Account screen.
- **Password Change** — `python3 scripts/run-profile.py --password`
  Focuses Change Password on the Account screen.
- **Welcome (Preview)** — `python3 scripts/run-welcome.py`
  Read-only preview of the offline welcome flow.
- **Welcome (First-Run)** — `python3 scripts/run-welcome.py --first-run`
  Per-user first-run flow tracked in `~/.init-flow.json`.
- **Story Mode** — `python3 scripts/run-story-mode.py`
  LÖVE 11.x overworld with supervisor for Pong, Make Pong, and Flappy Judoka.
- **Make Pong** — `python3 scripts/import-make-pong.py run`
  Python 3 / Qt 6 WebEngine compatibility port.
- **Make Art** — `python3 scripts/run-make-art.py`
  Offline local loopback server + Wayland browser app mode.
- **Make Snake** — `python3 scripts/run-make-snake.py --terminal`
  Python 3 Make Snake launcher (`--terminal` opens in a terminal window).
- **Credits** — `python3 scripts/run-credits.py --terminal`
  Restored Kano OS Credits with SunQuestOS attribution.
- **Pong / Flappy Judoka** — `love .` (inside `apps/pong` or `apps/flappy-judoka`)
  Also launched directly from Dashboard and Story Mode.

## Running Tests

Run the full automated test suite using isolated temporary directories:

```bash
python3 -B -m unittest discover -s tests
```

Diagnostic scripts:

```bash
python3 scripts/check-learner-imports.py
python3 scripts/check-avatar-config.py
```

## Repository Structure

- `apps/` — Educational applications and games (`credits`, `flappy-judoka`, `make-art`, `make-pong`, `make-snake`, `pong`, `story-mode`, `terminal-quest`)
- `core/` — Restored core Kano components (`profiles`, `settings`, `toolset`, `updater`)
- `desktop/` — Dashboard port, first-run welcome flow, desktop manager, and shell assets
- `compatibility/` — Narrow local compatibility shims (`kano-profile-cli`, `kano_i18n`, `kano_content`)
- `src/` — Shared native SunQuestOS core services (`sunquestos_core`)
- `modules/` — Placeholder structure for expandable educational modules
- `image/` — Future OS image generation (`pi-gen`)
- `packaging/` — Packaging templates and legacy Kano packaging reference
- `scripts/` — Launchers, importers, diagnostics, and maintenance utilities
- `tests/` — Automated unit and regression tests
- `docs/` — Project documentation

## Documentation

- [Development Guide](docs/development.md) — Environment setup, dashboard startup, runtime preparation, launchers, and testing
- [Architecture](docs/architecture.md) — Component layout, shared services, and offline-first design
- [Offline Learner Experience](docs/learner-experience.md) — Profile, Character Creator, XP, Linux account migration, Story Mode, and Welcome flow
- [Shared Compatibility Services](docs/shared-compatibility.md) — Shared profile store, CLI adapter, and Lua integration
- [Compatibility Notes](docs/compatibility.md) — Python 3 / GTK 3 / Qt / Wayland status and per-app limitations
- [Licensing & Redistribution](docs/licensing.md) — Upstream notices and asset redistribution guidance
- [Upstream Sources](docs/upstream-sources.md) — Pinned upstream repositories and commits
- [Third-Party Notices](THIRD_PARTY_NOTICES.md) — Retained copyright and license inventory
- [Roadmap](ROADMAP.md) — Completed milestones and upcoming work

## Development Status

SunQuestOS is in active development. The restored Kano Dashboard, offline Profile and Character Creator, Welcome flow, Story Mode supervisor, Make Pong port, Terminal Quest, Make Art, Make Snake, Credits, Pong, and Flappy Judoka are working or wired for local use on Raspberry Pi OS (Debian 13 Trixie / Labwc Wayland). SunQuestOS is not yet a complete, standalone installable OS image; several recovered OS assets remain local-only under `.local/`.

## Licensing & Upstream Attribution

SunQuestOS incorporates open-source code from Kano Computing and community recovery projects alongside new SunQuestOS integration code. Original copyright headers, license texts, and pinned upstream Git commits are preserved.

- [Licensing & Redistribution](docs/licensing.md) — License breakdown, `All rights reserved` carve-outs, and excluded files
- [Upstream Sources](docs/upstream-sources.md) — Upstream Git repositories and pinned commit hashes
- [Third-Party Notices](THIRD_PARTY_NOTICES.md) — Inventory of retained `LICENSE` and `COPYRIGHT` files

## Generative AI Disclosure

Generative AI coding assistants are used during SunQuestOS development to help with Python 2-to-3 modernization, compatibility glue, automated tests, and documentation. All AI-assisted changes are reviewed, tested, and integrated alongside human verification on target hardware.

## Disclaimer

SunQuestOS is an independent community project and is not affiliated with, endorsed by, or sponsored by Kano Computing.
