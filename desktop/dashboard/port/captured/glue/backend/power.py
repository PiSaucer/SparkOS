import os
import shutil
import subprocess

POWER_ACTIONS = {
    "logout",
    "reboot",
    "shutdown",
    "poweroff",
    "restart",
    "halt",
}


def notify_error(message):
    print(f"[Power] {message}", flush=True)

    zenity = shutil.which("zenity")

    if zenity:
        subprocess.run([
            zenity,
            "--error",
            "--title=SunQuestOS",
            f"--text={message}",
        ])


def graphical_session():
    result = subprocess.run(
        [
            "loginctl", "show-user", str(os.getuid()),
            "--property=Display", "--value",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    session = result.stdout.strip()

    if not session:
        raise RuntimeError("No graphical session found.")

    result = subprocess.run(
        [
            "loginctl", "show-session", session,
            "--property=Type", "--value",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    if result.stdout.strip() not in {"wayland", "x11"}:
        raise RuntimeError("Session is not graphical.")

    return session


def execute_power_action(action):
    action = action.lower()

    aliases = {
        "restart": "reboot",
        "poweroff": "shutdown",
        "halt": "shutdown",
    }

    action = aliases.get(action, action)

    if action not in {"logout", "reboot", "shutdown"}:
        return False

    zenity = shutil.which("zenity")

    if not zenity:
        notify_error("Confirmation dialog unavailable.")
        return False

    messages = {
        "logout": "Log out of your current session?",
        "reboot": "Restart your Raspberry Pi?",
        "shutdown": "Shut down your Raspberry Pi?",
    }

    confirmed = subprocess.run([
        zenity,
        "--question",
        "--title=SunQuestOS",
        f"--text={messages[action]}",
        "--ok-label=Yes",
        "--cancel-label=Cancel",
        "--width=350",
    ]).returncode == 0

    if not confirmed:
        print("[Power] Cancelled.", flush=True)
        return False

    try:
        if action == "logout":
            command = [
                "loginctl",
                "terminate-session",
                graphical_session(),
            ]
        elif action == "reboot":
            command = ["systemctl", "reboot"]
        else:
            command = ["systemctl", "poweroff"]

        print(f"[Power] Executing: {command}", flush=True)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            notify_error(
                result.stderr.strip()
                or "Power operation failed."
            )
            return False

        return True

    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        notify_error(str(exc))
        return False
