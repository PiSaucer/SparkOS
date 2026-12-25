# `core/toolset` Classification & ARM64 Helper Evaluation (Sprint 2 / M1.7, M1.12)

## Subdirectory Classification (M1.7)

| Directory | Status | Disposition |
| --- | --- | --- |
| `kano/` | Partial active | Keep Python 3 modules used by Profile/Avatar (`_logging`, `utils/__init__`); audit remaining legacy modules before M6 packaging. |
| `libs/` | Reference / mixed | `parson` (MIT) and `kano-c-logging` retained for upstream reference; only build if a native helper is enabled. |
| `kano-keys-pressed/` | Optional native | See ARM64 evaluation below. |
| `kano-launcher/` | Optional native | See ARM64 evaluation below. |
| `uinput/` | Legacy Python 2 | Fails Python 3 AST (`pyinputevent.py`, quarantined in M0.5); replace with standard OS input APIs if needed. |
| `dhcpcd-hooks/` | Retire | Obsolete under NetworkManager on Raspberry Pi OS Trixie. Do not install. |
| `ifplugd/` | Retire | Obsolete under NetworkManager on Raspberry Pi OS Trixie. Do not install. |
| `etc/` | Reference only | Legacy X11 / LXDE / sudoers / tracking defaults. Do not install wholesale (F16). |
| `bin/` | Quarantined | Legacy Python 2 CLIs (`colours-cli`, `json-get`, `kano-dialog`, `kano-logs`, `kano-signal`, `kano-test-dhcp`, `kano-tzupdate`) quarantined in `docs/legacy-python-quarantine.json`. |
| `internal/` | Retire / audit | `iospeed` quarantined in M0.5. |
| `bash/`, `js/` | Reference only | Audit individually before any use in M4/M5. |
| `icons/`, `media/`, `share/`, `po/` | Reference / assets | Subject to M9.3 licensing review before redistribution. |
| `tests/` | Quarantined | Legacy Python 2 tests quarantined in M0.5. |
| `debian/`, `docs/` | Reference only | Upstream packaging/docs history. |

## ARM64 Native Helper Evaluation (M1.12)

Tested on `aarch64` (Raspberry Pi OS / Debian 13 Trixie, `gcc`/`g++` available):

- **`core/toolset/kano-keys-pressed/`** (`hid.cpp`, `kano-keys-pressed.cpp`):
  - `g++ -fsyntax-only kano-keys-pressed.cpp hid.cpp` → **PASS** (0 errors, 0 warnings).
  - Standalone Makefile with no external library dependencies. Can compile cleanly for ARM64 if modifier-key detection is needed.
- **`core/toolset/kano-launcher/`** (`kano-launcher.c`, `kano-kill-ns.c`):
  - `gcc -std=c99 -D_DEFAULT_SOURCE -I../libs/kano-c-logging/includes -fsyntax-only kano-launcher.c` → **PASS** (0 errors, 0 warnings).
  - Makefile still passes deprecated `-D_BSD_SOURCE` and links against `../libs/kano-c-logging/release/libkano_c_logging`. Not currently required by SunQuestOS's Python `subprocess`/allowlist launcher (`src/sunquestos_core/apps.py`).
- **`core/toolset/uinput/`** (`pyinputevent.py`, `scancodes.py`, `uinput`):
  - Python 2 codebase (`pyinputevent.py` fails Python 3 AST parsing). **Disposition:** Do not ship; keep quarantined.
