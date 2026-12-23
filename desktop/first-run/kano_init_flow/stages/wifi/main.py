# The wifi world stage
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Modernized for SunQuestOS (Wayland, NetworkManager/nmcli, offline-first).
#

import shutil
import subprocess
import threading

from gi.repository import Gtk, GLib
from kano.gtk3.buttons import KanoButton, OrangeButton
from kano.gtk3.cursor import attach_cursor_events
from kano.logging import logger

from kano_init_flow.stage import Stage
from kano_init_flow.ui.scene import Scene, Placement, ActiveImage
from kano_init_flow.ui.speech_bubble import SpeechBubble
from kano_init_flow.paths import common_media_path
from kano_init_flow.ui.utils import add_class
from kano_init_flow.ui.css import apply_styling_to_screen
from kano_init_flow.ui.components import NextButton


def _nmcli_path():
    return shutil.which('nmcli')


def _is_network_connected():
    """Check local NetworkManager connectivity without contacting external servers."""
    nmcli = _nmcli_path()
    if not nmcli:
        return False
    try:
        res = subprocess.run(
            [nmcli, '-t', '-f', 'STATE', 'general'],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return res.returncode == 0 and res.stdout.strip().startswith('connected')
    except Exception:
        return False


def _scan_wifi_networks():
    """Return a list of (ssid, signal, security) tuples from NetworkManager."""
    nmcli = _nmcli_path()
    if not nmcli:
        return []
    try:
        res = subprocess.run(
            [nmcli, '-t', '-f', 'SSID,SIGNAL,SECURITY', 'device', 'wifi', 'list'],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if res.returncode != 0:
            return []
        seen = {}
        for line in res.stdout.splitlines():
            parts = line.split(':')
            if len(parts) < 3:
                continue
            ssid = parts[0].strip()
            if not ssid:
                continue
            signal = int(parts[1]) if parts[1].isdigit() else 0
            security = parts[2].strip()
            if ssid not in seen or signal > seen[ssid][1]:
                seen[ssid] = (ssid, signal, security)
        return sorted(seen.values(), key=lambda item: item[1], reverse=True)
    except Exception:
        return []


def _connect_wifi(ssid, password=None):
    """Connect to a Wi-Fi network via nmcli without shell interpolation."""
    nmcli = _nmcli_path()
    if not nmcli or not ssid:
        return False, 'NetworkManager is not available.'
    cmd = [nmcli, 'device', 'wifi', 'connect', ssid]
    if password:
        cmd.extend(['password', password])
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        if res.returncode == 0:
            return True, ''
        msg = (res.stderr or res.stdout or 'Could not connect.').strip()
        return False, msg
    except subprocess.TimeoutExpired:
        return False, 'Connection timed out.'
    except Exception as exc:
        return False, str(exc)


class Wifi(Stage):
    """
        The optional internet connection stage.
    """

    id = 'wifi'
    _root = __file__

    def __init__(self, ctl):
        super(Wifi, self).__init__(ctl)
        self._tries = 0
        apply_styling_to_screen(self.css_path('console.css'))

    def first_scene(self):
        s1 = self._setup_first_scene()
        self._ctl.main_window.push(s1)

    def second_scene(self):
        s2 = self._setup_second_scene()
        self._ctl.main_window.push(s2)

    def connected_scene(self):
        s3 = self._setup_connected_scene()
        self._ctl.main_window.push(s3)

    def disconnected_scene(self):
        s4 = self._setup_disconnected_scene()
        self._ctl.main_window.push(s4)

    def new_try(self):
        self._tries += 1

    def next_stage(self):
        self._ctl.next_stage()

    def _setup_first_scene(self):
        scene = Scene(self._ctl.main_window)
        scene.set_background(self.media_path('space-1-bg-4-3.png'),
                             self.media_path('space-1-bg-16-9.png'))

        scene.add_widget(
            Gtk.Image.new_from_file(self.media_path('spaceman.png')),
            Placement(0.9, 0.9, 0.65),
            Placement(0.9, 0.9, 0.75)
        )

        if _is_network_connected():
            copy = [
                'You are already connected!',
                '',
                'Click the console to check',
                'or press NEXT to continue.'
            ]
        else:
            copy = [
                'Wi-Fi is optional in SunQuestOS.',
                '',
                'Click the console to connect,',
                'or press NEXT to stay offline.'
            ]
        sb = SpeechBubble(text='\n'.join(copy), source=SpeechBubble.BOTTOM,
                          scale=scene.scale_factor)
        scene.add_widget(
            sb,
            Placement(0.955, 0.55),
            Placement(0.94, 0.46)
        )

        scene.add_widget(
            ActiveImage(self.media_path('console.gif'),
                        hover=self.media_path('console-hover.gif')),
            Placement(0.35, 0.925, 0.8),
            Placement(0.367, 0.888),
            self.second_scene
        )

        scene.add_widget(
            NextButton(),
            Placement(0.5, 0.96, 0),
            Placement(0.5, 0.96, 0),
            self.next_stage
        )

        return scene

    def _setup_second_scene(self):
        scene = Scene(self._ctl.main_window)
        scene.set_background(common_media_path('blueprint-bg-4-3.png'),
                             common_media_path('blueprint-bg-16-9.png'))

        scene.add_widget(
            WifiConsole(self, self.connected_scene, self.next_stage),
            Placement(0.5, 0.5, 0.0),
            Placement(0.5, 0.5, 0.0)
        )

        return scene

    def _setup_connected_scene(self):
        scene = Scene(self._ctl.main_window)
        scene.set_background(self.media_path('space-2-bg-4-3.png'),
                             self.media_path('space-2-bg-16-9.png'))

        scene.add_widget(
            Gtk.Image.new_from_file(self.media_path('spaceman.png')),
            Placement(0.9, 0.9, 0.65),
            Placement(0.9, 0.9, 0.75)
        )

        scene.add_widget(
            Gtk.Image.new_from_file(self.media_path('rocket.png')),
            Placement(0.697, 0.597, 0.8),
            Placement(0.695, 0.275)
        )

        copy = 'We have signal! Great work.'
        scene.add_widget(
            SpeechBubble(text=copy, source=SpeechBubble.BOTTOM,
                         scale=scene.scale_factor),
            Placement(0.97, 0.57),
            Placement(0.95, 0.46)
        )

        scene.schedule(3, self.next_stage)

        return scene

    def _setup_disconnected_scene(self):
        scene = Scene(self._ctl.main_window)
        scene.set_background(self.media_path('space-1-bg-4-3.png'),
                             self.media_path('space-1-bg-16-9.png'))

        scene.add_widget(
            Gtk.Image.new_from_file(self.media_path('spaceman.png')),
            Placement(0.9, 0.9, 0.65),
            Placement(0.9, 0.9, 0.75)
        )

        scene.add_widget(
            Gtk.Image.new_from_file(self.media_path('console.gif')),
            Placement(0.35, 0.925, 0.8),
            Placement(0.367, 0.888),
            self.second_scene
        )

        copy = [
            'No problem staying offline!',
            'Everything in SunQuestOS works',
            'without an internet connection.',
        ]
        scene.add_widget(
            SpeechBubble(text='\n'.join(copy), source=SpeechBubble.BOTTOM,
                         scale=scene.scale_factor),
            Placement(0.97, 0.57),
            Placement(0.95, 0.46)
        )

        scene.add_widget(
            NextButton(),
            Placement(0.5, 0.99, 0),
            Placement(0.45, 0.99, 0),
            self.next_stage
        )

        return scene


class WifiConsole(Gtk.Overlay):

    def __init__(self, stage, connected_cb, disconnected_cb):
        super(WifiConsole, self).__init__()

        self._stage = stage
        self._connected_cb = connected_cb
        self._disconnected_cb = disconnected_cb

        console_img_path = self._stage.media_path('console-large.png')
        bg = Gtk.Image.new_from_file(console_img_path)
        fixed = Gtk.Fixed()

        self._eb = Gtk.EventBox()
        add_class(self._eb, 'console-content-area')
        self._eb.set_size_request(719, 543)

        self.add(bg)
        self.add_overlay(fixed)
        fixed.put(self._eb, 146, 157)

        self._eb.set_border_width(10)

        self.wifi_screen()

    def wifi_screen(self):
        self._clear()
        self._stage.new_try()
        screen = NativeWifiScreen(
            self._stage,
            self._connected_cb,
            self.troubleshoot_option,
            self._disconnected_cb,
        )
        self._eb.add(screen)
        self._eb.show_all()

    def troubleshoot_option(self):
        self._clear()
        screen = TroubleshootOrDisconnect(
            self._stage,
            self.troubleshoot_ethernet,
            self.are_you_sure
        )
        self._eb.add(screen)
        self._eb.show_all()

    def troubleshoot_ethernet(self):
        self._clear()
        copy = 'If you have access to an ethernet cable, ' +\
               'try using that instead.'
        screen = SlideScreen(
            self._stage,
            self._stage.media_path('ethernet-cable.png'),
            0.0, 0.3, copy, 280,
            self.wifi_screen,
            self.troubleshoot_router
        )

        self._eb.add(screen)
        self._eb.show_all()

    def troubleshoot_router(self):
        self._clear()
        copy = 'Try moving your Raspberry Pi closer to the wireless router.'
        screen = SlideScreen(
            self._stage,
            self._stage.media_path('router.png'),
            1.0, 0.25, copy, 330,
            self.troubleshoot_ethernet,
            self.wifi_screen
        )
        self._eb.add(screen)
        self._eb.show_all()

    def are_you_sure(self):
        self._clear()
        screen = AreYouSure(self._stage,
                            self.wifi_screen,
                            self._disconnected_cb)

        self._eb.add(screen)
        self._eb.show_all()

    def _clear(self):
        for child in self._eb.get_children():
            self._eb.remove(child)


class NativeWifiScreen(Gtk.Box):
    """Wayland-safe NetworkManager panel embedded inside the original console."""

    def __init__(self, stage, connected_cb, fail_cb, skip_cb):
        super(NativeWifiScreen, self).__init__(
            orientation=Gtk.Orientation.VERTICAL, spacing=12
        )
        self._connected_cb = connected_cb
        self._fail_cb = fail_cb
        self._skip_cb = skip_cb
        self._selected_ssid = None
        self._selected_secure = False

        self.set_margin_left(30)
        self.set_margin_right(30)
        self.set_margin_top(20)
        self.set_margin_bottom(20)

        heading = Gtk.Label('Wi-Fi Setup (Optional)')
        add_class(heading, 'console-screen-heading')
        self.pack_start(heading, False, False, 0)

        self._status = Gtk.Label('')
        self._status.set_line_wrap(True)
        self._status.set_justify(Gtk.Justification.CENTER)
        add_class(self._status, 'console-screen-desc')
        self.pack_start(self._status, False, False, 0)

        self._list = Gtk.ListBox()
        self._list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self._list.connect('row-selected', self._on_row_selected)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_size_request(-1, 220)
        scroller.add(self._list)
        self.pack_start(scroller, True, True, 0)

        self._password_entry = Gtk.Entry()
        self._password_entry.set_visibility(False)
        self._password_entry.set_placeholder_text('Wi-Fi password (if required)')
        self._password_entry.connect('activate', lambda _w: self._on_connect())
        self.pack_start(self._password_entry, False, False, 0)

        buttons = Gtk.HBox(False, 12)
        buttons.set_halign(Gtk.Align.CENTER)

        self._refresh_btn = KanoButton('REFRESH', color='blue')
        self._refresh_btn.connect('clicked', lambda _w: self._start_scan())

        self._connect_btn = KanoButton('CONNECT')
        self._connect_btn.set_sensitive(False)
        self._connect_btn.connect('clicked', lambda _w: self._on_connect())

        skip_btn = KanoButton('CONTINUE OFFLINE', color='grey')
        skip_btn.connect('clicked', lambda _w: self._skip_cb())

        buttons.pack_start(self._refresh_btn, False, False, 0)
        buttons.pack_start(self._connect_btn, False, False, 0)
        buttons.pack_start(skip_btn, False, False, 0)
        self.pack_start(buttons, False, False, 6)

        if _is_network_connected():
            self._status.set_text('You are already connected to the network!')
            continue_btn = OrangeButton('CONTINUE')
            continue_btn.connect('clicked', lambda _w: self._connected_cb())
            buttons.pack_start(continue_btn, False, False, 0)
        else:
            self._status.set_text('Choose a network or continue offline.')

        self._start_scan()

    def _clear_list(self):
        for row in self._list.get_children():
            self._list.remove(row)

    def _start_scan(self):
        self._refresh_btn.set_sensitive(False)
        if not _nmcli_path():
            self._status.set_text('NetworkManager (nmcli) not available. You can continue offline.')
            return

        def _worker():
            networks = _scan_wifi_networks()
            GLib.idle_add(self._populate_networks, networks)

        threading.Thread(target=_worker, daemon=True).start()

    def _populate_networks(self, networks):
        self._clear_list()
        self._refresh_btn.set_sensitive(True)
        if not networks:
            self._status.set_text('No Wi-Fi networks found. You can continue offline.')
            return False

        for ssid, signal, security in networks:
            lock = 'Locked' if security else 'Open'
            row = Gtk.ListBoxRow()
            row.ssid = ssid
            row.secure = bool(security)
            label = Gtk.Label('{}  ({}% - {})'.format(ssid, signal, lock))
            label.set_halign(Gtk.Align.START)
            label.set_margin_left(12)
            label.set_margin_right(12)
            label.set_margin_top(6)
            label.set_margin_bottom(6)
            row.add(label)
            self._list.add(row)
        self._list.show_all()
        return False

    def _on_row_selected(self, _listbox, row):
        if row is None:
            self._selected_ssid = None
            self._selected_secure = False
            self._connect_btn.set_sensitive(False)
            return
        self._selected_ssid = row.ssid
        self._selected_secure = row.secure
        self._password_entry.set_sensitive(row.secure)
        self._connect_btn.set_sensitive(True)

    def _on_connect(self):
        if not self._selected_ssid:
            return
        ssid = self._selected_ssid
        password = self._password_entry.get_text() if self._selected_secure else None
        self._connect_btn.set_sensitive(False)
        self._refresh_btn.set_sensitive(False)
        self._status.set_text('Connecting to {}...'.format(ssid))

        def _worker():
            ok, err = _connect_wifi(ssid, password)
            GLib.idle_add(self._on_connect_done, ok, err)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_connect_done(self, ok, err):
        self._password_entry.set_text('')
        self._refresh_btn.set_sensitive(True)
        self._connect_btn.set_sensitive(bool(self._selected_ssid))
        if ok:
            self._connected_cb()
        else:
            logger.warn('Wi-Fi connection failed: {}'.format(err))
            self._fail_cb()
        return False


class TroubleshootOrDisconnect(Gtk.Box):
    def __init__(self, stage, troubleshoot_cb, skip_cb):
        super(TroubleshootOrDisconnect, self).__init__(
            orientation=Gtk.Orientation.VERTICAL
        )

        self._stage = stage

        self.set_hexpand(False)
        self.set_vexpand(False)
        self.set_margin_left(40)
        self.set_margin_right(40)

        desc = Gtk.Label('Oops there was a problem connecting to Wi-Fi.')
        desc.set_line_wrap(True)
        add_class(desc, 'console-screen-desc')

        img_path = self._stage.media_path("troubleshooting.png")
        image = Gtk.Image.new_from_file(img_path)

        troubleshoot = KanoButton('FIX IT')
        troubleshoot.connect('clicked', self._cb_wrapper, troubleshoot_cb)

        skip = KanoButton('SKIP', color="orange")
        skip.connect('clicked', self._cb_wrapper, skip_cb)

        buttons = Gtk.HBox(False, 0)
        buttons.pack_start(troubleshoot, True, True, 20)
        buttons.pack_start(skip, True, True, 0)

        self.pack_start(desc, False, False, 40)
        self.pack_start(image, False, False, 20)
        self.pack_start(buttons, False, False, 30)

    def _cb_wrapper(self, widget, cb):
        cb()
        return True


class AreYouSure(Gtk.Box):
    def __init__(self, stage, try_again_cb, skip_cb):
        super(AreYouSure, self).__init__(orientation=Gtk.Orientation.VERTICAL)

        self._stage = stage

        self.set_hexpand(False)
        self.set_vexpand(False)
        self.set_margin_left(40)
        self.set_margin_right(40)

        heading = Gtk.Label('Stay Offline?')
        heading.set_margin_top(20)
        add_class(heading, 'console-screen-heading')

        desc = Gtk.Label(
            "Core SunQuestOS apps, games, and\n"
            "profiles work completely offline.\n"
            "You can connect to Wi-Fi later."
        )
        desc.set_justify(Gtk.Justification.CENTER)
        desc.set_line_wrap(True)
        add_class(desc, 'console-screen-desc')

        try_again = KanoButton('TRY AGAIN')
        try_again.connect('clicked', self._cb_wrapper, try_again_cb)

        skip = KanoButton('CONTINUE OFFLINE', color="grey")
        skip.connect('clicked', self._cb_wrapper, skip_cb)

        buttons = Gtk.HBox(False, 0)
        buttons.pack_start(try_again, True, True, 20)
        buttons.pack_start(skip, True, True, 0)

        self.pack_start(heading, False, False, 30)
        self.pack_start(desc, False, False, 40)
        self.pack_start(buttons, False, False, 40)

    def _cb_wrapper(self, widget, cb):
        cb()
        return True


class SlideScreen(Gtk.Overlay):
    def __init__(self, stage, bg_path, bg_x_align, bg_y_align, text,
                 text_margin, back_cb, fwd_cb):
        super(SlideScreen, self).__init__()

        self._stage = stage
        bg = Gtk.Image.new_from_file(bg_path)
        align = Gtk.Alignment.new(bg_x_align, bg_y_align, 0, 0)
        align.add(bg)

        self.add(align)

        back = Gtk.Button()
        back_arr = stage.media_path('navigation-arrow-left.png')
        back.add(Gtk.Image.new_from_file(back_arr))
        back.set_halign(Gtk.Align.CENTER)
        back.set_valign(Gtk.Align.CENTER)
        back.set_margin_left(25)
        back.connect('clicked', self._cb_wrapper, back_cb)
        attach_cursor_events(back)

        fwd = Gtk.Button()
        fwd_arr = stage.media_path('navigation-arrow-right.png')
        fwd.add(Gtk.Image.new_from_file(fwd_arr))
        fwd.set_halign(Gtk.Align.CENTER)
        fwd.set_valign(Gtk.Align.CENTER)
        fwd.set_margin_right(25)
        fwd.connect('clicked', self._cb_wrapper, fwd_cb)
        attach_cursor_events(fwd)

        help_text = Gtk.Label(text)
        add_class(help_text, 'console-screen-help-text')
        help_text.set_line_wrap(True)
        help_text.set_justify(Gtk.Justification.CENTER)
        help_text.set_valign(Gtk.Align.CENTER)
        help_text.set_halign(Gtk.Align.CENTER)
        help_text.set_margin_left(20)
        help_text.set_margin_right(20)
        help_text.set_margin_top(text_margin)

        hbox = Gtk.HBox(False, 0)
        hbox.pack_start(back, False, False, 0)
        hbox.pack_start(help_text, True, False, 0)
        hbox.pack_start(fwd, False, False, 0)

        self.add_overlay(hbox)

    def _cb_wrapper(self, widget, cb):
        cb()
        return True
