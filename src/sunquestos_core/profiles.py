# SPDX-License-Identifier: GPL-2.0-only
"""Local profile storage compatible with the existing Kano JSON layout."""

import fcntl
import getpass
import json
import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path


MAKE_PONG_DEFAULTS = {
    "level": 0, "shared": 0, "blocks_created": 0,
    "clicked_make": 0, "lines_of_code": 0,
}
SCHEMA_VERSION = 2
MAX_EVENT_QUEUE = 500
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}\Z")


def integer(value, name):
    if type(value) is int:
        result = value
    elif isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        result = int(value)
    else:
        raise ValueError(f"{name} must be a nonnegative integer")
    if result < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return result


class ProfileStore:
    """All cooperating writers use a per-file lock and atomic replacement."""

    def __init__(self, root=None):
        self.root = Path(root) if root is not None else Path.home() / ".kanoprofile"

    def _app_path(self, app):
        if not isinstance(app, str) or not IDENTIFIER.fullmatch(app):
            raise ValueError("Invalid app identifier")
        return self.root / "apps" / app / "state.json"

    @staticmethod
    def _read(path):
        try:
            with path.open(encoding="utf-8") as stream:
                data = json.load(stream)
        except FileNotFoundError:
            return {}
        if not isinstance(data, dict):
            raise ValueError(f"Profile is not a JSON object: {path}")
        return data

    @staticmethod
    @contextmanager
    def _lock(path):
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(str(path) + ".lock", os.O_CREAT | os.O_RDWR, 0o600)
        with os.fdopen(fd, "r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    @staticmethod
    def _replace(path, data):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent,
                prefix=".sunquestos-profile-", delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump(data, stream, indent=4, ensure_ascii=False, allow_nan=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
            directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def _update(self, path, change):
        with self._lock(path):
            state = self._read(path)
            result = change(state)
            self._replace(path, state)
            return result

    def initialize(self, username=None):
        """Create missing local identity fields; preserve every existing field."""
        path = self.root / "profile" / "profile.json"
        username = username or getpass.getuser()

        def initialize_fields(state):
            state.setdefault("username_linux", username)
            state.setdefault("kanoworld_username", None)
            return dict(state)

        return self._update(path, initialize_fields)

    def set_identity(self, username, display_name):
        def update(state):
            state.setdefault("kanoworld_username", None)
            state.update(username_linux=username, display_name=display_name)

        self._update(self.root / "profile" / "profile.json", update)

    def set_avatar(self, character, items, environment):
        """Persist the learner's avatar configuration locally."""
        from datetime import datetime

        if not isinstance(character, str) or not character:
            raise ValueError("Invalid character")

        if not isinstance(environment, str) or not environment:
            raise ValueError("Invalid environment")

        if not isinstance(items, dict) or not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in items.items()
        ):
            raise ValueError("Invalid avatar items")

        path = self.root / "profile" / "profile.json"

        def update(state):
            state["version"] = 2
            state["avatar"] = [character, dict(items)]
            state["environment"] = environment
            state["save_date"] = datetime.now().isoformat()
            return dict(state)

        return self._update(path, update)

    def local_username(self):
        value = self._read(self.root / "profile" / "profile.json").get("username_linux")
        if isinstance(value, str) and value.strip() and "\n" not in value and "\r" not in value:
            return value
        return getpass.getuser()

    def read_app(self, app):
        defaults = MAKE_PONG_DEFAULTS.copy() if app == "make-pong" else {}
        defaults.update(self._read(self._app_path(app)))
        return defaults

    def update_app(self, app, change):
        return self._update(self._app_path(app), change)

    def set_app_state(self, app, data):
        """Replace an app state object atomically. Prefer update_app/set_app_variable to preserve unknown fields."""
        if not isinstance(data, dict):
            raise ValueError("App state must be a JSON object")

        def change(state):
            state.clear()
            state.update(data)
            return dict(state)

        return self._update(self._app_path(app), change)

    def set_app_variable(self, app, key, value):
        if not isinstance(key, str) or not IDENTIFIER.fullmatch(key):
            raise ValueError("Invalid state variable")

        def change(state):
            state[key] = value
            return dict(state)

        return self._update(self._app_path(app), change)

    def increment_app_variable(self, app, key, delta=1):
        if not isinstance(key, str) or not IDENTIFIER.fullmatch(key):
            raise ValueError("Invalid state variable")

        def change(state):
            current = state.get(key, 0)
            if current is None:
                current = 0
            state[key] = current + delta
            return state[key]

        return self._update(self._app_path(app), change)

    def update_app_upwards(self, app, key, value):
        if not isinstance(key, str) or not IDENTIFIER.fullmatch(key):
            raise ValueError("Invalid state variable")

        def change(state):
            current = state.get(key, 0)
            if current is None or current < value:
                state[key] = value
            return state.get(key)

        return self._update(self._app_path(app), change)

    def get(self, app, key):
        if not isinstance(key, str) or not IDENTIFIER.fullmatch(key):
            raise ValueError("Invalid state variable")
        return self.read_app(app).get(key)

    def levels(self, app):
        data = self.read_app(app)
        return integer(data.get("level", 0), "level"), integer(data.get("shared", 0), "shared")

    def update_make_pong_stats(self, blocks, makes, lines):
        increments = {
            "blocks_created": integer(blocks, "blocks_created"),
            "clicked_make": integer(makes, "clicked_make"),
            "lines_of_code": integer(lines, "lines_of_code"),
        }

        def change(state):
            for key, value in MAKE_PONG_DEFAULTS.items():
                state.setdefault(key, value)
            for key, delta in increments.items():
                state[key] = integer(state[key], key) + delta
            return dict(state)

        return self._update(self._app_path("make-pong"), change)

    def advance_make_pong(self, completed):
        completed = integer(completed, "completed")
        if completed > 16:
            raise ValueError("Make Pong has only 16 challenges")

        def change(state):
            for key, value in MAKE_PONG_DEFAULTS.items():
                state.setdefault(key, value)
            old = integer(state["level"], "level")
            state["level"] = max(old, completed)
            return old, state["level"]

        return self._update(self._app_path("make-pong"), change)

    def save_story_progress(self, percentage):
        percentage = integer(percentage, "discovered")
        if percentage > 100:
            raise ValueError("Story discovery cannot exceed 100%")
        self._update(self._app_path("kano-overworld"),
                     lambda state: state.update(discovered=percentage))

    def save_minigame(self, key, value):
        if key == "pong_result":
            if not isinstance(value, str) or not re.fullmatch(r"[0-3],[0-3]", value):
                raise ValueError("Pong result must contain two goals separated by a comma")
            player, opponent = map(int, value.split(","))
            if (player == 3) == (opponent == 3):
                raise ValueError("A finished Pong match needs exactly one winner")
        elif key == "flappy_judoka_best_score":
            value = integer(value, key)
        else:
            raise ValueError("Unsupported minigame variable")

        def change(state):
            if key == "flappy_judoka_best_score":
                state[key] = max(integer(state.get(key, 0), key), value)
            else:
                state[key] = value
            return state[key]

        return self._update(self._app_path("love-minigames"), change)

    def list_apps(self):
        apps_dir = self.root / "apps"
        if not apps_dir.is_dir():
            return []
        return sorted(
            p.name for p in apps_dir.iterdir()
            if p.is_dir() and IDENTIFIER.fullmatch(p.name) and (p / "state.json").is_file()
        )

    def export_backup(self, destination):
        """Write a versioned, non-destructive JSON snapshot of profile and app states."""
        dest = Path(destination)
        profile_path = self.root / "profile" / "profile.json"
        profile_data = self._read(profile_path)
        apps_data = {app: self._read(self._app_path(app)) for app in self.list_apps()}
        snapshot = {
            "schema_version": SCHEMA_VERSION,
            "format": "sunquestos-profile-backup",
            "profile": profile_data,
            "apps": apps_data,
        }
        dest.parent.mkdir(parents=True, exist_ok=True)
        self._replace(dest, snapshot)
        return snapshot

    def import_backup(self, source, overwrite=False):
        """Validate and restore/merge a profile backup without clobbering malformed files."""
        src = Path(source)
        data = self._read(src)
        if data.get("format") != "sunquestos-profile-backup":
            raise ValueError("Unsupported backup format")
        if data.get("schema_version") not in (1, 2, SCHEMA_VERSION):
            raise ValueError("Unsupported backup schema_version")
        profile_in = data.get("profile", {})
        apps_in = data.get("apps", {})
        if not isinstance(profile_in, dict) or not isinstance(apps_in, dict):
            raise ValueError("Invalid backup payload")

        def apply_profile(state):
            if overwrite:
                state.clear()
                state.update(profile_in)
            else:
                for key, value in profile_in.items():
                    state.setdefault(key, value)

        self._update(self.root / "profile" / "profile.json", apply_profile)
        for app, app_state in apps_in.items():
            if not isinstance(app_state, dict):
                raise ValueError(f"Invalid app state for {app}")
            self._app_path(app)  # validate identifier

            def apply_app(state, incoming=app_state):
                if overwrite:
                    state.clear()
                    state.update(incoming)
                else:
                    for key, value in incoming.items():
                        state.setdefault(key, value)

            self._update(self._app_path(app), apply_app)
        return True

    def _events_path(self):
        return self.root / "events" / "queue.json"

    def record_achievement_event(self, event_type, app, detail=None):
        """Append a bounded local-only achievement event (never sends over network)."""
        from datetime import datetime, timezone

        if not isinstance(event_type, str) or not IDENTIFIER.fullmatch(event_type):
            raise ValueError("Invalid event_type")
        if not isinstance(app, str) or not IDENTIFIER.fullmatch(app):
            raise ValueError("Invalid app identifier")
        entry = {
            "event_type": event_type,
            "app": app,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "detail": detail if isinstance(detail, (dict, str, int, float, bool, type(None))) else str(detail),
        }

        def append(state):
            items = state.setdefault("events", [])
            if not isinstance(items, list):
                raise ValueError("Corrupt event queue")
            items.append(entry)
            if len(items) > MAX_EVENT_QUEUE:
                del items[:-MAX_EVENT_QUEUE]
            return entry

        return self._update(self._events_path(), append)

    def list_achievement_events(self):
        data = self._read(self._events_path())
        events = data.get("events", [])
        return list(events) if isinstance(events, list) else []
