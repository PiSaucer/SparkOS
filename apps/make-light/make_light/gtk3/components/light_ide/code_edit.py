# code_edit.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Controls the widget where the user enters python code.

import os
import re

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk, GObject

GtkSource = None
for _ver in ('4', '3.0'):
    try:
        gi.require_version('GtkSource', _ver)
        from gi.repository import GtkSource as _GtkSource
        GtkSource = _GtkSource
        break
    except (ValueError, ImportError):
        continue

from kano.gtk3.scrolled_window import ScrolledWindow
from kano.logging import logger

from make_light.boards.router import BOARD_ROUTER
from make_light.gtk3.components.light_ide.make_button import MakeButton
from make_light.gtk3.dimensions import HEADER_BUTTON_HEIGHT
from make_light.paths import CHALLENGES_DIR, TEMP_DIR, ensure_runtime_dirs


class CodeEdit(Gtk.Box):
    """Controls the code editor widget."""

    tmp_file = os.path.join(TEMP_DIR, "powerup-code.py")
    tmp_fileA = os.path.join(TEMP_DIR, "powerup-code-all.py")
    preamble_length = 0
    code_length = 0

    tpath = CHALLENGES_DIR

    __gsignals__ = {
        "finished-process": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, ()),
        "started-process": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, ()),
        "code-changed": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, (GObject.TYPE_PYOBJECT,)),
        'make': (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, ()),
        'kill': (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, ()),
    }

    def __init__(self):
        Gtk.Box.__init__(self, orientation=Gtk.Orientation.VERTICAL)

        self.set_vexpand(True)
        self.get_style_context().add_class("code_edit")

        scrolled_window = ScrolledWindow()
        scrolled_window.apply_styling_to_widget()
        scrolled_window.set_margin_top(20)
        scrolled_window.set_margin_bottom(20)
        scrolled_window.set_margin_start(10)
        scrolled_window.set_margin_end(20)
        self.pack_start(scrolled_window, True, True, 0)

        self.indent_re = re.compile(r':\s*$')

        self.code = self.setup_code_widget()
        scrolled_window.add(self.code)

        self.make_button = MakeButton()
        self.make_button.connect('make', self._on_make)
        self.make_button.connect('kill', self._on_kill)
        self.make_button.set_size_request(-1, HEADER_BUTTON_HEIGHT)
        self.pack_start(self.make_button, False, False, 0)

        self.check_widget = CheckCodeWidget()
        self.pack_start(self.check_widget, False, False, 0)

        BOARD_ROUTER.connect('finished-run', self.finished_run)
        BOARD_ROUTER.connect('powerup-status', self.set_powerup_status)
        BOARD_ROUTER.connect('error', self.set_error)

    def _on_make(self, button=None):
        self.clear_error()
        self.emit('make')

    def _on_kill(self, button=None):
        self.emit('kill')

    def give_focus(self, window):
        window.set_focus(self.code)

    def set_powerup_status(self, widget, detected, setup_complete, powerup_available):
        if detected and not powerup_available:
            message = 'Warming up...' if not setup_complete else 'Not connected'
            self.make_button.set_sensitive(False)
        elif powerup_available:
            message = 'Connected'
            self.check_widget.success()
            self.make_button.set_sensitive(True)
        else:
            message = 'Not connected'

        self.check_widget.set_text('The Powerup LED Kit is {}'.format(message))

    def hide_check_widget(self):
        self.check_widget.hide()

    def signal_code_changed(self, buffer):
        self.emit("code-changed", self)

    def _get_indentation_chars(self, source_view):
        indentation_chars = '\t'

        if hasattr(source_view, 'get_insert_spaces_instead_of_tabs') and source_view.get_insert_spaces_instead_of_tabs():
            width = source_view.get_indent_width()
            if width == -1:
                width = source_view.get_tab_width()
            indentation_chars = ' ' * width

        return indentation_chars

    def inserted(self, widget, location, inserted_text, length, source_view):
        if inserted_text != "\n":
            return

        start = location.copy()
        start.backward_line()
        end = location
        prev_line_text = widget.get_text(start, end, False)

        if not self.indent_re.search(prev_line_text):
            return

        indentation_chars = self._get_indentation_chars(source_view)
        widget.insert(location, indentation_chars)

        cursor = widget.get_property('cursor-position')
        new_loc = widget.get_iter_at_offset(cursor)
        location.assign(new_loc)

    def setup_code_widget(self):
        if GtkSource is not None:
            buffer_python = GtkSource.Buffer()
            code = GtkSource.View.new_with_buffer(buffer_python)
            code.set_show_line_numbers(True)
            code.set_insert_spaces_instead_of_tabs(False)
            code.set_tab_width(4)
            code.set_indent_width(4)
            code.set_auto_indent(True)
            code.set_highlight_current_line(False)

            lang_manager = GtkSource.LanguageManager.get_default()
            lang = lang_manager.get_language('python3') or lang_manager.get_language('python')
            if lang is not None:
                buffer_python.set_language(lang)
        else:
            buffer_python = Gtk.TextBuffer()
            code = Gtk.TextView.new_with_buffer(buffer_python)

        code.set_left_margin(15)
        code.set_right_margin(15)
        code.set_border_window_size(Gtk.TextWindowType.TOP, 3)
        code.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

        buffer_python.connect("changed", self.signal_code_changed)
        buffer_python.connect_after("insert-text", self.inserted, code)

        code.get_style_context().add_class("code_edit")

        return code

    def get_code(self):
        code_buf = self.code.get_buffer()
        start_iter = code_buf.get_start_iter()
        end_iter = code_buf.get_end_iter()
        return code_buf.get_text(start_iter, end_iter, True)

    def get_last_code_line(self):
        code_buf = self.code.get_buffer()
        lines = code_buf.get_line_count()
        start_iter = code_buf.get_iter_at_line(lines - 1)
        end_iter = code_buf.get_end_iter()
        return code_buf.get_text(start_iter, end_iter, True)

    def set_code(self, text):
        self.code.get_buffer().set_text(text)

    def run_available(self):
        return True

    def run_code(self):
        ensure_runtime_dirs()
        self.emit("started-process")
        success = self._write_code_to_file()
        if not success:
            GLib.idle_add(self.finished_run, None, 'Error writing the code')
            return

        preamble = BOARD_ROUTER.board.preamble
        self.preamble_length = len(preamble.splitlines())

        with open(self.tmp_file, 'r', encoding='utf-8') as f:
            code = f.read()
        self.code_length = max(1, len(code.splitlines()))

        postamble = BOARD_ROUTER.board.postamble

        try:
            with open(self.tmp_fileA, 'w', encoding='utf-8') as f:
                f.write(preamble + code + postamble)
        except OSError as e:
            logger.error('Error collecting code (preamble + postamble): {}'.format(e))
            GLib.idle_add(self.finished_run, None, 'Error preprocessing the code')
            return

        if self.run_available():
            BOARD_ROUTER.run_code(self.tmp_fileA)

    def connect_buffer_signal(self, *args):
        code_buf = self.code.get_buffer()
        code_buf.connect(*args)

    def kill_code(self):
        if BOARD_ROUTER.is_running():
            BOARD_ROUTER.kill_code()
        else:
            self.finished_run(None, '')

    def finished_run(self, widget, error):
        self.set_error(widget, error)
        self.emit("finished-process")
        self.make_button.revert_to_make()

    def set_error(self, widget, stderr):
        if not stderr:
            return

        matches = list(re.finditer(
            r'File "(?P<path>[^"]+)", line (?P<line>\d+)(?:, in [^\n]+)?\n(?:\s+(?P<code>[^\n]+)\n)?',
            stderr,
        ))
        error_lines = [ln.strip() for ln in stderr.strip().splitlines() if ln.strip()]
        summary = error_lines[-1] if error_lines else 'Execution error'

        if matches:
            last = matches[-1].groupdict()
            line_number = int(last['line']) - self.preamble_length
            if 1 <= line_number <= self.code_length:
                error_message = 'Error on Line {}:\n\t{}'.format(line_number, summary)
            else:
                error_message = 'Error:\n\t{}'.format(summary)
        else:
            error_message = 'Error:\n\t{}'.format(summary)

        self.check_widget.error()
        self.check_widget.set_text(error_message)

    def clear_error(self):
        self.check_widget.clear()

    def _write_code_to_file(self):
        ensure_runtime_dirs()
        code = self.get_code()
        try:
            with open(self.tmp_file, "w", encoding='utf-8') as f:
                f.write(code)
        except OSError as exc_err:
            logger.error("Couldn't write the code to file [{}]".format(exc_err))
            return False
        return True


class CheckCodeWidget(Gtk.Label):
    """Manages the status area below the code edit area."""

    def __init__(self):
        Gtk.Label.__init__(self)
        self.get_style_context().add_class("check_code")

    def error(self):
        self.get_style_context().add_class("error")
        self.get_style_context().remove_class("success")
        self.show_all()

    def clear(self):
        self.get_style_context().remove_class("error")
        self.get_style_context().remove_class("success")
        self.set_text("")

    def success(self):
        self.set_text("No errors - your syntax looks good!")
        self.get_style_context().remove_class("error")
        self.get_style_context().add_class("success")
        self.show_all()
