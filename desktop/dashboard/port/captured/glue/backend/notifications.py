from PyQt5.QtCore import (
    QObject,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)


class QNotification(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)

    image_path = pyqtProperty(str, lambda self: "", constant=True)
    title = pyqtProperty(str, lambda self: "", constant=True)
    byline = pyqtProperty(str, lambda self: "", constant=True)
    command = pyqtProperty(str, lambda self: "", constant=True)

    button_1_required = pyqtProperty(bool, lambda self: False, constant=True)
    button_1_label = pyqtProperty(str, lambda self: "", constant=True)
    button_1_colour = pyqtProperty(str, lambda self: "", constant=True)
    button_1_hover = pyqtProperty(str, lambda self: "", constant=True)
    button_1_command = pyqtProperty(str, lambda self: "", constant=True)

    button_2_required = pyqtProperty(bool, lambda self: False, constant=True)
    button_2_label = pyqtProperty(str, lambda self: "", constant=True)
    button_2_colour = pyqtProperty(str, lambda self: "", constant=True)
    button_2_hover = pyqtProperty(str, lambda self: "", constant=True)
    button_2_command = pyqtProperty(str, lambda self: "", constant=True)


class Notifications(QObject):
    notificationsChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._notifications = []

    @pyqtProperty("QVariantList", notify=notificationsChanged)
    def notifications(self):
        return self._notifications

    @pyqtSlot()
    def clear_queue(self):
        self._notifications.clear()
        self.notificationsChanged.emit()
