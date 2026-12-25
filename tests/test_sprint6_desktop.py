#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Sprint 6 (M5) regression tests for async networking, power actions, and first-run welcome."""

import configparser
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
GLUE = str(ROOT / "desktop/dashboard/port/captured/glue")


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSprint6Networking(unittest.TestCase):
    def test_wifi_ipv4_and_signal(self):
        sys.path.insert(0, GLUE)
        try:
            from backend.networking import query_network_state
            responses = {
                ("nmcli", "-t", "-f", "CONNECTIVITY", "general"): "full",
                ("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device", "status"): "wlan0:wifi:connected",
                ("nmcli", "-g", "GENERAL.CONNECTION", "device", "show", "wlan0"): "HomeWifi",
                ("nmcli", "-g", "IP4.ADDRESS", "device", "show", "wlan0"): "192.168.1.42/24",
                ("nmcli", "-t", "-f", "IN-USE,SIGNAL", "device", "wifi", "list", "ifname", "wlan0", "--rescan", "no"): "*:78\n :30",
            }
            self.assertEqual(
                query_network_state(lambda *args: responses.get(args, "")),
                (True, "HomeWifi", "192.168.1.42", 78),
            )
        finally:
            sys.path.remove(GLUE)

    def test_ethernet_ipv6_fallback(self):
        sys.path.insert(0, GLUE)
        try:
            from backend.networking import query_network_state
            responses = {
                ("nmcli", "-t", "-f", "CONNECTIVITY", "general"): "full",
                ("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device", "status"): "eth0:ethernet:connected",
                ("nmcli", "-g", "GENERAL.CONNECTION", "device", "show", "eth0"): "Wired",
                ("nmcli", "-g", "IP4.ADDRESS", "device", "show", "eth0"): "",
                ("nmcli", "-g", "IP6.ADDRESS", "device", "show", "eth0"): "fd00::1234/64",
            }
            self.assertEqual(
                query_network_state(lambda *args: responses.get(args, "")),
                (True, "Wired", "fd00::1234", 100),
            )
        finally:
            sys.path.remove(GLUE)

    def test_wifi_off_or_missing_nmcli(self):
        sys.path.insert(0, GLUE)
        try:
            from backend.networking import query_network_state
            self.assertEqual(query_network_state(lambda *args: ""), (False, "", "", 0))
        finally:
            sys.path.remove(GLUE)


class TestSprint6Power(unittest.TestCase):
    def test_unsupported_action_returns_false(self):
        power = _load_module("dash_power", "desktop/dashboard/port/captured/glue/backend/power.py")
        self.assertFalse(power.execute_power_action("format-disk"))

    def test_cancel_dialog_prevents_power_action(self):
        power = _load_module("dash_power_cancel", "desktop/dashboard/port/captured/glue/backend/power.py")
        with patch.object(power.shutil, "which", return_value="/usr/bin/zenity"), \
             patch.object(power.subprocess, "run", return_value=SimpleNamespace(returncode=1)) as mock_run:
            self.assertFalse(power.execute_power_action("reboot"))
            self.assertEqual(mock_run.call_count, 1)


class TestSprint6WelcomeAutostart(unittest.TestCase):
    def test_desktop_entry_targets_first_run_and_labwc(self):
        entry = ROOT / "desktop/first-run/xdg/sunquestos-welcome.desktop"
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read(entry, encoding="utf-8")
        section = cfg["Desktop Entry"]
        self.assertIn("--first-run", section["Exec"])
        self.assertIn("labwc", section["OnlyShowIn"])

    def test_per_user_completion_atomic_and_corrupt_safe(self):
        welcome = _load_module("run_welcome", "scripts/run-welcome.py")
        with tempfile.TemporaryDirectory() as tmp:
            status = Path(tmp) / ".init-flow.json"
            self.assertFalse(welcome.is_first_run_completed(status))
            status.write_text("{corrupt", encoding="utf-8")
            self.assertFalse(welcome.is_first_run_completed(status))
            welcome.mark_first_run_completed(location="desktop", path=status)
            self.assertTrue(welcome.is_first_run_completed(status))


if __name__ == "__main__":
    unittest.main()
