# SPDX-License-Identifier: GPL-2.0-only
"""Non-blocking NetworkManager status bridge for the Dashboard (M5.3)."""

import subprocess
import threading

from PyQt5.QtCore import (
    QObject,
    QTimer,
    pyqtProperty,
    pyqtSignal,
    pyqtSlot,
)


def query_network_state(runner=None):
    """Collect (online, network, ip, strength) using nmcli without blocking Qt UI."""
    def command(*args):
        if runner is not None:
            return runner(*args)
        try:
            return subprocess.check_output(
                args,
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=2,
            ).strip()
        except (OSError, subprocess.SubprocessError):
            return ""

    connectivity = command("nmcli", "-t", "-f", "CONNECTIVITY", "general")
    online = connectivity == "full"

    network = ""
    address = ""
    strength = 0

    devices = command("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device", "status")
    for line in devices.splitlines():
        fields = line.split(":", 2)
        if len(fields) != 3:
            continue
        device, kind, state = fields
        if kind not in {"wifi", "ethernet"} or state != "connected":
            continue

        network = command("nmcli", "-g", "GENERAL.CONNECTION", "device", "show", device)
        ip4 = command("nmcli", "-g", "IP4.ADDRESS", "device", "show", device)
        address = ip4.splitlines()[0].split("/")[0] if ip4 else ""
        if not address:
            ip6 = command("nmcli", "-g", "IP6.ADDRESS", "device", "show", device)
            address = ip6.splitlines()[0].split("/")[0] if ip6 else ""

        if kind == "wifi":
            networks = command(
                "nmcli", "-t", "-f", "IN-USE,SIGNAL",
                "device", "wifi", "list", "ifname", device, "--rescan", "no",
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

    return online, network, address, strength


class KanoNetworking(QObject):
    internet_status_change = pyqtSignal()
    update_signal_strength = pyqtSignal()
    _state_ready = pyqtSignal(bool, str, str, int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._online = False
        self._network = ""
        self._ip = ""
        self._strength = 0
        self._refreshing = False
        self._lock = threading.Lock()

        self._state_ready.connect(self._apply_state)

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

    @pyqtSlot(bool, str, str, int)
    def _apply_state(self, online, network, address, strength):
        previous = (self._online, self._network, self._ip)
        previous_strength = self._strength

        self._online = online
        self._network = network
        self._ip = address
        self._strength = strength

        if previous != (online, network, address):
            print(f"[Network] Online={online} Network={network} IP={address}", flush=True)
            self.internet_status_change.emit()

        if previous_strength != strength:
            self.update_signal_strength.emit()

    def _poll_worker(self):
        try:
            online, network, address, strength = query_network_state()
            self._state_ready.emit(online, network, address, strength)
        finally:
            with self._lock:
                self._refreshing = False

    @pyqtSlot()
    def refresh(self):
        with self._lock:
            if self._refreshing:
                return
            self._refreshing = True
        thread = threading.Thread(target=self._poll_worker, daemon=True)
        thread.start()
