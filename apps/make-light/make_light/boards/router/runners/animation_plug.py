# animation_plug.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Headless Wayland-safe simulation worker for Make Light.
# Executes learner code in an isolated, killable subprocess and streams
# rendered LED board frames over stdout to SimulationRunner.

import base64
import io
import json
import os
import runpy
import sys
import threading
import traceback

from kano.logging import logger

logger.force_debug_level(None)

from make_light.gif.gif_recorder import GifRecorder
from make_light.paths import GIF_FRAMES_DIR, TEMP_DIR
from make_light.boards.available_boards import AVAILABLE_BOARDS


class HeadlessAnimationWorker(object):
    def __init__(self, board, proto_out, debug=False):
        self.board = board
        self.proto_out = proto_out
        self.debug = debug
        self._lock = threading.Lock()
        self.gif_recorder = GifRecorder(GIF_FRAMES_DIR)
        self.user_code_thread = None

    def _emit_line(self, line):
        with self._lock:
            self.proto_out.write(line + '\n')
            self.proto_out.flush()

    def set_image(self, im):
        board_img = self.board.board_from_image(im)
        buf = io.BytesIO()
        board_img.save(buf, format='PNG')
        b64 = base64.b64encode(buf.getvalue()).decode('ascii')
        self.gif_recorder.buffer_frame(im)
        self._emit_line('FRAME ' + b64)

    def _run_user_code(self):
        try:
            self.board.all(False)
            runpy.run_path(
                os.path.join(TEMP_DIR, 'powerup-code-all.py'),
                run_name='top',
            )
        except BaseException:
            error_text = traceback.format_exc()
            sys.stderr.write(error_text + '\n')
            sys.stderr.flush()
            self._emit_line('SCRIPT-ENCOUNTERED-ERROR ' + json.dumps(error_text))
        else:
            self._emit_line('ANIMATION-FINISHED')

    def _save_animation(self):
        error = self.gif_recorder.save_frames(board=self.board)
        if error:
            self._emit_line(json.dumps(error))
        else:
            self._emit_line('ANIMATION-SAVED')

    def run(self):
        self.board.set_callback(self.set_image)
        self._emit_line('LOADING-COMPLETE')

        for raw in sys.stdin:
            command = raw.strip()
            if command == 'START-ANIMATION':
                self.gif_recorder.reset()
                self.user_code_thread = threading.Thread(
                    target=self._run_user_code,
                    daemon=True,
                )
                self.user_code_thread.start()
            elif command == 'SAVE-ANIMATION':
                self._save_animation()
            elif command == 'QUIT-ANIMATION':
                break


def main():
    debug = len(sys.argv) > 1 and sys.argv[1] == 'debug'
    proto_out = sys.stdout
    # Redirect user print() calls to stderr so protocol messages on proto_out remain clean
    sys.stdout = sys.stderr

    board_name = os.environ.get('BOARD', 'LED Speaker')
    board_cls = AVAILABLE_BOARDS[board_name]['simulation_board']
    board = board_cls()

    worker = HeadlessAnimationWorker(board=board, proto_out=proto_out, debug=debug)
    worker.run()


if __name__ == '__main__':
    main()
