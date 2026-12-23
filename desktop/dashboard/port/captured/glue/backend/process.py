import os
import shutil

from PyQt5.QtCore import (
    QObject,
    QProcess,
    QProcessEnvironment,
    QTimer,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)

from backend.power import POWER_ACTIONS, execute_power_action

from backend.commands import (
    SUNQUESTOS,
    NATIVE_APPS,
    WEB_APPS,
    normalize,
    resolve,
    unavailable_message,
)


class Process(QObject):
    profile_changed = pyqtSignal()
    finished = pyqtSignal()
    started = pyqtSignal()
    runningChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self._active_app = None

        from backend.context import refresh_learner_profile
        self.profile_changed.connect(refresh_learner_profile)

        self._process = QProcess(self)

        self._process.setProcessChannelMode(
            QProcess.ForwardedChannels
        )

        self._process.started.connect(self.started)

        self._process.finished.connect(self._finished)

        self._process.errorOccurred.connect(self._error)

        self._process.stateChanged.connect(
            self.runningChanged
        )

    @pyqtProperty(bool, notify=runningChanged)
    def running(self):
        return (
            self._process.state() != QProcess.NotRunning
        )

    def _finished(self, code, status):
        print(f"[Process] Exit code: {code}", flush=True)
        if self._active_app and code == 0:
            print("[Process] Refreshing learner profile", flush=True)
            self.profile_changed.emit()

        self._active_app = None
        self.finished.emit()

    def _error(self, error):
        print(
            "[Process]",
            self._process.errorString(),
            flush=True,
        )

        if error == QProcess.FailedToStart:
            self.finished.emit()

    def _unavailable(self, name):
        message = unavailable_message(name)

        print(f"[Process] {message}", flush=True)

        zenity = shutil.which("zenity")

        if zenity:
            self._process.start(
                zenity,
                [
                    "--info",
                    "--title=SunQuestOS",
                    f"--text={message}",
                    "--width=400",
                ],
            )
        else:
            QTimer.singleShot(0, self.finished.emit)

    @pyqtSlot(str)
    @pyqtSlot(str, "QVariantList")
    def start(self, program, args=None):
        if self.running:
            return

        args = args or []
        name = normalize(program, args)
        self._active_app = name

        if name in POWER_ACTIONS:
            execute_power_action(name)
            QTimer.singleShot(0, self.finished.emit)
            return

        if name == "desktop":
            from PyQt5.QtCore import QCoreApplication

            print(
                "[Process] Returning to Classic Mode",
                flush=True,
            )

            QTimer.singleShot(
                0, QCoreApplication.instance().quit
            )
            return

        result = resolve(program, args)

        if result is None:
            self._unavailable(name)
            return

        command, directory = result

        print(
            f"[Process] {name}: {command}",
            flush=True,
        )

        env = QProcessEnvironment.systemEnvironment()

        env.insert(
            "SUNQUESTOS_COMPAT_ROOT",
            str(SUNQUESTOS / "compatibility"),
        )

        env.insert(
            "PYTHONPATH",
            os.pathsep.join(filter(None, [
                str(SUNQUESTOS / "src"),
                env.value("PYTHONPATH"),
            ])),
        )

        if name == "kano-profile":
            env.insert("GDK_BACKEND", "wayland")

        self._process.setProcessEnvironment(env)

        self._process.setWorkingDirectory(str(directory))

        # Independent desktop applications survive dashboard exit.
        if name in NATIVE_APPS or name in WEB_APPS:
            self._process.setProgram(command[0])
            self._process.setArguments(command[1:])

            success, pid = self._process.startDetached()

            if success:
                print(
                    f"[Process] Detached {name}, PID: {pid}",
                    flush=True,
                )
                self.started.emit()
            else:
                print(
                    f"[Process] Failed to launch {name}: "
                    f"{self._process.errorString()}",
                    flush=True,
                )

            QTimer.singleShot(0, self.finished.emit)
            return

        # Learning applications retain their managed lifecycle.
        self._process.start(command[0], command[1:])
