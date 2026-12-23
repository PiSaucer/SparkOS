# The desktop stage
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#

import os
import time
import subprocess
import threading
from gi.repository import Gtk, Gdk, GLib

from kano_init_flow.stage import Stage
from kano_init_flow.ui.scene import Scene, Placement
from kano_init_flow.ui.utils import desaturate_image, add_class
from kano_init_flow.ui.speech_bubble import SpeechBubble
from kano_init_flow.paths import common_media_path
from kano_init_flow.ui.world_icon import WorldIcon
from kano_init_flow.ui.profile_icon import ProfileIcon
from kano_init_flow.ui.components import NextButton
from kano_avatar_gui.CharacterCreator import CharacterCreator
from kano.gtk3.buttons import KanoButton
from kano.gtk3.cursor import attach_cursor_events
from kano.logging import logger
from kano.gtk3.apply_styles import apply_styling_to_screen


class Desktop(Stage):
    """
        The desktop video replacement flow
    """

    id = 'desktop'
    _root = __file__

    DESKTOP_ICON_OPACITY = 0.5
    DESKTOP_ICON_HOVER_OPACITY = 0.75
    DESKTOP_ICON_ACTIVE_OPACITY = 1.0

    def __init__(self, ctl):
        super(Desktop, self).__init__(ctl)
        apply_styling_to_screen(self.css_path("style.css"))

        # Flag to see whether to launch the character creator
        # and registration page.
        self._char_window_launched = False
        self._login_launched = False

        self._wallpapers = {
            '4-3': self.media_path(os.path.join('wallpapers', 'clouds-4-3.png')),
            '16-9': self.media_path(os.path.join('wallpapers', 'clouds-16-9.png')),
        }
        self._toolbar_icons = {}

    def first_scene(self):
        s = self._setup_first_scene()
        self._ctl.main_window.push(s)

    def second_scene(self):
        s = self._setup_second_scene()
        self._ctl.main_window.push(s)

    def third_scene(self):
        s = self._setup_third_scene()
        self._ctl.main_window.push(s)

    def fourth_scene(self):
        s = self._setup_fourth_scene()
        self._ctl.main_window.push(s)

    def next_stage(self):
        self._ctl.next_stage()

    def _setup_first_scene(self):
        self._first_scene = scene = Scene(self._ctl.main_window)
        scene.set_background(self._wallpapers['4-3'], self._wallpapers['16-9'])

        # Pass the callback of what we want to launch in the profile icon
        self._add_profile_icon(
            scene=self._first_scene,
            callback=self._char_creator_window,
            use_default=True
        )

        scene.add_widget(
            SpeechBubble(
                text="We made it to the desktop!\n" +
                     "Click here to set up your profile.",
                source=SpeechBubble.TOP,
                source_align=0.0
            ),
            Placement(0.15, 0.2),
            Placement(0.035, 0.17),
            name="profile_icon_speechbubble"
        )

        # Shortcut
        #scene.add_widget(
        #    NextButton(),
        #    Placement(0.5, 0.5, 0),
        #    Placement(0.5, 0.5, 0),
        #    self.second_scene
        #)

        return scene

    def _char_creator_window(self):

        if not self._char_window_launched:
            # Remove the speechbubble
            self._first_scene.remove_widget("profile_icon_speechbubble")

            # Stop this being launched again
            self._char_window_launched = True

            # Add watch cursor
            watch_cursor = Gdk.Cursor(Gdk.CursorType.WATCH)
            self._ctl.main_window.get_window().set_cursor(watch_cursor)
            self._first_scene.show_all()

            while Gtk.events_pending():
                Gtk.main_iteration()

            # This doesn't have to be in separate thread since this window
            # doesn't change size, so it doesn't matter whether the GUI behind it
            # updates
            CharacterWindow(
                self.third_scene,
                self.css_path("style.css"),
                save_on_close=not getattr(self._ctl, 'read_only', False),
            )
            self._ctl.main_window.get_window().set_cursor(None)

    def _setup_second_scene(self):
        self._second_scene = scene = Scene(self._ctl.main_window)
        scene.set_background(self._wallpapers['4-3'], self._wallpapers['16-9'])

        self._add_profile_icon(self._second_scene)
        self._add_world_icon(scene, self._launch_login, offline=True)

        scene.add_widget(
            SpeechBubble(
                text="This was Kano World.\n"
                     "In SunQuestOS everything works\n"
                     "offline on your Raspberry Pi.\n"
                     "Click to continue.",
                source=SpeechBubble.TOP,
                source_align=1.0
            ),
            Placement(0.8, 0.2),
            Placement(0.88, 0.2),
            name="world_icon_speechbubble"
        )

        # Shortcut
        #scene.add_widget(
        #    NextButton(),
        #    Placement(0.5, 0.5, 0),
        #    Placement(0.5, 0.5, 0),
        #    self.third_scene
        #)

        return scene

    def _setup_third_scene(self):

        self._toolbar_icons = {
            "home": {
                "text": "Click the Home button to\n" +
                        "return to the desktop.",
                "position": [0, 100],
                "source_align": 0.2
            },
            "help": {
                "text": "If you need Help,\n" +
                        "you can click here.",
                "position": [19, 100],
                "source_align": 0.5
            },
            "wifi": {
                "text": "You can change Internet\n" +
                        "settings here.",
                "position": [75, 100],
                "source_align": 0.5
            },
            "updater": {
                "text": "Want updates?\n" +
                        "Click on the Updater.",
                "position": [150, 100],
                "source_align": 0.5
            },
            "settings": {
                "text": "And this is where you can change\n" +
                        "all the system Settings.",
                "position": [55, 100],
                "source_align": 0.7
            },
            "audio": {
                "text": "Control the volume\n" +
                        "of the system.",
                "position": [150, 100],
                "source_align": 1.0
            }
        }

        self._toolbar_next_button_shown = False

        scene = Scene(self._ctl.main_window)
        scene.set_background(self._wallpapers['4-3'], self._wallpapers['16-9'])

        self._add_profile_icon(scene)

        # Pack the speechbubble into a fixed so it the same distance from
        # toolbar for all resolutions
        speechbubble_fixed = Gtk.Fixed()
        speechbubble_fixed.set_size_request(500, 400)
        speechbubble_fixed.put(
            SpeechBubble(
                text='This is your Taskbar!\n' +
                     'Click on the different widgets to find\n' +
                     'out more about what they do.',
                     # 'Use its buttons to change settings,\n' +
                     # 'get updates, and more.',
                source=SpeechBubble.BOTTOM
            ),
            0, 100
        )
        scene.add_widget(
            speechbubble_fixed,
            Placement(1, 1),
            Placement(1, 1),
            name="toolbar_speechbubble"
        )

        self._add_taskbar(scene, attach_callbacks=True)

        scene.schedule(30, self._show_toolbar_next_button, scene)

        return scene

    def _setup_fourth_scene(self):
        scene = Scene(self._ctl.main_window)
        scene.set_background(self._wallpapers['4-3'], self._wallpapers['16-9'])

        # Pass the callback of what we want to launch in the profile icon
        self._add_profile_icon(scene)
        self._add_taskbar(scene)

        # Go through all the desktop icons and add them to the desktop
        # Either go through all files in a folder with a specific pattern, or
        # just list them in an array

        # All icons are in /usr/share/icons/Kano/88x88/apps
        # or /usr/share/kano-desktop/icons
        apps_dir = os.path.join(os.path.dirname(__file__), "media", "apps")

        self._apps_next_button_shown = False

        # Order the icons needed
        icon_info = [
            ("snake", os.path.join(apps_dir, "snake.png")),
            ("pong", os.path.join(apps_dir, "pong.png")),
            ("minecraft", os.path.join(apps_dir, "make-minecraft.png")),
            ("music", os.path.join(apps_dir, "sonicpi.png")),
            ("internet", os.path.join(apps_dir, "internet-desktop.png")),
            ("apps", os.path.join(apps_dir, "apps.png")),
            ("home", os.path.join(apps_dir, "kano-homefolder.png")),
            ("art", os.path.join(apps_dir, "kano-draw.png")),
            ("terminal-quest", os.path.join(apps_dir, "linux-story.png")),
            ("make-light", os.path.join(apps_dir, "make-light.png")),
            ("scratch", os.path.join(apps_dir, "scratch.png")),
            ("video", os.path.join(apps_dir, "video.png"))
        ]

        self._desktop_icons = {
            "snake": {
                "text": "Customize your own Snake game,\n" +
                        "and share special gameboards.",
                "position": [0, 340],
                "source_align": 0.1
            },
            "pong": {
                "text": "You can make this classic game yourself,\n" +
                        "with new rules, cheats, and powers.",
                "position": [0, 340],
                "source_align": 0.42
            },
            "minecraft": {
                "text": "Normal people play Minecraft.\n" +
                        "On Kano, you can hack the game with code.",
                "position": [95, 340],
                "source_align": 0.5
            },
            "terminal-quest": {
                "text": "The Terminal talks to the computer's\n" +
                        "brain directly. Use its powers to go on a quest.",
                "position": [0, 210],
                "source_align": 0.37
            },
            "make-light": {
                "text": "Learn about LEDs and turn code\n" +
                        "into light with Make Light.",
                "position": [167, 210],
                "source_align": 0.5
            },
            "music": {
                "text": "You can make sounds, beats, loops,\n" +
                        "and songs on Kano.",
                "position": [290, 340],
                "source_align": 0.5
            },
            "art": {
                "text": "Ever drawn or painted?\n" +
                        "You can create incredible artworks with code.",
                "position": [0, 210],
                "source_align": 0.07
            },
            "internet": {
                "text": "You can browse the web.",
                "position": [490, 360],
                "source_align": 0.5
            },
            "scratch": {
                "text": "You can play with code blocks.",
                "position": [315, 220],
                "source_align": 0.5
            },
            "home": {
                "text": "Look at your files and folders here.",
                "position": [550, 360],
                "source_align": 1.0
            },
            "apps": {
                "text": "Find even more apps here.",
                "position": [620, 360],
                "source_align": 0.5
            },
            "video": {
                "text": "YouTube",
                "position": [570, 220],
                "source_align": 0.5
            }
        }

        fixed = Gtk.Fixed()
        fixed.set_size_request(1024, 720)
        scene.add_widget(
            fixed,
            Placement(0.5, 1.0, 0),
            Placement(0.5, 1.0, 0),
            name="icon_grid_fixed"
        )

        icon_grid = Gtk.Grid()
        icon_grid.set_row_spacing(35)
        icon_grid.set_column_spacing(35)
        row = 1
        column = 0

        # Add the persistent click on everything label
        label = Gtk.Label('Click on each of the app icons')
        add_class(label, 'desktop-label')
        fixed.put(label, 350, 325)

        for info in icon_info:
            (name, f) = info
            icon = Gtk.Button()
            self._desktop_icons[name]['icon'] = Gtk.Image.new_from_file(f)
            icon.set_image(self._desktop_icons[name]['icon'])
            icon.connect('enter-notify-event', self._desktop_icon_enter_cb)
            icon.connect('leave-notify-event', self._desktop_icon_leave_cb)
            icon.set_opacity(self.DESKTOP_ICON_OPACITY)
            attach_cursor_events(icon)

            icon.connect("clicked",
                         self._change_apps_speechbubble_text,
                         name,
                         scene)
            icon_grid.attach(icon, column, row, 1, 1)
            column += 1

            if column >= 7:
                column = 0
                row -= 1

        fixed.put(icon_grid, 40, 380)

        # Pack the speechbubble into a fixed so it the same distance from
        # apps for all resolutions.
        speechbubble_fixed = Gtk.Fixed()
        speechbubble_fixed.set_size_request(1024, 720)
        speechbubble_fixed.put(
            SpeechBubble(
                text='These are your Apps!\n' +
                     'You can make games, songs,\n' +
                     'artworks and more!',
                source=SpeechBubble.BOTTOM
            ),
            300, 100
        )

        scene.add_widget(
            speechbubble_fixed,
            Placement(0.5, 1),
            Placement(0.5, 1),
            name="app_speechbubble"
        )

        return scene

    def _desktop_icon_enter_cb(self, widget, event, user=None):
        if widget.get_opacity() < self.DESKTOP_ICON_ACTIVE_OPACITY:
            widget.set_opacity(self.DESKTOP_ICON_HOVER_OPACITY)

    def _desktop_icon_leave_cb(self, widget, event, user=None):
        if widget.get_opacity() < self.DESKTOP_ICON_ACTIVE_OPACITY:
            widget.set_opacity(self.DESKTOP_ICON_OPACITY)

    def _close_speechbubble(self, widget, event, scene):
        scene.remove_widget("app_speechbubble")

    def _change_apps_speechbubble_text(self, widget, name, scene):
        scene.remove_widget("app_speechbubble")
        widget.set_opacity(self.DESKTOP_ICON_ACTIVE_OPACITY)

        if name in self._desktop_icons:
            text = self._desktop_icons[name]["text"]
            self._desktop_icons[name]['opened'] = True

            sb = SpeechBubble(
                text=text,
                source=SpeechBubble.BOTTOM,
                source_align=self._desktop_icons[name]["source_align"]
            )
            sb.connect('button-release-event', self._close_speechbubble, scene)

            fixed = Gtk.Fixed()
            fixed.set_size_request(1024, 720)
            fixed.put(sb, self._desktop_icons[name]["position"][0],
                      self._desktop_icons[name]["position"][1])

            scene.add_widget(
                fixed,
                Placement(0.5, 1, 0),
                Placement(0.5, 1, 0),
                name="app_speechbubble",
            )

        for icon in self._desktop_icons.values():
            if not icon.get('opened'):
                return True

        if not self._apps_next_button_shown:
            self._apps_next_button_shown = True
            scene.add_widget(
                NextButton(),
                Placement(0.5, 0.3, 0),
                Placement(0.5, 0.4, 0),
                self.next_stage
            )

    def _show_toolbar_next_button(self, scene):
        if not self._toolbar_next_button_shown:
            self._toolbar_next_button_shown = True
            scene.add_widget(
                NextButton(),
                Placement(0.5, 0.5, 0),
                Placement(0.5, 0.5, 0),
                self.fourth_scene
            )

    # TODO: this is a repeat of _change_apps_speechbubble_text
    def _change_toolbar_speechbubble_text(self, widget, scene, name):
        scene.remove_widget("toolbar_speechbubble")

        if name in self._toolbar_icons:
            widget.set_image(self._toolbar_icons[name]["icon"])
            text = self._toolbar_icons[name]["text"]
            position = self._toolbar_icons[name]["position"]
            source_align = self._toolbar_icons[name]["source_align"]

            self._toolbar_icons[name]['opened'] = True
            fixed = Gtk.Fixed()
            fixed.set_size_request(500, 300)

            sb = SpeechBubble(
                text=text,
                source=SpeechBubble.BOTTOM,
                source_align=source_align
            )
            sb.connect('button-release-event', self._close_speechbubble, scene)

            fixed.put(sb, position[0], position[1])
            scene.add_widget(
                fixed,
                Placement(1.0, 1.0),
                Placement(1.0, 1.0),
                name="toolbar_speechbubble"
            )

            # If the icon is in the toolbar, show the next button
            self._show_toolbar_next_button(scene)

    def _add_profile_icon(self, scene, callback=None, use_default=False):
        # We always want to add the widget to the same position in each screen
        scene.add_widget(
            ProfileIcon(use_default),
            Placement(0.03, 0.05, 0),
            Placement(0.03, 0.05, 0),
            callback,
            name="profile_icon"
        )

    def _add_world_icon(self, scene, callback=None, offline=True):
        scene.add_widget(
            WorldIcon(offline),
            Placement(0.97, 0.05, 0),
            Placement(0.97, 0.05, 0),
            callback
        )

    def _add_taskbar(self, scene, attach_callbacks=False):

        # Need to collect the icons from the taskbar
        taskbar = Gtk.EventBox()
        taskbar.get_style_context().add_class("taskbar")

        # Make the the right width and height
        taskbar.set_size_request(scene.get_width(), 44)
        # Get all the icons

        scene.add_widget(
            taskbar,
            Placement(1, 1, 0),
            Placement(1, 1, 0)
        )

        taskbar_dir = os.path.join(os.path.dirname(__file__), "media", "taskbar")
        start_menu = Gtk.Image.new_from_file(os.path.join(taskbar_dir, "startmenu.png"))

        icon_info = [
            ("audio", os.path.join(taskbar_dir, "audio-volume-high.png")),
            ("settings", os.path.join(taskbar_dir, "settings-widget.png")),
            ("updater", os.path.join(taskbar_dir, "widget-no-updates.png")),
            ("wifi", os.path.join(taskbar_dir, "widget-wifi.png")),
            ("help", os.path.join(taskbar_dir, "feedback-widget.png")),
            ("home", os.path.join(taskbar_dir, "home-widget.png"))
        ]

        # Black box to show "how hard" the processor is working
        processor_monitor = Gtk.EventBox()
        processor_monitor.get_style_context().add_class("black")
        processor_monitor.set_size_request(40, 45)

        # Get time
        time_label = Gtk.Label(time.strftime("%H:%M"))
        time_label.get_style_context().add_class("time")
        time_label.set_margin_right(15)

        hbox = Gtk.Box()
        hbox.pack_start(start_menu, False, False, 0)
        hbox.pack_end(processor_monitor, False, False, 1)
        hbox.pack_end(time_label, False, False, 1)

        for info in icon_info:
            (name, f) = info
            button = Gtk.Button()
            icon_widget = Gtk.Image.new_from_file(f)
            if name in self._toolbar_icons:
                self._toolbar_icons[name]['icon'] = icon_widget
            # Don't desaturate without callbacks
            if attach_callbacks:
                bw_icon = desaturate_image(Gtk.Image.new_from_file(f))
                if name in self._toolbar_icons:
                    self._toolbar_icons[name]['bwicon'] = bw_icon
                button.set_image(bw_icon)
            else:
                button.set_image(icon_widget)
            button.get_style_context().add_class("taskbar_button")

            # Only attach the callbacks for certain scene
            if attach_callbacks:
                button.connect("clicked",
                               self._change_toolbar_speechbubble_text,
                               scene,
                               name)
            if name == "audio":
                button.set_margin_right(15)
            hbox.pack_end(button, False, False, 1)

        taskbar.add(hbox)
        taskbar.show_all()
        return taskbar

    def _launch_login(self):
        # Only advance once; Kano World login is discontinued in offline SunQuestOS.
        if not self._login_launched:
            self._login_launched = True
            self._second_scene.remove_widget("world_icon_speechbubble")
            GLib.idle_add(self.third_scene)

    def _launch_login_process_thread(self):
        t = threading.Thread(target=self._launch_login_process)
        t.start()

    def _launch_login_process(self):
        try:
            p = subprocess.Popen(['/usr/bin/kano-login', '-r'])
            p.wait()
        except Exception:
            logger.debug("kano-login failed to launch")

        GLib.idle_add(self._finish_login_thread)

    def _finish_login_thread(self):
        self._ctl.main_window.get_window().set_cursor(None)
        self.third_scene()

    def _create_blur(self):
        blur = Gtk.EventBox()

        screen = Gdk.Screen.get_default()
        width = screen.get_width()
        height = screen.get_height()

        blur.get_style_context().add_class("blur")
        blur.set_size_request(width, height)
        return blur


class CharacterWindow(Gtk.Window):
    def __init__(self, cb, css_path, save_on_close=True):
        super(CharacterWindow, self).__init__()

        apply_styling_to_screen(css_path)
        self.get_style_context().add_class("character_window")
        self.set_decorated(False)
        self.close_cb = cb
        self._save_on_close = save_on_close

        self.char_edit = CharacterCreator(randomise=True, no_sync=True)
        self.char_edit.connect(
            "character_changed",
            self._make_button_sensitive
        )
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(vbox)

        vbox.pack_start(self.char_edit, False, False, 0)
        self._kano_button = KanoButton("OK")
        self._kano_button.connect("clicked", self.close_window)
        self._kano_button.pack_and_align()
        self._kano_button.set_sensitive(not save_on_close)

        self.connect("delete-event", self._on_delete_event)
        self.set_keep_above(True)

        vbox.pack_start(self._kano_button.align, False, False, 10)
        self.show_all()

        self.char_edit.show_pop_up_menu_for_category("judoka-faces")
        self.char_edit.select_category_button("judoka-faces")

    def _on_delete_event(self, widget, event):
        self.destroy()
        GLib.idle_add(self.close_cb)
        return True

    def _make_button_sensitive(self, widget=None):
        self._kano_button.set_sensitive(True)

    def close_window(self, widget):
        if self._save_on_close:
            self.char_edit.save()
        self.destroy()
        GLib.idle_add(self.close_cb)
