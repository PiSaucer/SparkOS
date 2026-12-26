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
        Path("/usr/share/icons/hicolor/128x128/apps"),
        Path("/usr/share/icons/hicolor/256x256/apps"),
        Path("/usr/share/icons/hicolor/scalable/apps"),
        Path("/usr/share/pixmaps"),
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
# upstream services/browsers are replaced.
TEMPORARILY_DISABLED_APPS = {
    "pixel-kit",
    "motion-kit",
    "feedback",
    "whatsapp",
    "kano-world",
    "midori",
    "powerup",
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

        # Ensure Kano Code is always visible on the Dashboard.
        if not any(app.get("slug") in {"kano-code", "make-apps"} for app in entries):
            entries.append({
                "title": "Kano Code",
                "slug": "kano-code",
                "description": "Block and JavaScript coding studio",
                "launch_command": "kano-code",
                "original_launch_command": "kano-code",
                "original_icon": "make-apps",
                "icon": find_icon("make-apps") or find_icon("kano-code"),
                "category": "code",
                "priority": 90,
            })

        # Ensure Scratch 3 is always visible on the Dashboard.
        if not any(app.get("slug") in {"scratch", "scratch2", "scratch3"} for app in entries):
            entries.append({
                "title": "Scratch 3",
                "slug": "scratch",
                "description": "Visual block coding with sprites and sound",
                "launch_command": "scratch",
                "original_launch_command": "scratch3",
                "original_icon": "scratch",
                "icon": find_icon("scratch") or find_icon("scratch3"),
                "category": "code",
                "priority": 85,
            })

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
