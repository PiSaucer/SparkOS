#!/usr/bin/env python3
"""Launch the original Kano learner interface on SunQuestOS."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.dont_write_bytecode = True

sys.path[:0] = [
    str(ROOT / "compatibility" / "learner"),
    str(ROOT / "src"),
    str(ROOT / "core" / "profiles"),
    str(ROOT / "core" / "toolset"),
]


def main():
    parser = argparse.ArgumentParser(
        description="SunQuestOS Learner Profile"
    )

    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--profile", action="store_true")
    modes.add_argument("--account-settings", action="store_true")
    modes.add_argument("--password", action="store_true")
    modes.add_argument(
        "--character-editor",
        action="store_true",
        help="Open the original Kano Character Creator",
    )

    args = parser.parse_args()

    from sunquestos_core.fonts import load_kano_fonts
    load_kano_fonts()

    import gi

    gi.require_version("Gtk", "3.0")

    from gi.repository import Gtk
    from kano_i18n.init import install

    install("kano-profile")

    if args.character_editor:
        from kano_avatar_gui.customise import show_wardrobe

        print("[SunQuestOS] Launching Character Creator")

        show_wardrobe()

        print("[SunQuestOS] Starting GTK event loop", flush=True)
        Gtk.main()
        print("[SunQuestOS] Character Creator closed", flush=True)
    else:
        from runpy import run_path

        from sunquestos_core.accounts import identity
        from sunquestos_core.profiles import ProfileStore

        ProfileStore().set_identity(*identity())
        window = run_path(
            str(ROOT / "core/profiles/bin/kano-profile-gui"), run_name="profile_gui"
        )["MainWindow"]
        screen = "ACCOUNT" if args.account_settings or args.password else "CHARACTER"
        main_window = window(screen)
        if args.password:
            main_window.password_button.grab_focus()
        Gtk.main()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
