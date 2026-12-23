from PyQt5.QtGui import QGuiApplication
from PyQt5.QtQml import QQmlApplicationEngine

from backend.context import install_context

app = QGuiApplication([])
engine = QQmlApplicationEngine()

objects = install_context(engine)

for name, obj in objects.items():
    assert engine.rootContext().contextProperty(name)
    print(f"PASS: {name}")

profile = objects["kano_profile"]

print("Username:", profile.store.local_username())
print("Make Pong:", profile.store.read_app("make-pong"))
print("Minigames:", profile.store.read_app("love-minigames"))

print("PASS: Shared profile access")
