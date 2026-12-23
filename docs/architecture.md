# Architecture Overview

SunQuestOS preserves original Kano OS frontends and educational applications while replacing discontinued cloud services, Python 2 dependencies, and obsolete hardware assumptions with local, reproducible services.

## High-Level Layers

```text
+-----------------------------------------------------------------------+
|  Desktop & Entry Points                                               |
|  - Kano Dashboard (PyQt5 / Qt Quick, .local/dashboard-runtime/)       |
|  - Welcome / First-Run Flow (GTK 3, scripts/run-welcome.py)           |
|  - Profile & Character Creator (GTK 3, scripts/run-profile.py)        |
+-----------------------------------------------------------------------+
|  Educational Apps & Games                                             |
|  - Story Mode Supervisor (scripts/run-story-mode.py, LÖVE 11.x)       |
|  - Make Pong (PyQt6 / Qt WebEngine), Pong, Flappy Judoka (LÖVE 11.x)  |
|  - Terminal Quest (GTK / VTE), Make Art (loopback web), Make Snake    |
|  - Credits (ASCII / terminal)                                         |
+-----------------------------------------------------------------------+
|  Shared Core & Compatibility                                          |
|  - src/sunquestos_core/ (profiles, accounts, environment, fonts)      |
|  - compatibility/bin/kano-profile-cli (CLI adapter for Lua/shell)     |
|  - compatibility/learner/ (local kano_i18n, kano_content shims)       |
+-----------------------------------------------------------------------+
|  Local Persistence & Native OS Services                               |
|  - ~/.kanoprofile/profile/profile.json & apps/<app>/state.json        |
|  - ~/.character-content/ & LÖVE avatar sprite sheets                  |
|  - ~/.init-flow.json (per-user welcome completion flag)               |
|  - Linux accounts (pwd, GECOS, PAM, passwd, chfn, PolicyKit)          |
+-----------------------------------------------------------------------+
```

## Shared Core (`src/sunquestos_core/`)

- `profiles.py` — `ProfileStore`: atomic JSON writes, file locking, preservation of unknown fields, rejection of malformed state, and compatibility with the original `~/.kanoprofile/` schema.
- `accounts.py` — Reads authoritative Linux account identity (`pwd`), GECOS full name, and validates username transitions without touching passwords directly.
- `environment.py` — Builds process-scoped launch environments (`app_environment`) for managed apps without installing system-wide shims.
- `fonts.py` — Loads bundled Bariol / Kano fonts for GTK 3 apps.

## Compatibility Layer (`compatibility/`)

- `compatibility/bin/kano-profile-cli` — Narrow Python 3 CLI interface used by LÖVE/Lua apps (Story Mode, Pong, Flappy Judoka) to read identity, update validated state, and publish avatar sprite sheets.
- `compatibility/learner/kano_i18n/` — Local internationalization shim removing obsolete dependencies.
- `compatibility/learner/kano_content/` — Local content-management shim without hidden network access.

See [Shared Compatibility Services](shared-compatibility.md) for usage and contract details.

## Dashboard Port (`desktop/dashboard/port/captured/`)

The dashboard preserves the original Kano QML interface running on PyQt5 / Qt Quick.

- **Tracked files**: `desktop/dashboard/port/captured/glue/` contains the Python backend (`preview.py`, `backend/apps.py`, `backend/commands.py`, `backend/context.py`, `backend/process.py`, `backend/registry.py`), along with `manifest.json` and source patches.
- **Generated runtime**: `.local/dashboard-runtime/` holds the local OS resources and synced glue code (Git-ignored).
- **Command allowlist**: `backend/commands.py` maps legacy Kano app names via `ALIASES` to allowlisted local launchers, installed `NATIVE_APPS`, `WEB_APPS`, or explicit `PENDING` notices. Arbitrary shell commands from legacy metadata are rejected.
- **Live refresh**: The dashboard uses Qt's `app_state.refresh` signal and timestamped avatar image URLs to invalidate Qt image caching when Profile or Character Creator updates learner state.

## Learner Profile & Offline Identity

- **Primary profile**: `~/.kanoprofile/profile/profile.json`
- **App state**: `~/.kanoprofile/apps/<app>/state.json` (e.g., `make-pong`, `love-minigames`, `kano-overworld`)
- **Character assets**: `~/.character-content/` (`character.png`, `character_circ_plain.png`, `character_circ_ring.png`, `character_inc_env.png`, `character_inc_env_page2.png`, `character_log.json`)
- **Game sprites**: `~/.local/share/love/kanoOverworld/res/images/avatar.png` and `~/.local/share/love/kanoPong/res/images/avatar.png`
- **Progression rules**: Original `xp.json`, `levels.json`, `app_profiles.json`, and `badges/` under `core/profiles/rules/`.

Linux is the authoritative source for login username and display name (GECOS). Passwords are never stored in JSON, settings, logs, or CLI arguments; changes and resets delegate to native `passwd` and PolicyKit.

## Story Mode Supervisor

`scripts/run-story-mode.py` runs Story Mode in a loop and watches a temporary `SUNQUESTOS_LAUNCH_REQUEST` file. When Story Mode requests an allowlisted minigame (`make-pong`, `pong`, or `flappy-judoka`), the supervisor runs that app cleanly, waits for exit, and resumes Story Mode with updated shared profile state.

## Security Boundaries

- Core educational functionality requires no network access or Kano World account.
- Privileged actions (display name change via `chfn`, admin password reset via `passwd`, offline login rename via `scripts/rename-learner.py`) are narrowly scoped and never execute arbitrary code from a learner-writable checkout as root.
- Educational code generated by learners runs with normal user privileges unless an explicit sandbox is introduced in the future.
