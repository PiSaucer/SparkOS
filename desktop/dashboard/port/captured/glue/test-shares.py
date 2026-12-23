import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import QQmlEngine, QQmlComponent

from backend.registry import register_types
from backend.shares import ShareList

app = QGuiApplication(sys.argv)
register_types()

engine = QQmlEngine()

for module, typename in (
    ("Kano.Share", "Share"),
    ("Kano.Share", "QShareList"),
    ("QShare", "QShare"),
):
    component = QQmlComponent(engine)

    component.setData(
        f"import {module} 1.0\n{typename} {{}}".encode(),
        QUrl(),
    )

    obj = component.create()

    if obj is None:
        for error in component.errors():
            print(error.toString())
        sys.exit(1)

    print(f"PASS: {module}.{typename}")

catalog = ShareList()
catalog.refresh()

for share in catalog.shares:
    print(
        share.id,
        share.title,
        share.username,
        share.cover,
    )

print(f"Staff Picks: {catalog.length}")

if catalog.length == 0:
    print("WARNING: No offline Staff Picks loaded.")
