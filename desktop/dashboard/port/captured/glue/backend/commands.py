import shutil
import shlex
from pathlib import Path

SUNQUESTOS = Path(__import__("os").environ.get("SUNQUESTOS_ROOT", str(Path.home() / "Projects/SunQuestOS")))

ALIASES = {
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
    "scratch2": "scratch",
    "lxterminal": "terminal",
    "numptyphysics": "numpty-physics",
    "tuxpaint": "tux-paint",
    "tuxtype": "tux-typing",
    "chromium-browser": "chromium",
}

NATIVE_APPS = {
    "files": ["pcmanfm", "thunar"],
    "terminal": ["lxterminal", "xfce4-terminal", "xterm"],
    "chromium": ["chromium", "chromium-browser", "firefox"],
    "settings": ["lxappearance"],
    "wifi": ["nm-connection-editor"],
    "calculator": ["galculator", "gnome-calculator", "xcalc"],
    "epdfview": ["evince", "atril", "qpdfview"],
    "geany": ["geany"],
    "leafpad": ["leafpad", "mousepad", "gedit"],
    "libreoffice": ["libreoffice"],
    "midori": ["midori", "chromium", "firefox"],
    "numpty-physics": ["numptyphysics"],
    "openttd": ["openttd"],
    "painter": ["gnome-paint", "mtpaint"],
    "scratch": ["scratch3", "scratch"],
    "tux-paint": ["tuxpaint"],
    "tux-typing": ["tuxtype"],
    "make-music": ["sonic-pi"],
}

WEB_APPS = {
    "youtube": "https://www.youtube.com/",
    "gmail": "https://mail.google.com/",
    "google-drive": "https://drive.google.com/",
    "google-maps": "https://maps.google.com/",
    "whatsapp": "https://web.whatsapp.com/",
    "wikipedia": "https://www.wikipedia.org/",
    "codecademy": "https://www.codecademy.com/",
}

PENDING = {
    "make-apps": "Kano Code (cloud-hosted in OG Kano OS; offline port pending)",
    "make-minecraft": "Hack Minecraft (requires ARM64 replacement for 32-bit minecraft-pi)",
    "pixel-kit": "Pixel Kit",
    "motion-kit": "Motion Kit",
    "powerup": "Make Light",
    "kano-world": "Offline community gallery",
    "updater": "SunQuestOS updater",
    "vnc": "VNC settings",
}

POWER_ACTIONS = {
    "shutdown", "poweroff", "reboot",
    "restart", "logout", "halt",
}


def normalize(program, args):
    tokens = [str(program), *map(str, args)]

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


def resolve(program, args):
    name = normalize(program, args)

    if name == "kano-profile":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/run-profile.py"),
            "--profile",
        ], SUNQUESTOS

    if name == "story-mode":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/run-story-mode.py"),
        ], SUNQUESTOS

    if name == "make-pong":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/import-make-pong.py"),
            "run",
        ], SUNQUESTOS

    if name in {"pong", "flappy-judoka"}:
        return [
            "/usr/bin/love", "."
        ], SUNQUESTOS / "apps" / name

    if name == "terminal-quest":
        directory = SUNQUESTOS / "apps/terminal-quest"

        return [
            str(directory / ".venv/bin/python"),
            str(directory / "bin/linux-story-gui"),
        ], directory

    if name == "kano-draw":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/run-make-art.py"),
        ], SUNQUESTOS

    if name == "make-snake":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/run-make-snake.py"),
            "--terminal",
        ], SUNQUESTOS

    if name == "credits":
        return [
            "/usr/bin/python3",
            str(SUNQUESTOS / "scripts/run-credits.py"),
            "--terminal",
        ], SUNQUESTOS

    if name == "adventure":
        adventure_bin = shutil.which("adventure")
        if not adventure_bin:
            return None
        for term in ("lxterminal", "xfce4-terminal", "xterm"):
            executable = shutil.which(term)
            if executable:
                command = [executable]
                if Path(executable).name == "lxterminal":
                    command.append("--no-remote")
                command.extend(["-e", adventure_bin])
                return command, Path.home()
        return None

    if name == "desktop":
        return ["/usr/bin/true"], Path.home()

    if name == "adventure":
        return (
            "Adventure requires the Debian 'bsdgames' package "
            "to be installed."
        )

    if name in NATIVE_APPS:
        for candidate in NATIVE_APPS[name]:
            executable = shutil.which(candidate)

            if executable:
                command = [executable]

                if Path(executable).name == "lxterminal":
                    command.append("--no-remote")

                if Path(executable).name in {
                    "chromium", "chromium-browser"
                }:
                    command.append("--ozone-platform=wayland")

                return command, Path.home()

        return None

    if name in WEB_APPS:
        for candidate in ("chromium", "chromium-browser", "firefox"):
            executable = shutil.which(candidate)

            if not executable:
                continue

            command = [executable]

            if candidate in ("chromium", "chromium-browser"):
                command.append("--ozone-platform=wayland")

            command.append(WEB_APPS[name])

            return command, Path.home()

        return None

    return None


def unavailable_message(name):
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
