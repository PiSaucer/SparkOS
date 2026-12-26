# profile_helpers.py
#
# Copyright (C) 2015-2016 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#

import os
import shutil
import subprocess

challenge_sound_file = '/usr/share/kano-media/sounds/kano_challenge_complete.wav'


def play_completion_sound():
    aplay = shutil.which('aplay')
    if aplay and os.path.isfile(challenge_sound_file):
        subprocess.Popen(
            [aplay, '-q', challenge_sound_file],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
