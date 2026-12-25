# SunQuestOS Offline & Signed Update Design (Sprint 9 / M8)

## Legacy `core/updater` Disposition (M8.1)

Legacy `core/updater/` targets Debian Jessie repositories and includes obsolete partition-resizing and apt-wrapper scripts (9 files quarantined in `docs/legacy-python-quarantine.json`). **Do not deploy legacy `core/updater` scripts on Debian 13 Trixie.**

## Supported Update Channels (M8.2)

1. **Signed APT repository (online):** Standard Debian `Signed-By` keyring pinned to SunQuestOS release key; `apt` verifies package signatures and SHA-256 digests before install.
2. **Offline USB update bundle:** Directory containing:
   - `manifest.json` (`schema_version`, `version`, `architecture`, `packages` list with `filename`, `sha256`, `size`)
   - Detached signature file (`manifest.json.sig`) verified offline against pinned keyring
   - Verified `.deb` files inside the same directory (no symlinks, no `..`, exact SHA-256 match)

Use `src/sunquestos_core/updates.py` (`verify_offline_bundle()`) to validate manifest structure, architecture (`arm64`), path containment, file size, and SHA-256 checksums before any privileged `dpkg`/`apt` transaction.

## Learner Data Safety & Rollback (M8.3, M8.4)

- Before applying any upgrade, export a non-destructive backup via `ProfileStore().export_backup()`.
- Never interrupt an active educational session; apply updates on explicit confirmation or next maintenance cycle.
- Never touch `/home/*/.kanoprofile`, `/home/*/.character-content`, or `$XDG_DATA_HOME/sunquestos/`.
- Retain the previous `.deb` package set in local cache for rollback.
