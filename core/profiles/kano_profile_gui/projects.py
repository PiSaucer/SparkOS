#!/usr/bin/env python

# projects.py
#
# Copyright (C) 2014, 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU General Public License v2
#
# Modernized for SunQuestOS offline local projects gallery.
#

import os
import shutil
import subprocess
from pathlib import Path
from gi.repository import Gtk
from kano.utils import get_home, read_json
from kano_profile.apps import get_app_data_dir
from kano_profile.paths import app_profiles_file
from kano.logging import logger
import kano.gtk3.cursor as cursor
from kano.gtk3.scrolled_window import ScrolledWindow
import kano_profile_gui.components.icons as icons
from .paths import image_dir


def resolve_project_path(data_dir, filename):
    """Validate and resolve a project file strictly within data_dir (no traversal/symlinks)."""
    if not isinstance(filename, str) or not filename or '\x00' in filename:
        raise ValueError("Invalid project filename")
    if '/' in filename or '\\' in filename or filename in {'.', '..'}:
        raise ValueError("Unsafe project filename")
    base = Path(data_dir).resolve()
    candidate = base / filename
    if candidate.is_symlink():
        raise ValueError("Refusing to operate on symlinked project file")
    resolved = candidate.resolve()
    if not resolved.is_relative_to(base) or not resolved.is_file():
        raise FileNotFoundError(f"Project file not found: {filename}")
    return resolved


def export_project(data_dir, filename, destination_dir):
    """Copy a validated project file safely into destination_dir."""
    src = resolve_project_path(data_dir, filename)
    dest_root = Path(destination_dir).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    dest = dest_root / src.name
    if dest.is_symlink():
        raise ValueError("Refusing to overwrite symlink destination")
    shutil.copy2(src, dest)
    return dest


def delete_project(data_dir, filename):
    """Delete a validated regular project file strictly inside data_dir."""
    target = resolve_project_path(data_dir, filename)
    target.unlink()
    return True


def list_local_projects(home=None):
    """Discover saved learner projects under the active profile home."""
    app_profiles = read_json(app_profiles_file) or {}
    base_home = home or get_home()
    projects_list = []

    for app, rules in sorted(app_profiles.items()):
        if not isinstance(rules, dict):
            continue
        ext = rules.get('ext')
        rel_dir = rules.get('dir')
        if not ext or not rel_dir:
            continue

        if rel_dir == 'kanoprofile':
            data_dir = get_app_data_dir(app)
        else:
            data_dir = os.path.join(base_home, rel_dir)

        if not os.path.isdir(data_dir):
            continue

        icon_name = rules.get('icon')
        icon_path = os.path.join(image_dir, 'icons', icon_name) if icon_name else None
        if not icon_path or not os.path.isfile(icon_path):
            fallback = os.path.join(image_dir, 'icons', 'challenges.png')
            icon_path = fallback if os.path.isfile(fallback) else None

        suffix = '.' + ext.lstrip('.')
        for filename in sorted(os.listdir(data_dir)):
            full_path = os.path.join(data_dir, filename)
            if os.path.isfile(full_path) and filename.endswith(suffix):
                projects_list.append({
                    'app': app,
                    'data_dir': data_dir,
                    'file': filename,
                    'display_name': os.path.splitext(filename)[0],
                    'icon': icon_path,
                })

    return projects_list


# The list of the displayed items
class ProjectList(object):
    def __init__(self, home=None):
        self.width = 646
        self.height = 88
        self.projects_list = list_local_projects(home=home)

        self.background = Gtk.EventBox()
        self.background.get_style_context().add_class('project_list_background')

        self.container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)

        self.align = Gtk.Alignment(xalign=0.5, yalign=0.5)
        self.align.set_padding(16, 16, 20, 20)
        self.align.add(self.container)
        self.background.add(self.align)

        if not self.projects_list:
            empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            empty_box.set_halign(Gtk.Align.CENTER)
            empty_box.set_margin_top(50)
            image_no_projects = icons.set_from_name('no_challenges')
            empty_box.pack_start(image_no_projects, False, False, 0)
            label = Gtk.Label(label=_("No saved projects yet."))
            label.get_style_context().add_class('project_item_title')
            empty_box.pack_start(label, False, False, 0)
            self.container.pack_start(empty_box, False, False, 0)
            return

        for project in self.projects_list:
            item = ProjectItem(project)
            self.container.pack_start(item.background, False, False, 0)


# Each item shown in the list
class ProjectItem(object):
    def __init__(self, project):
        self.background = Gtk.EventBox()
        self.background.get_style_context().add_class('white')

        self.button = Gtk.Button(label=_("OPEN FOLDER"))
        self.button.connect('clicked', self.open_folder, project['data_dir'])
        self.button.get_style_context().add_class('project_make_button')
        cursor.attach_cursor_events(self.button)
        self.button_padding = Gtk.Alignment(xscale=1, yscale=1, xalign=0.5, yalign=0.5)
        self.button_padding.set_padding(20, 20, 10, 10)
        self.button_padding.add(self.button)

        # shorten project name to 24 characters long
        display_name = project['display_name']
        if len(display_name) > 24:
            display_name = display_name[:24] + u'\N{HORIZONTAL ELLIPSIS}'

        self.title = Gtk.Label(label=display_name)
        self.title.get_style_context().add_class('project_item_title')
        self.title.set_xalign(0)
        self.title.set_yalign(1)

        subtitle = Gtk.Label(label=project['app'])
        subtitle.get_style_context().add_class('quest_item_rewards')
        subtitle.set_xalign(0)
        subtitle.set_yalign(0)

        self.label_container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.label_container.pack_start(self.title, False, False, 0)
        self.label_container.pack_start(subtitle, False, False, 0)

        self.label_align = Gtk.Alignment(xalign=0, yalign=0.5, xscale=1, yscale=0)
        self.label_align.add(self.label_container)
        self.label_align.set_padding(0, 0, 12, 0)

        self.image = Gtk.Image()
        if project.get('icon') and os.path.isfile(project['icon']):
            self.image.set_from_file(project['icon'])

        self.container = Gtk.Box()
        self.container.pack_start(self.image, False, False, 8)
        self.container.pack_start(self.label_align, True, True, 0)
        self.container.pack_end(self.button_padding, False, False, 8)

        self.background.add(self.container)

    def open_folder(self, _button, data_dir):
        opener = shutil.which('xdg-open')
        if not opener or not os.path.isdir(data_dir):
            logger.warn("Cannot open project folder: {}".format(data_dir))
            return
        try:
            subprocess.Popen(
                [opener, data_dir],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError as exc:
            logger.warn("Failed to open folder {}: {}".format(data_dir, exc))


def activate(_win):
    project_list = ProjectList()

    scrolledwindow = ScrolledWindow()
    scrolledwindow.apply_styling_to_widget()
    scrolledwindow.add_with_viewport(project_list.background)
    scrolledwindow.set_size_request(734, 480)

    _box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    _box.pack_start(scrolledwindow, True, True, 0)

    _win.pack_in_main_content(_box)
    _win.show_all()
