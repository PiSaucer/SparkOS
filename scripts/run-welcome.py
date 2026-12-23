#!/usr/bin/env python3
"""Run the recovered Kano welcome experience (preview or per-user first-run mode)."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / folder) for folder in (
    "compatibility/learner", "src", "desktop/first-run", "core/profiles", "core/toolset"
)]

STAGE_IDS = ("intro", "bugs", "drag-and-drop", "audio-lab", "wifi", "desktop")


def status_file_path():
    """Return the per-user welcome status path honoring HOME."""
    return Path(os.environ.get("HOME") or Path.home()) / ".init-flow.json"


def is_first_run_completed(path=None):
    """Return True if the given user's welcome status file marks completion."""
    target = Path(path) if path is not None else status_file_path()
    if not target.is_file():
        return False
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(isinstance(data, dict) and data.get("completed") is True)


def mark_first_run_completed(location="desktop", path=None):
    """Atomically write the per-user welcome completion flag."""
    target = Path(path) if path is not None else status_file_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"location": location, "completed": True}, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".init-flow-", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return target


def _load_stage_classes(intro_only=False):
    from kano_init_flow.stages.intro import Intro
    if intro_only:
        return [Intro]
    from kano_init_flow.stages.bugs import Bugs
    from kano_init_flow.stages.drag_and_drop import DragAndDrop
    from kano_init_flow.stages.audio_lab import AudioLab
    from kano_init_flow.stages.wifi import Wifi
    from kano_init_flow.stages.desktop import Desktop
    return [Intro, Bugs, DragAndDrop, AudioLab, Wifi, Desktop]


class WelcomeController:
    """Drive the recovered offline welcome stages.

    In preview mode (default), read_only=True prevents saving avatar edits
    and no status file is written. In first-run mode, read_only=False lets
    CharacterWindow save the learner's character and writes ~/.init-flow.json
    when the flow completes.
    """
    return_value = 0

    def __init__(
        self,
        window,
        start_from=None,
        stages=None,
        tour_intro=True,
        first_run=False,
        status_path=None,
    ):
        self.main_window = window
        self._start_from = start_from
        self._stages = list(stages) if stages is not None else _load_stage_classes()
        self._index = 0
        self._tour_intro = tour_intro
        self._touring = False
        self._active_stage = None
        self.first_run = bool(first_run)
        self.read_only = not self.first_run
        self._status_path = status_path

    def first_stage(self):
        if self._start_from:
            for idx, cls in enumerate(self._stages):
                if cls.id == self._start_from:
                    self._index = idx
                    break
            else:
                raise ValueError(f"Unknown welcome stage: {self._start_from}")
        self._launch_current_stage()
        return True

    def _launch_current_stage(self):
        stage_cls = self._stages[self._index]
        self._active_stage = stage_cls(self)
        self._active_stage.first_scene()

    def next_stage(self):
        stage_cls = self._stages[self._index]
        if stage_cls.id == "intro" and self._tour_intro and not self._touring:
            self._touring = True
            self._active_stage.second_scene()
            return

        self._touring = False
        if self._index < len(self._stages) - 1:
            self._index += 1
            self._launch_current_stage()
        else:
            self.complete()

    def complete(self):
        if self.first_run:
            location = self._stages[self._index].id if self._stages else "desktop"
            mark_first_run_completed(location=location, path=self._status_path)
        if self.main_window is not None:
            self.main_window.close()


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Launch the recovered Kano welcome application (offline)."
    )
    parser.add_argument(
        "--first-run",
        action="store_true",
        help="Run per-user first-run mode: exit if ~/.init-flow.json is completed, "
             "save character edits, and mark completion on finish.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="With --first-run, launch even if ~/.init-flow.json already marks completion.",
    )
    parser.add_argument(
        "--status-file",
        default=None,
        help="Override the per-user ~/.init-flow.json completion flag path.",
    )
    parser.add_argument(
        "--intro-only",
        action="store_true",
        help="Run only the original intro screen and three Judoka tour scenes.",
    )
    parser.add_argument(
        "--stage",
        choices=STAGE_IDS,
        default=None,
        help="Start directly at a specific welcome stage.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.first_run and not args.force and is_first_run_completed(args.status_file):
        return 0

    from sunquestos_core.fonts import load_kano_fonts
    load_kano_fonts()
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, Gdk
    from kano_i18n.init import install
    install("kano-init-flow")
    stages = _load_stage_classes(intro_only=args.intro_only)
    from kano_init_flow.ui.main_window import MainWindow

    def _make_controller(window, start_from):
        return WelcomeController(
            window,
            start_from=start_from,
            stages=stages,
            tour_intro=True,
            first_run=args.first_run,
            status_path=args.status_file,
        )

    window = MainWindow(start_from=args.stage, controller=_make_controller)
    window.set_title("Welcome to Kano")
    window.connect("key-press-event", lambda w, e: w.close() if e.keyval == Gdk.KEY_Escape else False)
    window.prepare_first_stage()
    window.fullscreen()
    window.show_all()
    Gtk.main()
    return window.return_value


if __name__ == "__main__":
    sys.exit(main())
