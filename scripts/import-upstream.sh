#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP="${1:?Usage: import-upstream.sh /path/to/backup}"

BACKUP="$(realpath "$BACKUP")"

cd "$ROOT"

import_project() {
    local source="$1"
    local destination="$2"
    local repository="$BACKUP/upstream/$source"
    local revision

    if [[ -e "$destination" ]]; then
        echo "[ERROR] Destination exists: $destination" >&2
        return 1
    fi

    revision="$(git -C "$repository" rev-parse HEAD)"

    echo "[IMPORT] $source -> $destination"
    echo "[COMMIT] $revision"

    git subtree add \
        --prefix="$destination" \
        "$repository" \
        "$revision" \
        -m "Import $source at $revision"
}

# Educational applications
import_project kano-overworld apps/story-mode
import_project kano-pong apps/pong
import_project flappy-judoka apps/flappy-judoka
import_project make-pong apps/make-pong
import_project make-snake apps/make-snake
import_project make-art apps/make-art
import_project terminal-quest apps/terminal-quest

# Core services
import_project kano-profile core/profiles
import_project kano-settings core/settings
import_project kano-toolset core/toolset
import_project kano-updater core/updater

# Desktop components
import_project kano-init-flow desktop/first-run
import_project kano-desktop desktop/shell
import_project kdesk desktop/manager

# Historical OS packaging
import_project kano-os packaging/legacy/kano-os

echo "Upstream imports completed."
