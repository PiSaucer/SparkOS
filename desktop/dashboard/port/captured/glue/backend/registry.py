from PyQt5.QtQml import qmlRegisterType

from backend.process import Process
from backend.shares import Share, ShareList
from backend.apps import InstalledAppList
from backend.notifications import Notifications, QNotification
from backend.updates import Updates


def register_types():
    types = [
        (Share, "Kano.Share", "Share"),
        (ShareList, "Kano.Share", "QShareList"),
        (Share, "QShare", "QShare"),
        (InstalledAppList, "Kano.Apps", "InstalledAppList"),
        (Process, "Kano.Process", "Process"),
        (Notifications, "Notifications", "Notifications"),
        (QNotification, "QNotification", "QNotification"),
        (Updates, "Updates", "Updates"),
    ]

    for cls, module, name in types:
        qmlRegisterType(cls, module, 1, 0, name)
        print(f"[SunQuestOS] Registered {module}: {name}", flush=True)
