# Compatibility Notes

SunQuestOS targets modern Raspberry Pi OS (Debian 13 Trixie, ARM64, Labwc Wayland, Python 3.13). Legacy Kano OS components were originally built for Raspbian Jessie/Stretch with Python 2, X11, and older toolkit APIs.

## Current Component Status

- **Kano Dashboard** (`PyQt5 / Qt Quick`) — **Working** (runtime in `.local/`).
  Wayland via `QT_QPA_PLATFORM=wayland`; allowlisted command resolver; live avatar/XP refresh.
- **Kano Profile** (`GTK 3 / Python 3`) — **Working**.
  Preserves 734 × 596 layout and Bariol fonts; adds `Account` screen.
- **Character Creator** (`GTK 3 / Pillow / Python 3`) — **Working**.
  Safe save/discard; publishes game sprites only on save.
- **Welcome / First-Run** (`GTK 3 / Python 3`) — **Working**.
  Wayland-safe `nmcli` Wi-Fi stage replaces legacy X11 `Gtk.Socket`; omits Kano World step.
- **Story Mode** (`LÖVE 11.x / Lua`) — **Working**.
  Managed via `scripts/run-story-mode.py`; publishes discovery % to shared store.
- **Pong / Flappy Judoka** (`LÖVE 11.x / Lua`) — **Working**.
  Uses `compatibility/bin/kano-profile-cli` when launched in managed environment.
- **Make Pong** (`Python 3 / Pygame / PyQt6 WebEngine`) — **Ported**.
  Runtime in `.local/make-pong-runtime/`; cold-start offline & full tutorial checks ongoing.
- **Terminal Quest** (`GTK 3 / VTE / Python 3`) — **Ported**.
  Uses shared `ProfileStore`; launched via `apps/terminal-quest/.venv/bin/python`.
- **Make Art** (`Static web / kano-draw`) — **Wired**.
  Served locally on `127.0.0.1` via `scripts/run-make-art.py` and opened in Chromium/Firefox.
- **Make Snake** (`Python 3 / terminal`) — **Modernized**.
  Launched via `scripts/run-make-snake.py --terminal`.
- **Credits** (`Python 3 / terminal`) — **Restored**.
  Launched via `scripts/run-credits.py --terminal`.
- **Adventure** (`Debian bsdgames`) — **Optional native**.
  Requires `bsdgames` package installed.
- **Kano Code (`make-apps`)** (`Cloud-hosted legacy app`) — **Pending**.
  Offline port not yet available.
- **Hack Minecraft** (`32-bit minecraft-pi`) — **Pending**.
  Requires ARM64 replacement.
- **Hardware Kits** (`pixel-kit`, `motion-kit`, `powerup`) — **Pending**.
  Optional future modules.
- **Kano World / Updater** (`Discontinued cloud services`) — **Disabled / Replaced**.
  Offline local profile replaces Kano World; SunQuestOS updater is planned.

## Common Legacy-to-Modern Adjustments

- **Wayland vs X11**: Set `WAYLAND_DISPLAY`, `GDK_BACKEND=wayland`, `QT_QPA_PLATFORM=wayland`, and `SDL_VIDEODRIVER=wayland`. Avoid legacy X11 `Gtk.Socket` embedding; Chromium launches pass `--ozone-platform=wayland`.
- **Overscan**: Managed Lua apps assume zero overscan on modern displays.
- **Python 2 to Python 3**: Updated print calls, dict iteration (`items()`/`keys()`/`values()`), `range`, string/bytes handling, subprocess output decoding, and modern Pillow/GTK/VTE APIs strictly where needed rather than via blind repo-wide rewrites.
- **Offline Cloud Stubs**: Compatibility layers report discontinued Kano World and legacy update endpoints as unavailable rather than falsely reporting success or connectivity.
- **Terminal Quest**: Uses its own virtual environment (`apps/terminal-quest/.venv/`) for runtime isolation.
- **Power Actions**: Dashboard power actions (`shutdown`, `reboot`, `logout`, etc.) are intentionally disabled during development previews.
