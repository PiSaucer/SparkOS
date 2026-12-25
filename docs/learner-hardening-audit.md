# Offline Learner Experience Hardening Audit (Sprint 3 / M2)

## 1. Profile Writer & Lock Compatibility Audit (M2.1)

- **Shared modern writer:** `src/sunquestos_core/profiles.py` (`ProfileStore`)
  - Uses per-file advisory `flock(LOCK_EX)` lock files (`<state>.json.lock`, mode `0o600`), atomic temp-file creation in the same directory, `flush()` + `os.fsync()`, `os.replace()`, and directory `fsync()`.
  - `set_app_state()` replaces an entire app state object; its docstring explicitly directs callers to prefer `update_app()`, `set_app_variable()`, `increment_app_variable()`, and `update_app_upwards()` so unknown fields are preserved.
  - `initialize()` records `schema_version: 2` via `setdefault` without overwriting existing fields or progress.
  - `export_backup()` / `import_backup()` provide non-destructive, versioned snapshot export/merge/restore.
- **Legacy cloud/tracker daemons (M2.15):** `kano-login`, `kano-share`, `kano-tracker-ctl`, `kano-world-cli`, and `activate_account.py` remain quarantined in `docs/legacy-python-quarantine.json` and are never started automatically.
- **Local achievement event queue (M2.15):** `ProfileStore.record_achievement_event()` appends bounded entries (`MAX_EVENT_QUEUE = 500`) to `~/.kanoprofile/events/queue.json` using the same lock + atomic replace path, with zero network calls.

## 2. Authoritative Linux Identity (M2.2)

- `src/sunquestos_core/accounts.py` reads the OS account (`pwd.getpwuid(os.getuid())`) as the authoritative source for login name (`pw_name`) and display name (`pw_gecos` full-name field).
- Changing the display name invokes `/usr/bin/pkexec /usr/bin/chfn -f <value> -- <username>` and re-reads `pwd.getpwuid()` to confirm before syncing `profile.json`.
- `validate_login()` enforces lowercase POSIX login syntax and rejects existing accounts or `/home/<name>` collisions.

## 3. Trusted Authorization Helper Policy (M2.7)

- The Profile GUI stays **unprivileged**.
- Privilege elevation uses PolicyKit (`pkexec`) with standard system binaries (`/usr/bin/chfn`, `/usr/bin/passwd`).
- **No** blanket passwordless `sudo` rules are shipped.
- **No** root execution of helpers inside a user-writable Git checkout is permitted.
- `scripts/rename-learner.py` refuses to run as root (`os.geteuid() == 0`) and validates each exact command with `sudo -l` before applying.

## 4. Learner / User Switching & Account Creation Workflow (M2.8)

1. **Create a new learner account:** Use an administrator session to create a standard Linux account (`adduser`), with a unique password and home directory under `/home/<login>`.
2. **Switch learners:** Log out of the current Wayland session and select the desired account at the display manager (LightDM / greetd), preserving strict Linux UID file separation for `~/.kanoprofile/`, `~/.character-content/`, and `$XDG_DATA_HOME/sunquestos/`.
3. **Backup & migrate:** Export a snapshot with `ProfileStore().export_backup(dest)` before any account rename, and rehearse `scripts/rename-learner.py <old> <new>` (dry-run) and `--rollback-plan` on a disposable test account before running `--apply`.

## 5. Pending Live Raspberry Pi 5 Hardware Verification

The following Sprint 3 items require an interactive Wayland/PolicyKit session on real Raspberry Pi 5 hardware and remain unchecked until verified with evidence:

- **M2.5 / P0** — Interactive PolicyKit prompts, `chfn`, `passwd`, admin reset, and SSH login test on a disposable account.
- **M2.10 / P1** — Visual check of all avatar categories/sprites across Dashboard, Profile, Story Mode, and Pong with cache-busting refresh.
- **M2.11 / P1** — Interactive keyboard navigation, focus ring, display scaling, accessibility labels, and error states in Profile UI.
- **M2.16 / P0** — Full 14-step `AGENTS.md` offline learner acceptance run on Pi 5.
