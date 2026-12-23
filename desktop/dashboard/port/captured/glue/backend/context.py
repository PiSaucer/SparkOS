import sys
from pathlib import Path

from PyQt5.QtCore import (
    QObject, pyqtSignal, pyqtSlot, pyqtProperty
)

SUNQUESTOS = Path(__import__("os").environ.get("SUNQUESTOS_ROOT", str(Path.home() / "Projects/SunQuestOS")))
sys.path[:0] = [str(SUNQUESTOS / path) for path in (
    "compatibility/learner", "src", "core/profiles", "core/toolset"
)]

from kano_i18n.init import install
install("kano-profile")
from kano_profile import badges
from sunquestos_core.accounts import identity

from sunquestos_core.profiles import ProfileStore


class GridControl(QObject):
    change_page = pyqtSignal(int)
    next_page = pyqtSignal()
    previous_page = pyqtSignal()
    refresh = pyqtSignal()


class AppState(QObject):
    fade_in = pyqtSignal()
    @pyqtSlot()
    def fade_out(self):
        # Keep the dashboard visible behind applications.
        # Modern Wayland applications manage their own windows.
        pass
    change_view = pyqtSignal(str)
    open_view = pyqtSignal(str)
    play_click_sound = pyqtSignal()
    play_hover_sound = pyqtSignal()
    play_open_sound = pyqtSignal()
    global_click = pyqtSignal(float, float)
    global_scope_changed = pyqtSignal()
    app_grid_control_changed = pyqtSignal()
    open_notification_list = pyqtSignal()
    close_notification_list = pyqtSignal()
    refresh = pyqtSignal()
    show_speaker_warning = pyqtProperty(
        bool, lambda self: False, constant=True
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scope = None
        self._grid = None

    @pyqtProperty(QObject, notify=app_grid_control_changed)
    def app_grid_control(self):
        return self._grid

    @app_grid_control.setter
    def app_grid_control(self, value):
        if self._grid is not value:
            self._grid = value
            self.app_grid_control_changed.emit()

    @pyqtProperty(QObject, notify=global_scope_changed)
    def global_scope(self):
        return self._scope

    @global_scope.setter
    def global_scope(self, value):
        if value != self._scope:
            self._scope = value
            self.global_scope_changed.emit()

    is_KanoCKC = pyqtProperty(
        bool, lambda self: False, constant=True
    )

    showBackgroundUpdates = pyqtProperty(
        bool, lambda self: False, constant=True
    )

    showBootWarning = pyqtProperty(
        bool, lambda self: False, constant=True
    )

    showFeedbackWidget = pyqtProperty(
        bool, lambda self: False, constant=True
    )

    upgradeCommand = pyqtProperty(
        str, lambda self: "", constant=True
    )

    @pyqtSlot()
    def dismiss_speaker_warning(self):
        pass

    @pyqtSlot()
    def updates_set_completed(self):
        pass

    @pyqtSlot()
    def updates_set_postpone(self):
        pass

    @pyqtSlot(str)
    def set_feedback_control_file(self, value):
        pass


class KanoProfile(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.store = ProfileStore()
        self.store.set_identity(*identity())

    @pyqtSlot(result=int)
    def calculate_xp(self):
        return badges.calculate_xp()

    @pyqtSlot(result=int)
    def calculate_kano_level(self):
        return badges.calculate_kano_level()[0]

    @pyqtSlot(result=float)
    def get_progress_to_next_level(self):
        return badges.calculate_kano_level()[1]

    @pyqtSlot(result=int)
    def get_xp_to_next_level(self):
        _, current, target = badges.calculate_min_current_max_xp()
        return 0 if target == float("inf") else target - current

    @pyqtSlot(result=int)
    def get_story_progress(self):
        try:
            value = self.store.get("kano-overworld", "discovered")
        except (OSError, ValueError):
            return 0
        return value if type(value) is int and 0 <= value <= 100 else 0

    @pyqtSlot(result=str)
    def story_preview(self):
        import os
        data = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
        path = Path(data) / "love/kanoOverworld/lastPosition.png"
        try:
            return f"{path.as_uri()}?v={path.stat().st_mtime_ns}"
        except (OSError, ValueError):
            return ""

    @pyqtSlot(result=str)
    def get_avatar_circ_image_path(self):
        from pathlib import Path

        avatar = (
            Path.home()
            / ".character-content"
            / "character_circ_ring.png"
        )

        if avatar.is_file():
            revision = avatar.stat().st_mtime_ns
            return f"{avatar.as_uri()}?v={revision}"

        return ""

    @pyqtSlot(str)
    @pyqtSlot(str, str)
    def track_action(self, *args):
        pass

    @pyqtSlot(str, "QVariant")
    def track_data(self, *args):
        pass


class KanoWorld(QObject):
    def __init__(self, profile, parent=None):
        super().__init__(parent)
        self.profile = profile

    @pyqtSlot(result=str)
    def get_username(self):
        return identity()[1]

    @pyqtSlot(result=bool)
    def is_registered(self):
        return False


class KanoAudio(QObject):
    volume_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._volume = 50

    @pyqtProperty(int, notify=volume_changed)
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value):
        self.set_volume(value)

    @pyqtSlot(int)
    def set_volume(self, value):
        self._volume = max(0, min(100, value))
        self.volume_changed.emit()

    @pyqtSlot()
    def update_volume(self):
        self.volume_changed.emit()


from backend.networking import KanoNetworking


_dashboard_app_state = None


def refresh_learner_profile():
    if _dashboard_app_state is not None:
        print("[Context] Refreshing dashboard profile", flush=True)
        _dashboard_app_state.refresh.emit()


def install_context(engine):
    global _dashboard_app_state
    context = engine.rootContext()

    profile = KanoProfile(engine)

    objects = {
        "app_state": AppState(engine),
        "kano_profile": profile,
        "kano_world": KanoWorld(profile, engine),
        "kano_audio": KanoAudio(engine),
        "kano_networking": KanoNetworking(engine),
    }

    _dashboard_app_state = objects["app_state"]

    for name, obj in objects.items():
        context.setContextProperty(name, obj)
        print(f"[Context] Registered {name}", flush=True)

    context.setContextProperty(
        "home_dir", str(Path.home())
    )

    return objects
