# SPDX-License-Identifier: GPL-2.0-only
"""Unified allowlisted application launcher registry for SunQuestOS (M1.10).

Consolidates legacy Kano command normalization, native desktop app mappings,
optional web links, stubbed/pending titles, and disabled power actions into
one module so the Dashboard and future shells share the same allowlist without
executing arbitrary shell commands from legacy metadata.
"""

from __future__ import annotations

import os
from pathlib import Path
import shlex
import shutil


def sunquestos_root() -> Path:
    env_root = os.environ.get("SUNQUESTOS_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parents[2]


def _which(candidate: str) -> str | None:
    if candidate.startswith("/"):
        return candidate if Path(candidate).is_file() else None
    search_path = os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin")
    parts = [p for p in search_path.split(os.pathsep) if p]
    for extra in ("/usr/games", "/usr/local/games"):
        if extra not in parts:
            parts.append(extra)
    return shutil.which(candidate, path=os.pathsep.join(parts))


ALIASES: dict[str, str] = {
    "kanoOverworld": "story-mode",
    "overworld": "story-mode",
    "kano-overworld": "story-mode",
    "kano-pong": "pong",
    "kano-settings": "settings",
    "kano-wifi-gui": "wifi",
    "kano-internet": "chromium",
    "kano-video-browser": "youtube",
    "kano-profile-gui": "kano-profile",
    "kano-world-launcher": "kano-world",
    "linux-story-gui": "terminal-quest",
    "kano-os": "desktop",
    "classic": "desktop",
    "update": "updater",
    "kano-updater": "updater",
    "kano-login": "kano-profile",
    "make-light": "powerup",
    "make-apps": "kano-code",
    "sonic-pi": "make-music",
    "sonicpi": "make-music",
    "scratch2": "scratch",
    "scratch3": "scratch",
    "lxterminal": "terminal",
    "numptyphysics": "numpty-physics",
    "tuxpaint": "tux-paint",
    "tuxtype": "tux-typing",
    "chromium-browser": "chromium",
    "code": "vscode",
    "thonny": "python-ide",
    "python3-ide": "python-ide",
    "idle3": "python-ide",
}

NATIVE_APPS: dict[str, list[str]] = {
    "files": ["pcmanfm", "thunar"],
    "terminal": ["lxterminal", "xfce4-terminal", "xterm"],
    "chromium": ["chromium", "chromium-browser", "firefox"],
    "settings": ["rpcc", "rc_gui", "lxappearance"],
    "wifi": ["nm-connection-editor"],
    "calculator": ["galculator", "gnome-calculator", "xcalc"],
    "epdfview": ["evince", "atril", "qpdfview"],
    "geany": ["geany"],
    "leafpad": ["leafpad", "mousepad", "gedit"],
    "libreoffice": ["libreoffice"],
    "numpty-physics": ["numptyphysics"],
    "openttd": ["openttd"],
    "painter": ["mtpaint", "gnome-paint", "drawing", "kolourpaint", "mypaint"],
    "scratch": ["/opt/Scratch 3/scratch-desktop", "scratch-desktop", "scratch3", "scratch"],
    "tux-paint": ["tuxpaint"],
    "tux-typing": ["tuxtype"],
    "make-music": ["sonic-pi"],
    "vscode": ["code"],
    "python-ide": ["thonny", "idle3", "idle"],
}

WEB_APPS: dict[str, str] = {
    "youtube": "https://www.youtube.com/",
    "gmail": "https://mail.google.com/",
    "google-drive": "https://drive.google.com/",
    "google-maps": "https://maps.google.com/",
    "wikipedia": "https://www.wikipedia.org/",
    "codecademy": "https://www.codecademy.com/",
}

PENDING: dict[str, str] = {
    "make-minecraft": "Hack Minecraft (requires ARM64 replacement for 32-bit minecraft-pi)",
    "pixel-kit": "Pixel Kit",
    "motion-kit": "Motion Kit",
    "kano-world": "Offline community gallery",
    "updater": "SunQuestOS updater",
    "vnc": "VNC settings",
}

POWER_ACTIONS: frozenset[str] = frozenset({
    "shutdown", "poweroff", "reboot",
    "restart", "logout", "halt",
})


def normalize(program: object, args: object = ()) -> str:
    tokens = [str(program), *(str(a) for a in args)]

    if Path(tokens[0]).name == "kano-dashboard-xapp":
        tokens = tokens[1:]

    if not tokens:
        return ""

    if len(tokens) == 1:
        try:
            tokens = shlex.split(tokens[0])
        except ValueError:
            return ""

    if tokens and Path(tokens[0]).name == "sudo":
        tokens.pop(0)

    if not tokens:
        return ""

    if Path(tokens[0]).name == "touch":
        if len(tokens) != 2:
            return ""
        prefix = "/tmp/dashtest-"
        if not tokens[1].startswith(prefix):
            return ""
        name = tokens[1][len(prefix):]
    else:
        name = Path(tokens[0]).name

    if name.lower() in POWER_ACTIONS:
        return name.lower()

    return ALIASES.get(name, name)


def resolve(program: object, args: object = (), root: Path | None = None):
    """Resolve an allowlisted command to (argv, cwd) or None."""
    base = Path(root).resolve() if root is not None else sunquestos_root()
    name = normalize(program, args)

    if name == "kano-profile":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-profile.py"),
            "--profile",
        ], base

    if name == "story-mode":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-story-mode.py"),
        ], base

    if name == "make-pong":
        return [
            "/usr/bin/python3",
            str(base / "scripts/import-make-pong.py"),
            "run",
        ], base

    if name in {"pong", "flappy-judoka"}:
        return ["/usr/bin/love", "."], base / "apps" / name

    if name == "terminal-quest":
        directory = base / "apps/terminal-quest"
        venv_python = directory / ".venv/bin/python"
        interpreter = str(venv_python) if venv_python.is_file() else "/usr/bin/python3"
        return [interpreter, str(directory / "bin/linux-story-gui")], directory

    if name == "kano-draw":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-make-art.py"),
        ], base

    if name == "kano-code":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-kano-code.py"),
        ], base

    if name == "powerup":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-make-light.py"),
        ], base

    if name == "make-snake":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-make-snake.py"),
            "--terminal",
        ], base

    if name == "credits":
        return [
            "/usr/bin/python3",
            str(base / "scripts/run-credits.py"),
            "--terminal",
        ], base

    if name == "adventure":
        adventure_bin = _which("adventure")
        if not adventure_bin:
            return None
        for term in ("lxterminal", "xfce4-terminal", "xterm"):
            executable = _which(term)
            if executable:
                command = [executable]
                if Path(executable).name == "lxterminal":
                    command.append("--no-remote")
                command.extend(["-e", adventure_bin])
                return command, Path.home()
        return None

    if name == "desktop":
        return ["/usr/bin/true"], Path.home()

    if name in NATIVE_APPS:
        for candidate in NATIVE_APPS[name]:
            executable = _which(candidate)
            if executable:
                exe_name = Path(executable).name
                if exe_name == "sonic-pi" and (base / "scripts/run-sonic-pi.py").is_file():
                    return [
                        "/usr/bin/python3",
                        str(base / "scripts/run-sonic-pi.py"),
                    ], Path.home()
                command = [executable]
                if exe_name == "lxterminal":
                    command.append("--no-remote")
                elif exe_name in {"chromium", "chromium-browser"}:
                    command.extend(["--ozone-platform=wayland", "--log-level=3"])
                elif exe_name == "scratch-desktop":
                    command.append("--log-level=3")
                elif exe_name == "libreoffice":
                    command.append("--nologo")
                elif exe_name == "tuxpaint":
                    command.append("--windowed")
                elif exe_name == "tuxtype":
                    command.append("-w")
                return command, Path.home()
        return None

    if name in WEB_APPS:
        for candidate in ("chromium", "chromium-browser", "firefox"):
            executable = _which(candidate)
            if not executable:
                continue
            command = [executable]
            if candidate in ("chromium", "chromium-browser"):
                command.extend(["--ozone-platform=wayland", "--log-level=3"])
            command.append(WEB_APPS[name])
            return command, Path.home()
        return None

    return None


def unavailable_message(name: str) -> str:
    if name in PENDING:
        return (
            f"{PENDING[name]} has not been "
            "fully restored in SunQuestOS yet."
        )

    if name in POWER_ACTIONS:
        return (
            "Power management is not enabled "
            "in the development preview."
        )

    if name == "adventure":
        return (
            "Adventure requires the Debian 'bsdgames' package "
            "to be installed."
        )

    if name in NATIVE_APPS:
        return (
            f"No compatible installed application "
            f"was found for {name}."
        )

    return f"This legacy command is unavailable: {name}"
