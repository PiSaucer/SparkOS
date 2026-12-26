# simulation_board.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Defines the abstraction of board used in the simulator

import builtins
import os

from PIL import Image, ImageDraw

from make_light.paths import IMAGES_DIR, TEMP_DIR
from make_light.boards.base.board import Board
from make_light.boards.base.image_helpers import load_image, get_mask_path
from make_light.boards.base.colours.colour_palette import ColourPalette

_NEAREST = getattr(Image, 'Resampling', Image).NEAREST


class SimulationBoard(Board):
    NAME = ''

    BOARD_IMAGE_PATH = None
    _BOARD_IMAGE = None
    _BOARD_MASK_IMAGE = None
    WELCOME_IMAGE_PATH = os.path.join(IMAGES_DIR, 'placeholders', 'welcome.gif')

    IMAGE_DIMENSIONS = (375, 375)
    _DIMENSIONS = (1, 1)

    H_OFFSET = 0
    V_OFFSET = 0

    callback = None

    def __init__(self):
        ColourPalette.__init__(self)
        self.connected = False

        self._lights_mode = 'RGBA'

        self._board_lights_image = Image.new(
            self._lights_mode, self._DIMENSIONS
        )
        self._board_lights_draw = ImageDraw.Draw(self._board_lights_image)

        self.__class__.BOARD_IMAGE_PATH = os.path.join(
            self.__class__.BOARD_DIR, 'board.png'
        )

        debug_path = os.path.join(TEMP_DIR, 'debug')
        self._debug_filename_template = os.path.join(
            debug_path, 't{}.png'
        )
        self._debug = False
        self._count = 0

    @property
    def board_image(self):
        raise NotImplementedError

    def compose_image(self, im):
        return self.image_to_pixbuf(im)

    @classmethod
    def image_to_pixbuf(cls, im):
        """
        Get a GdkPixbuf of an image with the LEDs drawn on the board image.
        """
        from gi.repository import GLib, GdkPixbuf

        img = cls.board_from_image(im)
        rgb = img.convert('RGB')
        width, height = rgb.size
        data = GLib.Bytes.new(rgb.tobytes())
        return GdkPixbuf.Pixbuf.new_from_bytes(
            data, GdkPixbuf.Colorspace.RGB, False, 8, width, height, width * 3
        )

    @classmethod
    def get_board_images(cls):
        if cls._BOARD_IMAGE and cls._BOARD_MASK_IMAGE:
            return cls._BOARD_IMAGE.copy(), cls._BOARD_MASK_IMAGE.copy()

        board_image_path = cls.BOARD_IMAGE_PATH

        board_image = load_image(board_image_path)
        board_image_mask = load_image(get_mask_path(board_image_path), mode='L')

        border_margin = 35

        w = board_image.size[0] - cls.H_OFFSET - border_margin
        h = board_image.size[1] - cls.V_OFFSET - border_margin

        board_image_mask = board_image_mask.crop((
            cls.H_OFFSET, cls.V_OFFSET,
            cls.H_OFFSET + w, cls.V_OFFSET + h,
        ))

        cls._BOARD_IMAGE = board_image
        cls._BOARD_MASK_IMAGE = board_image_mask
        cls._LED_IMAGE_WIDTH = w
        cls._LED_IMAGE_HEIGHT = h

        return cls._BOARD_IMAGE.copy(), cls._BOARD_MASK_IMAGE.copy()

    @classmethod
    def board_from_image(cls, im):
        """
        Get a PIL.Image of the LEDs drawn on the board image.
        """
        board_image, board_image_mask = cls.get_board_images()

        leds_layer = im.resize(
            (cls._LED_IMAGE_WIDTH, cls._LED_IMAGE_HEIGHT),
            _NEAREST
        )

        if not board_image:
            return leds_layer

        led_hsv_img = leds_layer.convert('HSV')
        led_brightness_mask = led_hsv_img.split()[2]

        led_mask = Image.new('L', leds_layer.size)
        led_mask.paste(led_brightness_mask, None, mask=board_image_mask)

        board_image.paste(
            leds_layer,
            (cls.H_OFFSET, cls.V_OFFSET),
            mask=led_mask,
        )

        return board_image

    def _send_debug_simulation(self):
        debug_dir = os.path.dirname(self._debug_filename_template)
        os.makedirs(debug_dir, exist_ok=True)
        filename = self._debug_filename_template.format(self._count)
        self._count += 1
        board = self.board_from_image(self._board_lights_image)
        board.save(filename)

    def _send_simulation(self):
        if self.callback:
            self.callback(self._board_lights_image)

    def _update(self):
        if self._debug:
            self._send_debug_simulation()

        self._send_simulation()

    def clear(self):
        self._board_lights_draw.rectangle(
            ((0, 0), self.IMAGE_DIMENSIONS),
            fill=builtins.__dict__.get('black', (0, 0, 0, 0)),
        )
        self._update()

    def get_color(self, colour):
        if isinstance(colour, float):
            return self.get_color(int(colour * 8))

        if isinstance(colour, tuple):
            return colour

        if colour is True:
            intensity = 100
        elif colour is False:
            intensity = 0
        elif isinstance(colour, int):
            intensity = max(0, min(7, colour))
        else:
            intensity = 0

        return ColourPalette.get_colour_at_intensity(self.HUE, intensity)

    def set_callback(self, new_callback):
        SimulationBoard.callback = new_callback
