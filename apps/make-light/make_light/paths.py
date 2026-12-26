# paths.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Includes all the necessary paths for make light challenges

import os
import tempfile
from os.path import abspath, dirname, expanduser, exists, join


def get_paths_from_content():
    ret_list = []
    try:
        from kano_content.api import ContentManager

        cm = ContentManager.from_local()
        for k in cm.list_local_objects(spec='make-light-groups'):
            ret_list.append(k.get_data('added_group').get_dir())
    except Exception:
        pass
    return ret_list


# Default install path, overridden when running from a source checkout
BASE_DIR = "/usr/share/make-light"
LOCAL_DIR = abspath(join(dirname(__file__), '..'))
if not LOCAL_DIR.startswith('/usr'):
    BASE_DIR = LOCAL_DIR

# Respect HOME for learner profile isolation and testing
HOME_DIR = expanduser('~')

POWERUP_LOCAL_DIRNAME = '.powerup'
POWERUP_LOCAL_PATH = join(HOME_DIR, POWERUP_LOCAL_DIRNAME)

MEDIA_DIR = join(BASE_DIR, 'media')
CHALLENGES_DIR = join(BASE_DIR, 'challenge_groups')

_runtime_base = (
    os.environ.get('MAKE_LIGHT_TEMP_DIR')
    or join(
        os.environ.get('XDG_RUNTIME_DIR') or tempfile.gettempdir(),
        f'make-light-{os.getuid()}',
    )
)
TEMP_DIR = _runtime_base
SAVE_DIR = join(HOME_DIR, 'Light-content')

# resources paths - images, css, fonts, etc.
IMAGES_DIR = join(MEDIA_DIR, 'images')
FONTS_DIR = join(MEDIA_DIR, 'fonts')
CSS_DIR = join(MEDIA_DIR, 'css')
ICONS_DIR = join(IMAGES_DIR, 'icons')

# challenges assets
CHALLENGE_ASSET_DIR = join(IMAGES_DIR, 'challenges')
CHALLENGE_GROUP_ASSET_DIR = join(IMAGES_DIR, 'challenge_groups')
INDEX_FILE_NAME = 'index.json'
CHALLENGE_FILES_FMT = '{}.json'

ADDITIONAL_CHALLENGE_GROUPS = get_paths_from_content()

# gif animation temp processing paths
GIF_FRAMES_DIR = join(TEMP_DIR, 'frames')
GIF_DIR = join(TEMP_DIR, 'gif')
GIF_FILE_NAME = 'make-light.gif'

# save / share / load extensions
CODE_FILE_EXTENSION = 'lightcode'
SHARE_INFO_FILE_EXTENSION = 'json'
ANIMATION_FILE_EXTENSION = 'gif'

# kano content paths
CO_CHAL_GROUP_COVER_FMT = join('..', 'group_cover', '{id_str}.png')
CO_CHAL_COVER_FMT = join('..', 'challenge_covers', '{id_str}.png')

# Legacy simulator pipe path kept for compatibility
SIM_PIPE = join(TEMP_DIR, 'make-light-simulator.pipe')


def ensure_runtime_dirs():
    for path in (TEMP_DIR, GIF_FRAMES_DIR, GIF_DIR):
        os.makedirs(path, mode=0o700, exist_ok=True)
    os.makedirs(SAVE_DIR, exist_ok=True)


ensure_runtime_dirs()

if not exists(FONTS_DIR):
    FONTS_DIR = join(POWERUP_LOCAL_PATH, 'fonts')

PACKAGE_PATH = dirname(__file__)
BOARDS_ROOT_DIR = join(PACKAGE_PATH, 'boards')
BOARDS_BASE_DIR = join(BOARDS_ROOT_DIR, 'base')
BOARDS_DIR = join(BOARDS_ROOT_DIR, 'available_boards')
