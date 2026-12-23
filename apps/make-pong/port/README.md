# Make Pong compatibility port

This directory records the modern Python 3/Qt 6 compatibility work for
the existing Make Pong application, without replacing the previously
imported upstream project in `apps/make-pong/`.

## Capture the developer's working port

On the Pi, quit Make Pong first. From the SunQuestOS checkout:

```sh
python3 scripts/import-make-pong.py capture \
    --source "$HOME/Projects/kano-recovery/make-pong-port" \
    --rootfs "$HOME/Projects/kano-recovery/rootfs"
```

The importer makes a separate local copy; it does not remove the recovery
directory, change the system, or reset the active learner profile.

- `apps/make-pong/port/captured/`: Python launcher, backend, and transport,
  source patches relative to the recovered packages, and a manifest.
  Review these files before staging them, especially for embedded values
  or third-party material. Existing notices must be preserved.
- `.local/make-pong-runtime/`: working local runtime, including recovered
  resources and a copy of generated games/projects. This directory must
  remain Git-ignored. Runtime files without an identifiable original source
  are listed in the manifest and retained here, not silently published.
- `~/.kanoprofile/`: existing local learner profile. Unchanged.

The recovered filesystem came from the PINN Kano OS archive and contained
Kano Blocks 3.9-1.20170306 and Make Pong 3.15.0-0.20180201. The developer
reported the archive SHA-256 as
`7b881d52ca1c15cfe735f3342e5cde44615a74906a2ab42082d57a9a255fe7e9`.
This is provenance, not an assertion of redistribution permission.

## Run from SunQuestOS

The developer's Raspberry Pi OS Trixie environment uses Python 3, Pygame,
PyQt6 with Qt WebEngine and WebChannel, Qt Multimedia, and a running Wayland
desktop. Install missing dependencies from the current distribution rather
than installing recovered Jessie binaries.

```sh
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export WAYLAND_DISPLAY=wayland-0
export QT_QPA_PLATFORM=wayland
python3 scripts/import-make-pong.py run
```

The launcher refreshes the three tracked Python files into the ignored
runtime, verifies captured source modifications, and runs the existing
preview. If an unexpected source modification is detected, it stops instead
of overwriting the local work. The local runtime is necessary: cloning the
repository alone does not yet provide a complete offline installation.

## Review and commit

```sh
git status --short
git check-ignore .local/make-pong-runtime/
gitleaks dir --redact apps/make-pong/port/captured
git add apps/make-pong/port/captured/
git diff --cached --stat
```

Review the actual staged contents before committing. Do not commit the
recovered filesystem, runtime assets, generated learner games, profile
files, logs, or temporary backups. Even the source patches require an
upstream-license review. If the manifest lists unexpected sources, inspect
them locally before deciding how to track their changes.

## Test status and next milestone

The developer has observed the existing tutorial loading, Python 3/Pygame
games launching, edited games returning with exit code zero, audio calls,
and local progress updates. Complete tutorial progression, intro playback,
offline project saving/reloading, and a cold-start offline test are not
fully verified.

Next: connect Story Mode to an allowlisted local app launcher, resume Story
Mode after the child exits, and verify the shared profile updates quests.
No legacy system-wide dashboard service or Python 2 installation is
required for that integration. The educational Python runner currently has
the normal privileges of the logged-in user; isolation is a separate
production requirement.
