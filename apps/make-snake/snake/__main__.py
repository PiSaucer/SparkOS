#!/usr/bin/env python

# __main__.py
#
# Copyright (C) 2014-2016 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#

import os
import graphics
import theme
import gameloop
import game
import parser
import stage
import sys

import gamestate as gs
from kano.utils import is_gui

import kano_i18n.init
LOCALE_PATH = '/usr/share/locale'
kano_i18n.init.install('make-snake', LOCALE_PATH)


def exit(save_state=True):
    """Attempts to tidy up the graphics, and then save the app state.
    Finally it calls sys.exit(), since sys is already imported
    """
    try:
        graphics.exit()
    except:
        pass
    if save_state:
        gs.update_profile_stats()
    sys.exit()


def run():
    try:
        # Init the game
        parser.init()
        # Check for editor
        if (parser.args.editor):
            editor_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "snake-editor", "__main__.py"
            )
            rc = os.system(f"{sys.executable} {editor_path}")
            sys.exit(os.waitstatus_to_exitcode(rc) if hasattr(os, "waitstatus_to_exitcode") else rc)
        graphics.init()
        theme.init()
        stage.init()
        game.reset()

        # Start the game
        gameloop.start()

    except KeyboardInterrupt:
        exit()

if not is_gui() and not os.environ.get("WAYLAND_DISPLAY") and not sys.stdout.isatty():
    sys.exit("make-snake requires a terminal or graphical session")

run()
