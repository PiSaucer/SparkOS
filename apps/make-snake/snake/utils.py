#!/usr/bin/env python

# utils.py
#
# Copyright (C) 2013, 2014 Kano Computing Ltd.
# License:   http://www.gnu.org/licenses/gpl-2.0.txt GNU General Public License v2
#
#

import os

from kano.utils import run_cmd
from theme import update_theme_list, DEFAULT_THEMES, app_dir


def print_themes(show_default=True, terminate=True):
    # List of default themes
    default_themes = "{{3Default themes}}: "
    for l in DEFAULT_THEMES:
        default_themes += '{{2' + l + "}} | "
    default_themes = default_themes[:-2]
    # List of custom themes
    custom_themes = "{{3Custom themes}}: "
    theme_list = update_theme_list()
    for l in theme_list:
        # Remove .xml extension
        l = os.path.splitext(l)[0]
        custom_themes += '{{2' + l + "}} | "
    custom_themes = custom_themes[:-2]
    # Print info
    # NB 'junk' used here instead of  '_' here to avoid problems with i18n.
    default_themes, junk1, junk2 = run_cmd('colour_echo "%s"' % default_themes)
    custom_themes, junk1, junk2 = run_cmd('colour_echo "%s"' % custom_themes)
    # Print default themes
    print("\n")
    if show_default:
        print("    " + default_themes.strip('\n'))
    # Print custom themes
    print("    " + custom_themes.strip('\n') + '\n')
    if terminate:
        exit(2)


def check_valid_theme(theme):
    if theme in DEFAULT_THEMES:
        return
    theme_list = update_theme_list()
    if not theme.endswith('.xml'):
        theme += '.xml'
    if theme not in theme_list:
        coloured_error, junk1, junk2 = run_cmd('colour_echo "{{8 x }} {{7 error: }}"')
        print("\n    " + coloured_error.strip('\n') +
              _('Theme %s not found (names are case sensitive)\n') % theme)
        exit(2)


def share_theme():
    print("\n    Sharing themes to Kano World is unavailable in offline SunQuestOS.\n")
    exit(2)


def reset_game():
    # We use 10 as reset level, so the user does not lose badges and level
    os.system("kano-profile-cli save_app_state_variable make-snake level 10")
    exit(0)


def create_share_json(filename, title, description):
    import json

    # Remove .xml extension
    filename = os.path.splitext(filename)[0]
    # Data
    metadata = {'title': title, 'description': description}
    data = json.dumps(metadata)
    # Create file
    filepath = os.path.join(app_dir, filename + '.json')
    with open(filepath, 'w+') as f:
        f.write(data)
