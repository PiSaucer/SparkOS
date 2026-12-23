from PyQt5.QtCore import (
    QObject,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)


class Updates(QObject):
    packagesChanged = pyqtSignal(name="packages_available")
    majorUpdateChanged = pyqtSignal(name="major_update_installable")
    mutedChanged = pyqtSignal(name="muted_update")

    def __init__(self, parent=None):
        super().__init__(parent)
        self._muted = False

    @pyqtProperty("QVariantList", notify=packagesChanged)
    def packages_available(self):
        return []

    @pyqtProperty(bool, notify=majorUpdateChanged)
    def major_update_installable(self):
        return False

    @pyqtProperty(bool, notify=mutedChanged)
    def update_muted(self):
        return self._muted

    @update_muted.setter
    def update_muted(self, value):
        value = bool(value)

        if value != self._muted:
            self._muted = value
            self.mutedChanged.emit()

    @pyqtSlot(bool)
    def mute_update(self, value):
        self.update_muted = value
