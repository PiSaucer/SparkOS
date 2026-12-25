#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Symlink SunQuestOS student app wrappers into ~/.local/bin (no sudo required).
set -eu

ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
TARGET_DIR="${XDG_BIN_HOME:-$HOME/.local/bin}"

mkdir -p "$TARGET_DIR"

for wrapper in "$ROOT"/bin/*; do
    [ -f "$wrapper" ] || continue
    name="$(basename "$wrapper")"
    ln -sfn "$wrapper" "$TARGET_DIR/$name"
    printf 'Installed: %s -> %s\n' "$TARGET_DIR/$name" "$wrapper"
done

case ":${PATH:-}:" in
    *":$TARGET_DIR:"*) ;;
    *)
        printf '\nNote: add %s to your PATH (e.g. export PATH="%s:$PATH")\n' "$TARGET_DIR" "$TARGET_DIR"
        ;;
esac
