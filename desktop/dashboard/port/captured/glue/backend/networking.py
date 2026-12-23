import subprocess

from PyQt5.QtCore import (
    QObject,
    QTimer,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)


class KanoNetworking(QObject):
    internet_status_change = pyqtSignal()
    update_signal_strength = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self._online = False
        self._network = ""
        self._ip = ""
        self._strength = 0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(5000)

        self.refresh()

    @staticmethod
    def command(*args):
        try:
            return subprocess.check_output(
                args,
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=2,
            ).strip()
        except (OSError, subprocess.SubprocessError):
            return ""

    @pyqtProperty(bool, notify=internet_status_change)
    def internet_available(self):
        return self._online

    @pyqtProperty(str, notify=internet_status_change)
    def network_name(self):
        return self._network

    @pyqtProperty(str, notify=internet_status_change)
    def ip_address(self):
        return self._ip

    @pyqtProperty(int, notify=update_signal_strength)
    def signal_strength(self):
        return self._strength

    @pyqtSlot()
    def refresh(self):
        connectivity = self.command(
            "nmcli", "-t", "-f", "CONNECTIVITY", "general"
        )

        online = connectivity == "full"

        network = ""
        address = ""
        strength = 0

        devices = self.command(
            "nmcli", "-t", "-f",
            "DEVICE,TYPE,STATE", "device", "status"
        )

        for line in devices.splitlines():
            fields = line.split(":", 2)

            if len(fields) != 3:
                continue

            device, kind, state = fields

            if kind not in {"wifi", "ethernet"}:
                continue

            if state != "connected":
                continue

            network = self.command(
                "nmcli", "-g", "GENERAL.CONNECTION",
                "device", "show", device
            )

            address = self.command(
                "nmcli", "-g", "IP4.ADDRESS",
                "device", "show", device
            ).split("\n")[0].split("/")[0]

            if kind == "wifi":
                networks = self.command(
                    "nmcli", "-t", "-f", "IN-USE,SIGNAL",
                    "device", "wifi", "list",
                    "ifname", device, "--rescan", "no"
                )

                for entry in networks.splitlines():
                    if entry.startswith("*:"):
                        try:
                            strength = int(entry.split(":")[1])
                        except ValueError:
                            pass
                        break
            else:
                strength = 100

            break

        previous = (
            self._online,
            self._network,
            self._ip,
        )

        previous_strength = self._strength

        self._online = online
        self._network = network
        self._ip = address
        self._strength = strength

        if previous != (online, network, address):
            print(
                f"[Network] Online={online} "
                f"Network={network} IP={address}",
                flush=True,
            )

            self.internet_status_change.emit()

        if previous_strength != strength:
            self.update_signal_strength.emit()
