# simulation_runner.py
#
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Wayland-compatible simulation runner for Make Light

import base64
import json
import os
import subprocess
import sys
import threading

from gi.repository import GLib, GObject, GdkPixbuf

from make_light.boards.router.runners.lightboard_runner import LightBoardRunner


class SimulationRunner(LightBoardRunner):

    __gsignals__ = {
        'gif-encoded': (GObject.SIGNAL_RUN_LAST, GObject.TYPE_NONE, ()),
        'plug-loaded': (GObject.SIGNAL_RUN_LAST, GObject.TYPE_NONE, ()),
        'plug-error': (GObject.SIGNAL_RUN_LAST, GObject.TYPE_NONE, (GObject.TYPE_PYOBJECT,)),
    }

    def __init__(self, board, anim_widget, debug=False):
        LightBoardRunner.__init__(self, board)

        self.debug = debug
        self.anim_socket = anim_widget
        self.anim_process = None
        self._available = True

        if hasattr(self.anim_socket, 'set_from_file') and self.board and self.board.BOARD_IMAGE_PATH:
            self.anim_socket.set_from_file(self.board.BOARD_IMAGE_PATH)

    def _send_command(self, line):
        proc = self.anim_process
        if proc and proc.poll() is None and proc.stdin:
            try:
                proc.stdin.write(line + '\n')
                proc.stdin.flush()
                return True
            except (BrokenPipeError, OSError):
                return False
        return False

    def run_code(self):
        """Send a signal to the animation worker to start running user code."""
        if not self.anim_process or self.anim_process.poll() is not None:
            self.start_animation_process()
        if self._send_command('START-ANIMATION'):
            self.running = True

    def save_animation(self):
        self._send_command('SAVE-ANIMATION')

    def stop_animation(self):
        self._send_command('QUIT-ANIMATION')

    def _update_widget_png(self, png_bytes):
        if not hasattr(self.anim_socket, 'set_from_pixbuf'):
            return False
        try:
            loader = GdkPixbuf.PixbufLoader.new_with_type('png')
            loader.write(png_bytes)
            loader.close()
            pixbuf = loader.get_pixbuf()
            if pixbuf is not None:
                self.anim_socket.set_from_pixbuf(pixbuf)
        except Exception:
            pass
        return False

    def thr_animation_completed(self, anim_process):
        while anim_process.poll() is None and anim_process.stdout:
            response = anim_process.stdout.readline()
            if not response:
                break
            command = response.rstrip('\n')

            if command.startswith('FRAME '):
                try:
                    png_bytes = base64.b64decode(command[6:])
                    GLib.idle_add(self._update_widget_png, png_bytes)
                except Exception:
                    pass

            elif command == 'ANIMATION-SAVED':
                GLib.idle_add(self.emit, 'gif-encoded')

            elif command == 'ANIMATION-FINISHED':
                self.running = False
                GLib.idle_add(self.emit, 'finished-run', '')

            elif command.startswith('SCRIPT-ENCOUNTERED-ERROR'):
                self.running = False
                payload = command[len('SCRIPT-ENCOUNTERED-ERROR'):].strip()
                error_text = ''
                if payload:
                    try:
                        error_text = json.loads(payload)
                    except ValueError:
                        error_text = payload
                GLib.idle_add(self.emit, 'finished-run', error_text)

            elif command == 'LOADING-COMPLETE':
                GLib.idle_add(self.emit, 'plug-loaded')

            elif command:
                try:
                    error = json.loads(command)
                    if isinstance(error, dict):
                        GLib.idle_add(self.emit, 'plug-error', error)
                except ValueError:
                    pass

    def start_animation_process(self):
        """Start the headless LED simulation worker subprocess."""
        if self.anim_process and self.anim_process.poll() is None:
            return

        if hasattr(self.anim_socket, 'set_from_file') and self.board and self.board.BOARD_IMAGE_PATH:
            self.anim_socket.set_from_file(self.board.BOARD_IMAGE_PATH)

        script_path = os.path.join(
            os.path.dirname(os.path.realpath(__file__)),
            'animation_plug.py',
        )

        command = [sys.executable, script_path]
        if self.debug:
            command.append('debug')

        new_env = os.environ.copy()
        new_env['POWERUP_TEST'] = '1'
        new_env['BOARD'] = self.board.NAME
        py_paths = [p for p in sys.path if p]
        if new_env.get('PYTHONPATH'):
            py_paths.append(new_env['PYTHONPATH'])
        new_env['PYTHONPATH'] = os.pathsep.join(dict.fromkeys(py_paths))

        self.anim_process = subprocess.Popen(
            command,
            env=new_env,
            bufsize=1,
            text=True,
            encoding='utf-8',
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
        )

        self.thread_id_animation_complete = threading.Thread(
            target=self.thr_animation_completed,
            args=(self.anim_process,),
            daemon=True,
        )
        self.thread_id_animation_complete.start()

    def kill_animation_process(self):
        proc = self.anim_process
        self.running = False
        if not proc:
            return
        if proc.poll() is None:
            self.stop_animation()
            try:
                proc.terminate()
                proc.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                proc.kill()
            except OSError:
                pass
        self.anim_process = None

    def kill_code(self):
        if self.running:
            self.kill_animation_process()
            self.start_animation_process()
            GLib.idle_add(self.emit, 'finished-run', '')

    def destroy(self):
        self.kill_animation_process()
