import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import QQmlEngine, QQmlComponent

from backend.registry import register_types

app = QGuiApplication(sys.argv)

register_types()
engine = QQmlEngine()

tests = {
    "Process": """
        import Kano.Process 1.0
        Process {}
    """,
    "Notifications": """
        import Notifications 1.0
        Notifications {}
    """,
    "QNotification": """
        import QNotification 1.0
        QNotification {}
    """,
    "Updates": """
        import Updates 1.0
        Updates {
            onPackages_available: {}
            onMajor_update_installable: {}
            onMuted_update: {}
        }
    """,
}

failed = 0

for name, source in tests.items():
    component = QQmlComponent(engine)
    component.setData(source.encode(), QUrl())
    obj = component.create()

    if obj is None:
        failed += 1
        print(f"FAIL: {name}")

        for error in component.errors():
            print(error.toString())
    else:
        print(f"PASS: {name}")
        obj.deleteLater()

sys.exit(bool(failed))
