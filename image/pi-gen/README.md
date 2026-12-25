# SunQuestOS `pi-gen` Image Builder Skeleton (Sprint 8 / M7)

This directory defines the stage skeleton for building a reproducible, offline-first Raspberry Pi 5 ARM64 image on top of **Raspberry Pi OS (Debian 13 Trixie)**.

## Security & Provisioning Requirements (M7.3)

- **No default shared password.** Initial user provisioning must require unique credentials (via `userconf` or first-boot wizard).
- **Opt-in SSH / VNC only.** Neither SSH nor VNC may be enabled unconditionally in the base image.
- **No developer secrets or keys.** Never copy `~/.ssh`, `.local/`, or personal profiles into the image.

## Reproducible Build Inputs

- Package manifest: [../packages.txt](../packages.txt)
- Application package: `sunquestos` built from `../../packaging/debian/`
- Base stage config: [stage-sunquestos/00-install-packages/00-packages](stage-sunquestos/00-install-packages/00-packages)
- Output verification: emit `SHA256SUMS`, `dpkg-query` SBOM, and build log outside Git before flashing spare SD/NVMe media.

## Status

Skeleton created (M7.1–M7.3). Full `pi-gen` build, SD/NVMe flashing, cold offline boot test, and Pi 5 4 GB RAM/boot/FPS/thermal benchmarks (M7.4–M7.7) remain pending on target build/hardware media.
