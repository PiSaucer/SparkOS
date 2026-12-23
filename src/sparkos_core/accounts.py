"""Linux identity and native authentication for the offline learner."""
import os
import pwd
import re
import subprocess
from pathlib import Path

from .profiles import ProfileStore


def identity():
    account = pwd.getpwuid(os.getuid())
    return account.pw_name, account.pw_gecos.split(",", 1)[0] or account.pw_name


def change_display_name(value):
    value = value.strip()
    if not value or len(value) > 64 or not value.isprintable() or re.search(r"[:,=]", value):
        raise ValueError("Use 1–64 printable characters without commas, colons or equals signs.")
    username, current = identity()
    if current != value:
        subprocess.run(["/usr/bin/pkexec", "/usr/bin/chfn", "-f", value, "--", username],
                       check=True)
        if identity()[1] != value:
            raise ValueError("Linux did not confirm the new display name.")
    ProfileStore().set_identity(username, value)


def password(reset=False):
    # Only passwd and PolicyKit interact with the terminal or receive credentials.
    command = ["/usr/bin/passwd"]
    if reset:
        command = ["/usr/bin/pkexec", "/usr/bin/passwd", "--", identity()[0]]
    subprocess.Popen(["/usr/bin/x-terminal-emulator", "-e", *command])


def validate_login(name):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", name):
        raise ValueError("Start with a lowercase letter. Use up to 32 lowercase letters, digits, - or _.")
    try:
        pwd.getpwnam(name)
    except KeyError:
        if not os.path.lexists(Path("/home") / name):
            return
    raise ValueError("That login or home directory is already in use.")
