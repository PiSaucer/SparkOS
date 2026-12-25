# SunQuestOS Threat Model (Sprint 10 / M9.1)

## Scope & Assets

- **Users:** Younger learners using an unprivileged local Linux account on Raspberry Pi 5 (offline-first).
- **Protected Assets:** Learner profile (`~/.kanoprofile/`), avatar assets (`~/.character-content/`), saved creations (`$XDG_DATA_HOME/sunquestos/`), OS credentials (PAM/`/etc/shadow`), and system binaries (`/opt/sunquestos`).

## Trust Boundaries & Mitigations

| Boundary | Threat | Implemented Control |
| --- | --- | --- |
| Legacy app metadata → Dashboard | Arbitrary command execution | Allowlisted resolver in `src/sunquestos_core/apps.py`; duplicate/unreachable branches removed. |
| Learner-generated code (Make Pong) | Privilege escalation / runtime corruption | Runs as unprivileged user (documented non-sandbox in `docs/execution-policy.md`); saves stored outside runtime dir in `$XDG_DATA_HOME/sunquestos/make-pong/Pong-content`. |
| Local HTTP API (Make Art) | CSRF, foreign origin, path traversal | Loopback-only `127.0.0.1`, `Origin` validation, per-session CSRF token, `.draw` allowlist, symlink/traversal rejection in `scripts/run-make-art.py`. |
| Importers & projects UI | Path traversal / symlink escape / partial writes | `checked()` / `resolve_project_path()` reject `..`, absolute paths, and symlinks; atomic temp-file + `os.replace()`. |
| Account management | Unauthorized rename / plaintext password leak | Unprivileged GUI; `pkexec` for `/usr/bin/chfn` and `/usr/bin/passwd`; no passwords in JSON/logs/CLI; `scripts/rename-learner.py` refuses root and supports `--rollback-plan`. |
| Offline update bundles | Wrong arch / tampered payload / traversal | `verify_offline_bundle()` in `src/sunquestos_core/updates.py` checks schema, `arm64`, filenames, symlinks, size, and SHA-256 (detached GPG signature verification required before privileged install). |
| Supply chain / secrets | Leaked credentials / legacy Python 2 CVEs | `gitleaks` in CI (`.github/workflows/ci.yml`), 56 legacy Python 2 files quarantined (`docs/legacy-python-quarantine.json`), `nano-2.2.6` replacement tracked under M4.7. |
