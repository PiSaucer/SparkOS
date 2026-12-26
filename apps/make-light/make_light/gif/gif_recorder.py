# gif_recorder.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#

import os

from make_light.gif.gif_encoder import GifEncoder
from make_light.paths import GIF_DIR, GIF_FILE_NAME, IMAGES_DIR
from make_light.errors import NO_FRAMES_ERROR


def _is_frame_dark(frame):
    for pixel in frame.getdata():
        if isinstance(pixel, tuple):
            if len(pixel) >= 4 and pixel[3] == 0:
                continue
            if pixel[:3] != (0, 0, 0):
                return False
        elif pixel != 0:
            return False
    return True


class GifRecorder(object):

    def __init__(self, output_path, no_of_frames=70):
        self.output_path = output_path
        self.no_of_frames = no_of_frames

        os.makedirs(output_path, exist_ok=True)

        self.gif_encoder = GifEncoder(output_path, GIF_DIR, delete_frames=True)
        self.frames = []
        self.board_image = os.path.join(IMAGES_DIR, 'share-board-big.png')

    def reset(self):
        self.frames = []
        self.gif_encoder._delete_frames()

    def buffer_frame(self, pil_board_image):
        if len(self.frames) < self.no_of_frames:
            self.frames.append(pil_board_image.copy())
            return True
        return False

    def save_frames(self, board=None):
        if len(self.frames) == 0:
            return NO_FRAMES_ERROR

        if board is None:
            from make_light.boards.router import BOARD_ROUTER
            board = BOARD_ROUTER.board

        self._remove_leading_empty_frames()
        self._remove_trailing_empty_frames()

        os.makedirs(self.output_path, exist_ok=True)
        for index, frame in enumerate(self.frames):
            rendered = board.board_from_image(frame)
            filename = os.path.join(
                self.output_path, 'frame-{0:0>3}.png'.format(index)
            )
            rendered.save(filename, format='PNG')

        return self.gif_encoder.encode_frames(GIF_FILE_NAME)

    def _remove_leading_empty_frames(self):
        if self.frames and _is_frame_dark(self.frames[0]):
            found = False
            index = 1
            for index in range(1, len(self.frames)):
                if not _is_frame_dark(self.frames[index]):
                    found = True
                    break
            if found:
                del self.frames[1:index]

    def _remove_trailing_empty_frames(self):
        if self.frames and _is_frame_dark(self.frames[-1]):
            found = False
            index = len(self.frames) - 2
            for index in range(len(self.frames) - 2, 0, -1):
                if not _is_frame_dark(self.frames[index]):
                    found = True
                    break
            if found:
                del self.frames[index + 1:-1]
