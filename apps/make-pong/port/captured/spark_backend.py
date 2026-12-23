#!/usr/bin/env python3

import json
import re
import traceback
from pathlib import Path
from urllib.parse import quote, unquote

from PyQt6.QtCore import QObject, QUrl, QTimer


class SparkBackend(QObject):

    def __init__(self, view, root):
        super().__init__(view)

        self.view = view
        self.root = Path(root).resolve()

        self.save_dir = self.root / "user-content" / "Pong-content"
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.game_script = self.save_dir / "pong.py"

        self.game_process = None

        self.profile_path = (
            Path.home() / ".kanoprofile" /
            "apps" / "make-pong" / "state.json"
        )

        self.methods = {
            "save_level_and_calculate_xp_diff":
                self.save_level_and_calculate_xp_diff,
            "save_challenge": self.save_challenge,
            "launch": self.launch,
            "count_new_lines_of_code": self.count_new_lines_of_code,
            "update_stats": self.update_stats,
            "save": self.save,
            "merge_code": self.merge_code,
            "readFile": self.read_file,
            "load_level": self.load_level,
            "get_xp": self.get_xp,
            "arg_level": self.arg_level,
            "play_intro": self.play_intro,
            "play_sound": self.play_sound,
            "log": self.log,
            "exit": self.exit,
        }

        self.view.urlChanged.connect(self.handle_url)

    def handle_url(self, url):
        fragment = url.fragment(
            QUrl.ComponentFormattingOption.FullyEncoded
        )

        if not fragment.startswith("api:"):
            return

        match = re.fullmatch(
            r"api:(\w+)(?:\[(\d+)\])?/(\d+)/(.*)",
            fragment,
        )

        if not match:
            print("[API] Invalid request:", fragment)
            return

        name, timestamp, sequence, raw_args = match.groups()

        args = (
            [unquote(arg) for arg in raw_args.split("/")]
            if raw_args else []
        )

        print(
            f"[API] {name}: {str(args)[:200]}",
            flush=True,
        )

        handler = self.methods.get(name)

        if handler is None:
            print(f"[API] Unsupported method: {name}")
            return

        try:
            result = handler(*args)

            if timestamp is not None:
                if name == "launch" and result == 1:
                    self.wait_for_game(name, timestamp)
                else:
                    self.respond(name, timestamp, result)

        except Exception:
            traceback.print_exc()

    def respond(self, name, timestamp, result):
        if isinstance(result, str):
            result = quote(result, safe="")

        script = (
            "window.backend.trigger_cb("
            f"{json.dumps(name)},"
            f"{int(timestamp)},"
            f"{json.dumps(result)}"
            ");"
        )

        print(f"[API] Responding to {name}", flush=True)

        QTimer.singleShot(
            0,
            lambda: self.view.page().runJavaScript(script)
        )

    def read_file(self, filename):
        path = (self.root / filename).resolve()

        if not path.is_relative_to(self.root):
            raise PermissionError(filename)

        if not path.is_file():
            print(f"[API] Missing file: {path}")
            return ""

        return path.read_text(encoding="utf-8")

    def load_level(self):
        level = int(self.read_profile().get("level", 0))

        if level == 999:
            return 16

        return max(1, min(16, level + 1))

    def get_xp(self):
        rules_path = (
            self.root / "kano-profile" /
            "rules" / "xp.json"
        )

        rules = json.loads(
            rules_path.read_text(encoding="utf-8")
        )["make-pong"]["level"]

        return json.dumps(rules)

    def arg_level(self):
        return None

    def play_intro(self):
        from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
        from PyQt6.QtMultimediaWidgets import QVideoWidget
        from PyQt6.QtWidgets import (
            QDialog, QVBoxLayout, QPushButton
        )
        from PyQt6.QtCore import QUrl

        video = self.root / "kano-media" / "videos" / "pong.mp4"

        if not video.is_file():
            print("[VIDEO] Missing:", video, flush=True)
            return 0

        dialog = QDialog()
        dialog.setWindowTitle("Make Pong")
        dialog.resize(960, 600)

        layout = QVBoxLayout(dialog)

        widget = QVideoWidget(dialog)
        layout.addWidget(widget, 1)

        skip = QPushButton("Skip", dialog)
        layout.addWidget(skip)

        player = QMediaPlayer(dialog)
        audio = QAudioOutput(dialog)
        audio.setVolume(0.75)

        player.setAudioOutput(audio)
        player.setVideoOutput(widget)

        skip.clicked.connect(dialog.accept)

        def media_status(status):
            if status in (
                QMediaPlayer.MediaStatus.EndOfMedia,
                QMediaPlayer.MediaStatus.InvalidMedia,
            ):
                dialog.accept()

        player.mediaStatusChanged.connect(media_status)

        player.errorOccurred.connect(
            lambda *args: dialog.reject()
        )

        player.setSource(QUrl.fromLocalFile(str(video)))

        print("[VIDEO] Playing:", video.name, flush=True)

        player.play()
        dialog.exec()
        player.stop()

        return 1

    def play_sound(self, filename):
        from PyQt6.QtMultimedia import QSoundEffect

        if not hasattr(self, "_sounds"):
            self._sounds = {}

        base = self.root / "make-pong" / "pong"
        media = (self.root / "kano-media").resolve()
        sound_path = (base / filename).resolve()

        if not sound_path.is_relative_to(media):
            raise PermissionError(filename)

        if not sound_path.is_file():
            print("[AUDIO] Missing:", sound_path, flush=True)
            return 0

        key = str(sound_path)

        if key not in self._sounds:
            sound = QSoundEffect(self)
            sound.setSource(QUrl.fromLocalFile(key))
            sound.setVolume(0.75)
            self._sounds[key] = sound

        sound = self._sounds[key]

        if sound.isPlaying():
            sound.stop()

        sound.play()

        print("[AUDIO]", sound_path.name, flush=True)

        return 1

    def log(self, *args):
        print("[KANO LOG]", *args)

    def exit(self):
        self.view.close()


    def count_new_lines_of_code(self, code):
        import difflib

        if not self.game_script.is_file():
            return len(code.splitlines())

        previous = self.game_script.read_text(encoding="utf-8")

        diff = difflib.Differ().compare(
            previous.splitlines(keepends=True),
            code.splitlines(keepends=True)
        )

        return sum(
            line.startswith("+ ") for line in diff
        )

    def update_stats(self, blocks_add, makes, code_lines_add):
        state = self.read_profile()

        increments = {
            "blocks_created": blocks_add,
            "clicked_make": makes,
            "lines_of_code": code_lines_add,
        }

        for key, value in increments.items():
            state[key] = int(state.get(key, 0)) + int(value)

        self.write_profile(state)

        print("[STATS]", state, flush=True)
        return 1

    def save(self, filename, data):
        path = (self.save_dir / filename).resolve()

        if not path.is_relative_to(self.save_dir.resolve()):
            raise PermissionError(filename)

        if path.suffix not in {".py", ".xml", ".json"}:
            raise ValueError("Unsupported file type")

        path.write_text(data, encoding="utf-8")

        print("[SAVE]", path, flush=True)
        return 1

    def merge_code(self, code1=None, code2=None):
        import difflib

        if not code1 or not code2:
            return code1 or code2 or ""

        diff = difflib.Differ().compare(
            code1.splitlines(keepends=True),
            code2.splitlines(keepends=True)
        )

        return "".join(
            line[2:] for line in diff
            if not line.startswith("?")
        )


    def launch(self):
        import os
        import subprocess
        import sys

        if self.game_process is not None:
            if self.game_process.poll() is None:
                print("[GAME] Already running", flush=True)
                return 0

        if not self.game_script.is_file():
            raise FileNotFoundError(self.game_script)

        code = self.game_script.read_text(encoding="utf-8")
        icon = self.root / "assets" / "pong.png"

        if not icon.is_file():
            raise FileNotFoundError(icon)

        code = code.replace(
            '"/usr/share/kano-desktop/icons/pong.png"',
            repr(str(icon))
        )

        # Translate legacy Kano installation paths.
        resource_paths = {
            "/usr/share/fonts/kanux/":
                str(self.root / "fonts" / "kanux") + "/",
            "/usr/share/make-pong/":
                str(self.root / "make-pong") + "/",
            "/usr/share/kano-media/":
                str(self.root / "kano-media") + "/",
            "/usr/share/kano-blocks/":
                str(self.root / "kano-blocks") + "/",
            "/usr/share/kano-toolset/":
                str(self.root / "kano-toolset") + "/",
        }

        for legacy, modern in resource_paths.items():
            code = code.replace(legacy, modern)

        runtime = self.save_dir / "pong-runtime.py"

        compile(code, str(runtime), "exec")
        runtime.write_text(code, encoding="utf-8")

        environment = os.environ.copy()
        environment.setdefault("SDL_VIDEODRIVER", "wayland")

        self.game_process = subprocess.Popen(
            [sys.executable, str(runtime)],
            cwd=str(self.root / "make-pong" / "pong"),
            env=environment
        )

        print(
            "[GAME] Pong launched, PID:",
            self.game_process.pid,
            flush=True
        )

        return 1


    def read_profile(self):
        state = {
            "level": 0,
            "shared": 0,
            "blocks_created": 0,
            "clicked_make": 0,
            "lines_of_code": 0,
        }

        if self.profile_path.is_file():
            state.update(json.loads(
                self.profile_path.read_text(encoding="utf-8")
            ))

        return state

    def write_profile(self, state):
        self.profile_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        temporary = self.profile_path.with_suffix(".tmp")

        temporary.write_text(
            json.dumps(state, indent=4),
            encoding="utf-8"
        )

        temporary.replace(self.profile_path)

    def save_level_and_calculate_xp_diff(self, new_level):
        new_level = int(new_level)

        if not 1 <= new_level <= 17:
            raise ValueError("Invalid challenge level")

        state = self.read_profile()
        old_level = int(state.get("level", 0))

        state["level"] = max(old_level, new_level - 1)

        self.write_profile(state)

        print(
            "[PROFILE] Challenge progress:",
            old_level, "->", state["level"],
            flush=True
        )

        xp_diff = (
            self.calculate_make_pong_xp(state["level"])
            - self.calculate_make_pong_xp(old_level)
        )

        print("[XP] Earned:", xp_diff, flush=True)

        return xp_diff

    def save_challenge(self, filename, description, xml):
        if not filename or Path(filename).name != filename:
            raise ValueError("Invalid project filename")

        marker = "<!--KANO_MAKE-PONG-->"

        if marker not in xml and xml.startswith("<xml>"):
            xml = "<xml>" + marker + xml[len("<xml>"):]

        self.save(filename + ".xml", xml)

        metadata = {
            "title": filename,
            "description": description,
        }

        self.save(
            filename + ".json",
            json.dumps(metadata, indent=4)
        )

        print("[PROJECT] Saved:", filename, flush=True)

        return 1


    def wait_for_game(self, name, timestamp):
        process = self.game_process
        timer = QTimer(self)
        timer.setInterval(100)

        def check_process():
            return_code = process.poll()

            if return_code is None:
                return

            timer.stop()

            print(
                "[GAME] Exit code:",
                return_code,
                flush=True
            )

            self.respond(
                name,
                timestamp,
                1 if return_code == 0 else 0
            )

            timer.deleteLater()

        timer.timeout.connect(check_process)
        timer.start()


    def calculate_make_pong_xp(self, level):
        rules_path = (
            self.root / "kano-profile" /
            "rules" / "xp.json"
        )

        rules = json.loads(
            rules_path.read_text(encoding="utf-8")
        )["make-pong"]["level"]

        return sum(
            int(reward)
            for challenge, reward in rules.items()
            if int(challenge) <= int(level)
        )
