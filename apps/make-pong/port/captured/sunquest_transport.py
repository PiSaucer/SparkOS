from PyQt6.QtCore import QObject, pyqtSlot


class ApiRequest:
    def __init__(self, fragment):
        self._fragment = fragment

    def fragment(self, *args):
        return self._fragment


class SunQuestTransport(QObject):
    def __init__(self, backend):
        super().__init__(backend)
        self.backend = backend

    @pyqtSlot(str)
    def dispatch(self, request):
        if not request.startswith("api:"):
            return

        self.backend.handle_url(ApiRequest(request))
