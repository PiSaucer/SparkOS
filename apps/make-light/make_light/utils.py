# utils.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#

import subprocess

from kano.gtk3.kano_dialog import KanoDialog


AFFIRMATIVE_ACTION = 1
NEGATIVE_ACTION = 0
ABORT_ACTION = -1


def other_similar_process_running():
    return []


def show_error_dialog(error, window=None):
    """Display an error from errors.py."""
    error_dialog = KanoDialog(
        title_text=error['title'],
        description_text=error['description'],
        button_dict={
            'OK': {
                'label': 'OK',
                'color': 'red'
            }
        },
        parent_window=window,
        hide_from_taskbar=True
    )
    error_dialog.run()


def show_confirm_dialog(message, window=None):
    """
    Display a warning from errors.py.
    Returns AFFIRMATIVE_ACTION, NEGATIVE_ACTION or ABORT_ACTION.
    """
    dialog = KanoDialog(
        title_text=message['title'],
        description_text=message['description'],
        button_dict={
            message['affirmative_button']: {
                'color': 'green',
                'return_value': AFFIRMATIVE_ACTION
            },
            message['negative_button']: {
                'color': 'red',
                'return_value': NEGATIVE_ACTION
            },
            message['abort_button']: {
                'color': 'red',
                'return_value': ABORT_ACTION
            }
        },
        parent_window=window,
        hide_from_taskbar=True
    )
    return dialog.run()


def running_in_desktop():
    """Check if the app is being run from Desktop."""
    try:
        res = subprocess.run(
            ['systemctl', '--user', 'is-active', '-q', 'kano-desktop.service'],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return res.returncode == 0
    except OSError:
        return False
