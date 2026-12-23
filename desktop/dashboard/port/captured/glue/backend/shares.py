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


class Share(QObject):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self._data = data or {}

    @pyqtProperty(str, constant=True)
    def id(self):
        return str(self._data.get("id", ""))

    @pyqtProperty(str, constant=True)
    def title(self):
        return str(self._data.get("title", ""))

    @pyqtProperty(str, constant=True)
    def username(self):
        return str(self._data.get("username", ""))

    @pyqtProperty(str, constant=True)
    def cover(self):
        return str(self._data.get("cover", ""))

    @pyqtProperty(str, constant=True)
    def description(self):
        return str(self._data.get("description", ""))

    @pyqtProperty(str, constant=True)
    def app_name(self):
        return str(self._data.get("app_name", ""))


class ShareList(QObject):
    sharesChanged = pyqtSignal()
    appNameChanged = pyqtSignal()
    shareCountChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._shares = []
        self._app_name = ""
        self._share_count = 4

    @pyqtProperty("QVariantList", notify=sharesChanged)
    def shares(self):
        return self._shares

    @pyqtProperty(int, notify=sharesChanged)
    def length(self):
        return len(self._shares)

    @pyqtProperty(str, notify=appNameChanged)
    def app_name(self):
        return self._app_name

    @app_name.setter
    def app_name(self, value):
        if value != self._app_name:
            self._app_name = value
            self.appNameChanged.emit()
            self.refresh()

    @pyqtProperty(int, notify=shareCountChanged)
    def share_count(self):
        return self._share_count

    @share_count.setter
    def share_count(self, value):
        value = max(0, int(value))

        if value != self._share_count:
            self._share_count = value
            self.shareCountChanged.emit()
            self.refresh()

    @pyqtSlot()
    def refresh(self):
        entries = []

        for directory in sorted(
            (ROOT / "share").rglob("default_shares")
        ):
            if not directory.is_dir():
                continue

            for path in sorted(directory.rglob("*.json")):
                try:
                    raw = json.loads(
                        path.read_text(encoding="utf-8")
                    )
                except (OSError, ValueError):
                    continue

                if isinstance(raw, list):
                    records = raw
                elif isinstance(raw, dict):
                    records = raw.get("shares", [raw])
                else:
                    continue

                if not isinstance(records, list):
                    continue

                for record in records:
                    if not isinstance(record, dict):
                        continue

                    data = dict(record)

                    data.setdefault(
                        "id",
                        data.get("_id", path.stem),
                    )

                    data.setdefault(
                        "title",
                        data.get("name", path.stem),
                    )

                    cover = data.get("cover", "")

                    if isinstance(cover, str) and cover:
                        filename = Path(cover).name
                        matches = sorted(
                            directory.rglob(filename)
                        )
                    else:
                        matches = []

                    if not matches:
                        matches = sorted(
                            directory.rglob(
                                str(data["id"]) + ".png"
                            )
                        )

                    if not matches:
                        candidate = path.with_suffix(".png")
                        if candidate.is_file():
                            matches = [candidate]

                    data["cover"] = (
                        QUrl.fromLocalFile(
                            str(matches[0])
                        ).toString()
                        if matches else ""
                    )

                    if self._app_name:
                        if data.get("app_name") != self._app_name:
                            continue

                    entries.append(data)

        old = self._shares

        self._shares = [
            Share(self, data)
            for data in entries[:self._share_count]
        ]

        self.sharesChanged.emit()

        for share in old:
            share.deleteLater()

        print(
            f"[Shares] Loaded {len(self._shares)} "
            "offline Staff Picks",
            flush=True,
        )
