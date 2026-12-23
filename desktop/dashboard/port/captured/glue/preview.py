#!/usr/bin/python3

import sys
from pathlib import Path

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import QQmlApplicationEngine, qmlRegisterType
from backend.registry import register_types
from backend.context import install_context

ROOT = Path(__file__).resolve().parent
SHARE = ROOT / "share"

app = QGuiApplication(sys.argv)
app.setApplicationName("SunQuestOS Dashboard Preview")

register_types()

engine = QQmlApplicationEngine()
context_objects = install_context(engine)

for module in (
    "kano-dashboard",
    "kano-app-launcher",
    "kano-qt-sdk",
    "kano-widgets",
):
    path = SHARE / module
    if path.exists():
        engine.addImportPath(str(path))
        print(f"Import path: {path}", flush=True)

entry = (
    SHARE
    / "kano-dashboard"
    / "KanoDashboard"
    / "dashboard.qml"
)

print(f"Loading: {entry}", flush=True)

engine.load(QUrl.fromLocalFile(str(entry)))

if not engine.rootObjects():
    print("Dashboard could not load.")
    sys.exit(1)

sys.exit(app.exec_())
