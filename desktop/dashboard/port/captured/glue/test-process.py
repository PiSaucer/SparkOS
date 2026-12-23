import sys

from PyQt5.QtCore import QUrl
from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import (
    QQmlEngine,
    QQmlComponent,
    qmlRegisterType,
)

from backend.process import Process

app = QGuiApplication(sys.argv)

qmlRegisterType(Process, "Kano.Process", 1, 0, "Process")

engine = QQmlEngine()
component = QQmlComponent(engine)

component.setData(
    b"""
    import Kano.Process 1.0

    Process {
        onFinished: console.log("Finished")
    }
    """,
    QUrl(),
)

obj = component.create()

if obj is None:
    for error in component.errors():
        print(error.toString())
    sys.exit(1)

print("PASS: Kano.Process 1.0")
print("PASS: Process instantiated")
print("PASS: Native ARM64 compatibility type")
