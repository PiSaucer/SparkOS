# lightboard_runner_local.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Runs a make-light script on local hardware

import subprocess
import sys
from gi.repository import GLib

from kano.logging import logger

from make_light.boards.router.runners.lightboard_runner import LightBoardRunner


class LightBoardRunnerLocal(LightBoardRunner):
    def __init__(self, board):
        LightBoardRunner.__init__(self, board)
        self._available = True
        self._proc = None

    def _run_thr_target(self):
        stderr = ''
        self.kill_code()
        try:
            self._proc = subprocess.Popen(
                [sys.executable, self.filename],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            out, _ = self._proc.communicate()
            if self._proc.returncode not in (0, -15, 143):
                logger.error(
                    'Error executing code locally: {} [rc: {}]'.format(
                        self.filename, self._proc.returncode
                    )
                )
                stderr = out or ''
        except OSError as exc:
            stderr = str(exc)

        self.running = False
        GLib.idle_add(self.emit, 'finished-run', stderr)

    def kill_code(self):
        proc = self._proc
        if proc and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                proc.kill()
            except OSError:
                pass
        self._proc = None
        self.running = False
        return True
