# Contributing to SunQuestOS

Thank you for helping restore and modernize the Kano educational experience for Raspberry Pi 5!

## Before Opening a Pull Request

1. Read [AGENTS.md](AGENTS.md) and [docs/development.md](docs/development.md).
2. Run the environment preflight:
   ```bash
   python3 scripts/doctor.py
   ```
3. Run the full CI verification suite:
   ```bash
   python3 scripts/check-ci.py
   ```
4. Ensure no `.local/` runtime files, personal profiles, secrets, or hardcoded home paths are committed.
5. Preserve upstream copyright headers, license notices, and attribution.
6. Use temporary `HOME` / XDG directories when testing profile or avatar changes.

## Scope & Review

- Keep changes small, focused, and backed by regression tests under `tests/`.
- Document any interactive/hardware verification performed on Raspberry Pi 5 separately from automated unit tests.
- Update [ROADMAP.md](ROADMAP.md) only when a task has concrete verification evidence.
