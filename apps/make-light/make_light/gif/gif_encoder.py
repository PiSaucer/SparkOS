# gif_encoder.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Pillow-based animated GIF encoder for Make Light creations

import os
from PIL import Image

from make_light.errors import NO_FRAMES_ERROR, SIZE_REQ_ERROR, UNEXPECTED_ERROR

_LANCZOS = getattr(Image, 'Resampling', Image).LANCZOS


class GifEncoder(object):
    ENCODING_TRIES = 5

    def __init__(self, input_path, output_path,
                 fps=5, repeating=True, max_size=500, delete_frames=False):
        self.input_path = input_path
        self.output_path = output_path

        self.fps = fps
        self.repeating = repeating
        self.max_size = max_size
        self.delete_frames = delete_frames

        os.makedirs(input_path, exist_ok=True)
        os.makedirs(output_path, exist_ok=True)

    def encode_frames(self, name, resize_width=None, resize_height=None):
        os.makedirs(self.output_path, exist_ok=True)
        gif_path = os.path.join(self.output_path, name)

        frames = self._get_frames_fullpath()
        if len(frames) == 0:
            return NO_FRAMES_ERROR

        frame_ms = max(20, int(1000 / max(1, self.fps)))

        for i in range(self.ENCODING_TRIES):
            last_index = max(1, len(frames) - (i * len(frames) // self.ENCODING_TRIES))
            subset = frames[:last_index]

            try:
                pil_frames = []
                for path in subset:
                    with Image.open(path) as img:
                        frame = img.convert('RGB')
                        if resize_width and resize_height:
                            frame = frame.resize((resize_width, resize_height), _LANCZOS)
                        pil_frames.append(frame.convert('P', palette=Image.ADAPTIVE))

                durations = [frame_ms] * len(pil_frames)
                if self.repeating and durations:
                    durations[-1] = 3000

                save_kwargs = {
                    'format': 'GIF',
                    'save_all': True,
                    'append_images': pil_frames[1:],
                    'duration': durations if len(durations) > 1 else durations[0],
                    'optimize': True,
                }
                if self.repeating:
                    save_kwargs['loop'] = 0

                pil_frames[0].save(gif_path, **save_kwargs)

                gif_size = os.path.getsize(gif_path) / 1024.0
                if gif_size < self.max_size:
                    self._delete_frames()
                    return {}
            except Exception:
                return UNEXPECTED_ERROR

        return SIZE_REQ_ERROR

    def _get_frames_fullpath(self):
        frames = []
        if not os.path.isdir(self.input_path):
            return frames
        for frame in sorted(os.listdir(self.input_path)):
            if frame.endswith('.png'):
                frames.append(os.path.join(self.input_path, frame))
        return frames

    def _delete_frames(self):
        if not self.delete_frames or not os.path.isdir(self.input_path):
            return

        for frame in os.listdir(self.input_path):
            frame_path = os.path.join(self.input_path, frame)
            try:
                if os.path.isfile(frame_path) and frame_path.endswith('.png'):
                    os.unlink(frame_path)
            except Exception:
                pass
