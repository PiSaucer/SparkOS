import json
from pathlib import Path

from PyQt5.QtCore import (
    QObject,
    QUrl,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "share/kano-app-catalog"
RECOVERY = ROOT.parent / "rootfs"


def find_icon(name):
    if not name:
        return ""

    names = {name}

    if not Path(name).suffix:
        names.update({
            name + ".png",
            name + ".svg",
            name + ".jpg",
        })

    for directory in (
        RECOVERY / "usr/share/icons/Kano/88x88/apps",
        RECOVERY / "usr/share/icons/Kano/66x66/apps",
        RECOVERY / "usr/share/icons/Kano",
        ROOT / "share",
        RECOVERY / "usr/share/icons",
        RECOVERY / "usr/share/pixmaps",
        RECOVERY / "usr/share/kano-apps",
    ):
        if not directory.exists():
            continue

        for filename in sorted(names):
            for path in directory.rglob(filename):
                if path.is_file():
                    return QUrl.fromLocalFile(
                        str(path)
                    ).toString()

    print(f"[Apps] Missing icon: {name}", flush=True)
    return ""


# Temporarily hidden until hardware support is restored or discontinued
# upstream services are replaced. Original application definitions are retained.
TEMPORARILY_DISABLED_APPS = {
    "pixel-kit",
    "motion-kit",
    "feedback",
    "whatsapp",
    "kano-world",
}


class InstalledAppList(QObject):
    appsChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._apps = []

    @pyqtProperty("QVariantList", notify=appsChanged)
    def apps(self):
        return self._apps

    @pyqtSlot()
    def update(self):
        entries = []

        for path in sorted(CATALOG.glob("*.app")):
            try:
                data = json.loads(
                    path.read_text(encoding="utf-8")
                )

                if data.get("hidden", False):
                    continue

                # Temporarily exclude unsupported hardware kits.
                if data.get("slug", path.stem) in TEMPORARILY_DISABLED_APPS:
                    continue

                data["original_icon"] = data.get("icon", "")
                data["original_launch_command"] = data.get(
                    "launch_command", ""
                )

                # Use application identifiers rather than
                # executing recovered legacy shell commands.
                data["launch_command"] = data.get(
                    "slug", path.stem
                )

                data["icon"] = find_icon(
                    data["original_icon"]
                )

                data.setdefault("priority", 0)

                entries.append(data)

            except (OSError, ValueError, TypeError) as exc:
                print(
                    f"[Apps] Failed to read {path}: {exc}",
                    flush=True,
                )

        entries.sort(
            key=lambda app: (
                -int(app.get("priority", 0)),
                app.get("title", "").casefold(),
            )
        )

        self._apps = entries
        self.appsChanged.emit()

        print(
            f"[Apps] Loaded {len(entries)} original applications",
            flush=True,
        )
