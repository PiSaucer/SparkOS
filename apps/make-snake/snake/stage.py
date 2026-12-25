#!/usr/bin/env python

# stage.py
#
# Copyright (C) 2013, 2014 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU General Public License v2
#

import console
import math
import config
import parser
import __main__
import os
import time

try:
    import gi
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk
except Exception:
    Gdk = None

try:
    from kano.window import _get_window_by_child_pid, gdk_window_settings
except Exception:
    _get_window_by_child_pid = None
    gdk_window_settings = None


def _screen_height():
    try:
        if Gdk is not None and Gdk.Screen.get_default() is not None:
            return Gdk.Screen.height()
    except Exception:
        pass
    return 1080


def init():
    global size, width, height, padding, boundaries, passSize

    # Get containing terminal window and set it to maximised (X11 fallback; optional on Wayland)
    if _get_window_by_child_pid and gdk_window_settings:
        try:
            pid = os.getpid()
            win = _get_window_by_child_pid(pid)
            gdk_window_settings(win, maximized=True)
        except Exception:
            pass
    time.sleep(0.1)
    available_size = (width, height) = console.getTerminalSize()

    try:
        # Check for screen resolution
        h = _screen_height()

        # Select a set of sizes depending on the screen resolution
        if h > 1024:
            chosen_size = config.game_sizes_big[parser.args.board]
        elif h <= 1024 and h > 720:
            chosen_size = config.game_sizes_medium[parser.args.board]
        else:
            chosen_size = config.game_sizes_small[parser.args.board]
        passSize = parser.args.board
    except Exception:
        from kano.logging import logger
        logger.error("Can't find board size: {}".format(parser.args.board))
        __main__.exit()

    # Calculate width
    if chosen_size[0] > available_size[0] // 2:
        width = (available_size[0] // 2) - 3
    else:
        width = chosen_size[0]
    # Calculate height
    if chosen_size[1] > available_size[1]:
        height = available_size[1]
    else:
        height = chosen_size[1]

    size = (width, height)

    padding_x = int(math.floor(available_size[0] - width) / 4)
    padding_y = int(math.floor(available_size[1] - height) / 2)

    padding = (padding_y, padding_x, padding_y, padding_x)

    boundaries = {
        "bottom": int(math.floor(height / 2)),
        "left": int(math.floor(-width / 2)),
        "right": int(math.floor(width / 2)),
        "top": int(math.floor(-height / 2)),
    }
