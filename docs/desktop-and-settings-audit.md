# Desktop, First-Run & Modern Settings Audit (Sprint 6 / M5)

## Dashboard Backend Status (M5.1–M5.4)

- **M5.1 (Registry):** `backend/commands.py` delegates to `src/sunquestos_core/apps.py`. `backend/apps.py` loads `kano-app-catalog` and `backend/process.py` manages subprocess lifecycles.
- **M5.2 (Context):** `backend/context.py` wires `calculate_xp()`, `calculate_kano_level()`, `get_progress_to_next_level()`, `get_xp_to_next_level()`, `get_story_progress()`, `story_preview()`, and cache-busted `get_avatar_circ_image_path()`.
- **M5.3 (Async Networking):** `backend/networking.py` now polls `nmcli` on a background daemon thread (`query_network_state()`), supports Ethernet, Wi-Fi, IPv4, and IPv6 fallback, handles Wi-Fi off / missing `nmcli`, and posts updates to Qt via `_state_ready` signal.
- **M5.4 (Power Actions):** `backend/power.py` confirms via `zenity --question`, executes `loginctl terminate-session` / `systemctl reboot` / `systemctl poweroff`, and reports errors/denied auth via `zenity --error`.

## Labwc & Legacy Desktop Manager Disposition (M5.5, M5.6)

- **M5.5:** Target session is Raspberry Pi OS / Debian 13 Trixie with **Labwc (Wayland)**. Legacy LXDE/X11 globals under `desktop/shell/` are reference-only and are not installed wholesale.
- **M5.6 (`desktop/manager` / `kdesk`):** **Disposition: Retire / Reference-Only.** `kdesk` is a legacy X11 C++ desktop manager superseded by Labwc/Wayland and the PyQt5 Dashboard. Retain in repository for upstream history only; do not compile or package for Pi 5.

## First-Run Onboarding (M5.8)

- `desktop/first-run/xdg/sunquestos-welcome.desktop` launches `scripts/run-welcome.py --first-run` with `OnlyShowIn=LXDE;labwc;wlroots;`.
- `scripts/run-welcome.py` isolates completion state per user in `$HOME/.init-flow.json` via atomic temp-file + `os.replace()` writes. Preview mode is read-only.

## Modern Settings & Legacy `core/settings` Policy (M5.11–M5.13, M5.15)

- **M5.11:** Dashboard Settings tile launches Raspberry Pi Control Centre (`rpcc`, fallback `rc_gui` / `lxappearance`) via `src/sunquestos_core/apps.py`.
- **M5.12:** Use native Debian Trixie services (**NetworkManager**, **BlueZ**, **PipeWire/WirePlumber**, **Labwc/Wayland**). Retire legacy `dhcpcd`/`ifplugd`/PulseAudio/X11 daemons.
- **M5.13 (Pi 5 KMS Boot Config):** Legacy Jessie boot-config/overclock/overscan parsers in `core/settings/` are quarantined (`docs/legacy-python-quarantine.json`). Any future Pi 5 `/boot/firmware/config.txt` writer must be read-only first, create timestamped backups, and support rollback.
- **M5.15 (Privileged Policies):** Do not install legacy parental/udev/systemd/sudo files from `core/settings/` or `desktop/shell/` wholesale (F16). Ship only narrowly scoped standard OS policies reviewed individually.

## Pending Live Raspberry Pi 5 Hardware Verification

- **M5.7 / P1** — DPI/scaling, multi-monitor, keyboard-only navigation, and approved themes/wallpapers on Pi 5.
- **M5.9 / P1** — Interactive walkthrough of all wired welcome stages on hardware; triage remaining legacy stages.
- **M5.10 / P1** — Verify failed Wi-Fi, missing audio, and non-US keyboards never block onboarding on hardware.
- **M5.14 / P1** — Complete display, audio, input, locale, timezone, opt-in VNC, and device info flows via `rpcc`.
- **M5.16 / P1** — Regression test settings pages for denied permissions, malformed config, and reboot persistence on Pi 5.
