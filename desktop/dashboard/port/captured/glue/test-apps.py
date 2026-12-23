import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import QQmlEngine, QQmlComponent

from backend.registry import register_types
from backend.apps import InstalledAppList

app = QGuiApplication(sys.argv)

register_types()

catalog = InstalledAppList()
catalog.update()

assert len(catalog.apps) == 37

print("\nOriginal application catalog:\n")

missing_icons = 0

for entry in catalog.apps:
    if not entry["icon"]:
        missing_icons += 1

    print(
        f'{entry["priority"]:4} '
        f'{entry["title"]:25} '
        f'{entry["launch_command"]:20} '
        f'{"ICON OK" if entry["icon"] else "ICON MISSING"}'
    )

print(f"\nApplications: {len(catalog.apps)}")
print(f"Missing icons: {missing_icons}")

engine = QQmlEngine()
component = QQmlComponent(engine)

component.setData(
    b"""
    import Kano.Apps 1.0

    InstalledAppList {}
    """,
    QUrl(),
)

obj = component.create()

if obj is None:
    for error in component.errors():
        print(error.toString())
    sys.exit(1)

print("PASS: Kano.Apps 1.0")
print("PASS: InstalledAppList instantiated")
print("PASS: Original application catalog")
