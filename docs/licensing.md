# Licensing and Redistribution

SunQuestOS is an independent community project that incorporates historical open-source code from Kano Computing and community recovery repositories alongside new SunQuestOS integration code.

## General Policy

- Preserve all original copyright headers, license texts, and attribution notices when modifying upstream components.
- New SunQuestOS scripts and integration files use `SPDX-License-Identifier: GPL-2.0-only` where noted.
- Upstream Git repository URLs and pinned commit hashes are tracked in [upstream-sources.md](upstream-sources.md).
- Retained license and copyright files across the repository are indexed in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

## Component License Inventory (from retained `COPYRIGHT` / `debian/copyright`)

- **`desktop/dashboard/share/kano-dashboard/`** — `GPL-2+` for code/QML/JSON/translations (Copyright 2016–2017 Kano Computing Ltd.).
  - **Carve-out noted in `COPYRIGHT`:** The 49 included `*.png` files are marked `License: All rights reserved` (Copyright 2016–2017 Kano Computing Ltd.) and are retained in this repository for historical preservation/archival purposes alongside other legacy Kano assets.
  - Note: `gencmd.cpp` referenced in upstream `copyright` (`BSD-3-clause`, Broadcom Europe Ltd) is not part of `share/`.
- **`desktop/dashboard/share/kano-qt-sdk/`** — `GPL-2+` (Copyright 2016–2017 Kano Computing Ltd.).
  - **Excluded:** 4 legacy 32-bit ARM `*.so` plugin binaries are not committed to Git.
- **`desktop/dashboard/share/kano-app-launcher/`** — `GPL-2+` (Copyright 2016 Kano Computing Ltd.).
- **`desktop/dashboard/share/kano-widgets/`** — `GPL-2+` (Copyright 2014 Kano Computing Ltd.).
  - Note: `parson.c` / `parson.h` referenced in upstream `copyright` (`MIT`, Krzysztof Gabis) are not part of `share/`.
- **`apps/make-art/`** — `GPL-2+` (Copyright 2014–2015 Kano Computing Ltd., `https://github.com/KanoComputing/kano-draw`).
- **`apps/make-snake/`** — `GPL-2+` (Copyright 2013 Kano Computing Ltd., `https://github.com/KanoComputing/make-snake`).
- **`apps/terminal-quest/`** — `GPL-2+` (Copyright 2014 Kano Computing Ltd., `https://github.com/KanoComputing/linux-tutorial`), plus bundled sound/nano notices listed in `THIRD_PARTY_NOTICES.md`.
- **`apps/story-mode/`** — See `apps/story-mode/LICENSE.md` and `apps/story-mode/license.txt`.
- **`core/profiles/`** — `GPL-2+` for code (Copyright 2014–2015 Kano Computing Ltd.).
  - **Carve-out noted in `debian/copyright`:** `icon/*` and `media/*` are marked `All rights reserved`.
- **`core/settings/`** — `GPL-2+` (Copyright 2014 Kano Computing Ltd.), plus `media/kano-settings/Parental/LICENSE`.
- **`core/toolset/`** — `GPL-2+` (Copyright 2013–2015 Kano Computing Ltd.); `libs/parson/lib/*` is `MIT` (Copyright 2012–2016 Krzysztof Gabis).
- **`core/updater/`** — `GPL-2+` (Copyright 2014 Kano Computing Ltd.), plus `LICENSE_raspi-config` and `flappy-judoka/LICENSE`.
- **`desktop/first-run/`** — `debian/copyright` marks `Files: *` as `All rights reserved` (Copyright 2014 Kano Computing Ltd.); review before public redistribution.
- **`desktop/manager/`** — `GPL-2+` (Copyright 2014–2016 Kano Computing Ltd.).
- **`desktop/shell/`** — `GPL-2+` for code (Copyright 2013–2017 Kano Computing Ltd.).
  - **Carve-out noted in `debian/copyright`:** `icons/*` and `wallpapers/*` are marked `All rights reserved`.
- **`packaging/legacy/kano-os/`** — `GPL-2+` (Copyright 2017–2018 Kano Computing Ltd.).

## Local-Only / Uncommitted Files

- **`kano-qt-sdk/**/*.so`** (4 binaries) — Legacy 32-bit ARM compiled plugins; kept out of Git.
- **`.local/dashboard-runtime/` and `.local/make-pong-runtime/`** — Git-ignored working runtimes holding local assets and manifests.
- **`share/kano-app-catalog/*.app`** (16 files listed under `review_local_only` in `desktop/dashboard/port/captured/manifest.json`) — Not present in the recovered `rootfs/usr/share/`; kept local until reviewed.

Before packaging SunQuestOS into public installers or OS images, perform a full asset-by-asset redistribution and trademark review — especially for the `All rights reserved` carve-outs noted above.

## Disclaimer

SunQuestOS is not affiliated with, endorsed by, or sponsored by Kano Computing. Kano and associated trademarks belong to their respective owners.
