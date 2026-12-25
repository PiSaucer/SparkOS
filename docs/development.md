# Development Guide

This guide covers setting up the environment, preparing local runtimes, launching the dashboard and restored applications, testing safely with isolated profiles, and running automated checks.

## Target Environment

- **Hardware**: Raspberry Pi 5 Model B (ARM64)
- **OS**: Raspberry Pi OS based on Debian 13 Trixie
- **Desktop**: Labwc (Wayland)
- **Runtimes**: Python 3.13, GTK 3, PyQt5 / Qt Quick (Dashboard), PyQt6 / Qt WebEngine / WebChannel / Multimedia (Make Pong), LÖVE 11.x, PipeWire, NetworkManager

When installing dependencies, prefer Debian / Raspberry Pi OS packages or per-app virtual environments. Avoid `sudo pip` and do not disable Debian's externally managed Python protections globally.

## Reproducible Bootstrap

On Raspberry Pi OS (Debian 13 Trixie, ARM64), install the system dependencies listed in [image/packages.txt](../image/packages.txt):

```bash
grep -v '^[[:space:]]*#' image/packages.txt | grep -v '^[[:space:]]*$' | xargs sudo apt install -y
```

Verify the environment with the read-only preflight script:

```bash
python3 scripts/doctor.py
```

### System Python vs. Virtual Environment Policy

SunQuestOS relies on native Debian/system Python bindings that are compiled against OS libraries:

- `gi` (PyGObject, GTK 3.0, Vte 2.91)
- `dbus` (`python3-dbus`)
- `PyQt5` (`python3-pyqt5`, Qt Quick, Qt Multimedia)
- `PyQt6` (`python3-pyqt6`, Qt WebEngine, Qt WebChannel, Qt Multimedia)
- `PIL` (`python3-pil`)
- `pygame` (`python3-pygame`)

**Policy:**
- Run root tests, the Dashboard, Profile/Character Creator, Welcome flow, Make Pong, and Story Mode with **system `/usr/bin/python3`** so `dbus`, `gi`, and Qt bindings match the installed OS libraries.
- If you create a virtual environment for isolated Python tooling or an individual app, create it with `--system-site-packages` (e.g. `python3 -m venv --system-site-packages .venv`) rather than attempting to compile PyGObject, `dbus-python`, or PyQt via `pip`.
- Do not install packages with `sudo pip`.

## Wayland Environment (SSH or Headless Shells)

Graphical applications launched over SSH need access to the active Wayland session:

```bash
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export WAYLAND_DISPLAY=wayland-0
export GDK_BACKEND=wayland
export QT_QPA_PLATFORM=wayland
export SDL_VIDEODRIVER=wayland
```

Adjust `WAYLAND_DISPLAY` if your session uses a different socket.

For automated headless/CI tests without a live compositor:

```bash
export QT_QPA_PLATFORM=offscreen
```

`scripts/check-ci.py` runs all non-interactive checks without requiring a display server.

## Starting the Dashboard

### Recommended Launcher

From the repository root:

```bash
python3 scripts/run-dashboard.py
```

`scripts/run-dashboard.py`:

1. Parses CLI flags (`--help`, `--prepare-only`, `--rebuild`, `--standalone`).
2. Sets `SUNQUESTOS_ROOT` to the current checkout path (if not already set).
3. Auto-detects `wayland-0` under `XDG_RUNTIME_DIR` when `WAYLAND_DISPLAY` and `DISPLAY` are unset.
4. Sets `QT_QPA_PLATFORM=wayland` and `SDL_VIDEODRIVER=wayland` when running under Wayland.
5. Uses `.local/dashboard-runtime/` via `scripts/import-dashboard.py run` when present; otherwise auto-builds `.local/dashboard-runtime-repo/` from `desktop/dashboard/share/`, applies the tracked patches, and syncs `desktop/dashboard/port/captured/glue/` before launching `preview.py`.

### Direct Importer Command

You can run the importer directly if your Wayland environment is already configured:

```bash
python3 scripts/import-dashboard.py run
```

### Preparing or Refreshing the Dashboard Runtime

Dashboard files from `kano-dashboard` (including recovered PNG artwork), `kano-qt-sdk`, `kano-app-launcher`, and `kano-widgets` are tracked under `desktop/dashboard/share/` (with each package's `COPYRIGHT` file preserved; see [licensing.md](licensing.md)).

Legacy 32-bit ARM `*.so` plugins (`kano-qt-sdk`) and local-only `kano-app-catalog/*.app` metadata are kept outside Git. The assembled runtime lives under `.local/dashboard-runtime/` (Git-ignored).

To prepare `.local/dashboard-runtime/` from a local port directory:

```bash
python3 scripts/import-dashboard.py prepare --source /path/to/dashboard-port
```

To re-capture tracked glue and patches from a working port source (only when updating the captured port):

```bash
python3 scripts/import-dashboard.py capture \
    --source /path/to/dashboard-port \
    --rootfs /path/to/rootfs
```

> **Important:** Do not make permanent edits directly inside `.local/dashboard-runtime/`. Edit the tracked glue files under `desktop/dashboard/port/captured/glue/` (such as `backend/commands.py`, `backend/context.py`, `backend/process.py`, and `backend/apps.py`) or update the captured patches so changes survive runtime reconstruction.

### Desktop Entry Template

A desktop launcher template is provided at `desktop/dashboard/sunquestos-dashboard.desktop`. It defaults to `/opt/sunquestos/scripts/run-dashboard.py`; adjust the `Exec=` path if installing from another location.

A per-user first-run autostart template is provided at `desktop/first-run/xdg/sunquestos-welcome.desktop`.

## Launching Individual Applications

- **Profile (full window)** — `python3 scripts/run-profile.py --profile`
- **Character Creator** — `python3 scripts/run-profile.py --character-editor`
- **Account Settings** — `python3 scripts/run-profile.py --account-settings`
- **Password Change** — `python3 scripts/run-profile.py --password`
- **Welcome (read-only preview)** — `python3 scripts/run-welcome.py`
- **Welcome (per-user first-run)** — `python3 scripts/run-welcome.py --first-run`
- **Story Mode (with supervisor)** — `python3 scripts/run-story-mode.py`
- **Make Pong (Qt 6 port)** — `python3 scripts/import-make-pong.py run`
- **Make Art (offline loopback server)** — `python3 scripts/run-make-art.py`
- **Make Art (asset/browser check)** — `python3 scripts/run-make-art.py --check`
- **Make Snake** — `python3 scripts/run-make-snake.py --terminal`
- **Credits** — `python3 scripts/run-credits.py --terminal`

Notes:
- **Make Art** serves static `kano-draw` assets from `.local/make-art-runtime/www`, `apps/make-art/www`, or `/usr/share/kano-draw` on `127.0.0.1` and opens Chromium/Firefox in app mode. Pass `--no-browser` to only print the loopback URL.
- **Terminal Quest** is launched from the dashboard using `apps/terminal-quest/.venv/bin/python apps/terminal-quest/bin/linux-story-gui`.
- **Adventure** in the dashboard requires the Debian `bsdgames` package (`adventure` binary).
- **Dashboard `pending` tiles** (`make-apps`, `make-minecraft`, `pixel-kit`, `motion-kit`, `powerup`, `kano-world`, `updater`, `vnc`) are intentionally stubbed with descriptive unavailable messages.
- **Power actions** (`shutdown`, `reboot`, `logout`, etc.) are disabled in the development preview.

## Isolated Profile Testing

Never risk modifying your real learner profile during development tests. Run graphical checks with a temporary `HOME` and XDG directories:

```bash
mkdir -p .local/profile-preview/home
(
    export HOME="$PWD/.local/profile-preview/home"
    export XDG_DATA_HOME="$HOME/.local/share"
    export XDG_CONFIG_HOME="$HOME/.config"
    export XDG_CACHE_HOME="$HOME/.cache"

    python3 scripts/run-profile.py --character-editor
)
```

Verify that all paths written by the code resolve inside the temporary directory rather than using `pwd.getpwuid()` or hardcoded home paths.

## Testing & Diagnostics

Run the full automated test suite:

```bash
python3 -B -m unittest discover -s tests
```

Or run individual test modules:

```bash
python3 tests/test_shared_profiles.py
python3 tests/test_game_profile.py
python3 tests/test_dashboard_import.py
python3 tests/test_make_pong_import.py
python3 tests/test_learner_i18n.py
python3 tests/test_learner_content.py
python3 tests/test_learner_file_locking.py
python3 tests/test_learner_avatar.py
python3 tests/test_learner_profile.py
python3 tests/test_profile_quests_projects.py
python3 tests/test_terminal_quest_profile.py
python3 tests/test_welcome_flow.py
```

Run diagnostic scripts:

```bash
python3 scripts/check-learner-imports.py
python3 scripts/check-avatar-config.py
```

Before committing, verify formatting and tracked state:

```bash
git diff --check
git status --short
```

## Workspace & Recovery Rules

- Perform development inside the `SunQuestOS` repository.
- Keep generated runtimes, temporary previews, and local archives under `.local/` (never commit `.local/`).
- Do not hardcode user-specific home paths (e.g., `/home/asaucer`); use `SUNQUESTOS_ROOT` or `Path(__file__).resolve()`.
