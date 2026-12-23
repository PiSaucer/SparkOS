#!/usr/bin/env python3

import sys
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineSettings,
)


class DebugPage(QWebEnginePage):
    def javaScriptConsoleMessage(
        self, level, message, line, source
    ):
        print(
            f"[JS:{level.name}] "
            f"{source}:{line}: {message}",
            flush=True,
        )


root = Path(__file__).resolve().parent
index = root / "make-pong" / "pong" / "index.html"

if not index.is_file():
    sys.exit(f"Missing application entry point: {index}")

app = QApplication(sys.argv)

view = QWebEngineView()
page = DebugPage(view)
view.setPage(page)

settings = view.settings()

settings.setAttribute(
    QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,
    True,
)

settings.setAttribute(
    QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
    False,
)

view.loadFinished.connect(
    lambda ok: print(f"Page loaded: {ok}", flush=True)
)


def monitor_backend(url):
    fragment = url.fragment()

    if fragment.startswith("api:"):
        print(
            f"[KANO API] {fragment}",
            flush=True
        )

# Legacy request monitor disabled; SparkBackend logs requests.

from spark_backend import SparkBackend
backend = SparkBackend(view, root)

from PyQt6.QtWebChannel import QWebChannel
from spark_transport import SparkTransport

channel = QWebChannel(page)
transport = SparkTransport(backend)

channel.registerObject("sparkTransport", transport)
page.setWebChannel(channel)


view.setWindowTitle("Make Pong - SparkOS Preview")
view.resize(1280, 720)
view.load(QUrl.fromLocalFile(str(index)))
view.showMaximized()

sys.exit(app.exec())
