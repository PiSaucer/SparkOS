# Learner-Generated Code Execution Policy (Sprint 2 / M1.11)

## Current Reality (Honest Security Boundary)

Learner-generated code in SunQuestOS (for example, Make Pong's generated `pong-runtime.py`) currently runs as an **ordinary unprivileged user subprocess**. Standard subprocess execution is **not a security sandbox**: it prevents accidental privilege escalation (no `sudo`/root) and isolates crashes from the parent GUI, but it does **not** prevent a script from reading/writing files owned by the current learner account.

## Enforced Controls

1. **No privileged execution:** Learner code and educational apps must never run as root or via `sudo`.
2. **Allowlisted app launching:** All Dashboard command launches flow through `src/sunquestos_core/apps.py`. Legacy metadata cannot execute arbitrary shell strings.
3. **Path containment & atomic writes:**
   - Importers (`scripts/import-dashboard.py`, `scripts/import-make-pong.py`) reject `..`, absolute paths, and symlink escapes, and write files atomically.
   - Make Pong learner projects are stored in durable per-user storage (`$XDG_DATA_HOME/sunquestos/make-pong/Pong-content`, defaulting to `~/.local/share/sunquestos/make-pong/Pong-content`) rather than inside the runtime directory.
   - Make Pong's backend validates `save`/`readFile`/`play_sound` paths remain within their intended root and restricts saved extensions to `.py`, `.xml`, `.json`.
   - `compatibility/bin/kano-profile-cli` rejects path separators, `..`, empty identifiers, and NUL bytes.
   - `compatibility/lua/profile.lua` safely quotes arguments and rejects NUL bytes.
4. **Offline loopback isolation:**
   - Make Art (`scripts/run-make-art.py`) binds strictly to `127.0.0.1`. Full origin/CSRF and path-containment hardening for the save/load API is required before enabling write endpoints (F14 / M4.2).
   - Make Pong WebEngine sets `LocalContentCanAccessRemoteUrls = False`.

## Planned Resource Limits & Hardening (M4 / M9)

Before 1.0, evaluate optional per-child resource caps (e.g., `RLIMIT_AS` / `RLIMIT_CPU` / wall-clock timeout for non-interactive runs, and `bubblewrap` where available on Debian ARM64) for any learner-generated Python/JS/shell runner without breaking Pygame/Wayland rendering.
