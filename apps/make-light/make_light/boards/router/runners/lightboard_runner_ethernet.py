# lightboard_runner_ethernet.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Stubbed remote Powerup Pi1 runner (disabled in SunQuestOS offline architecture)

from make_light.boards.router.runners.lightboard_runner import LightBoardRunner


class LightBoardRunnerEthernet(LightBoardRunner):
    def __init__(self, board):
        LightBoardRunner.__init__(self, board)
        self._available = False

    def _run_thr_target(self):
        self.running = False

    def kill_code(self):
        self.running = False
        return True
