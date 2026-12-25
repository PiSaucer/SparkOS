#!/usr/bin/python3
"""Plan a local login migration. Run as a separate administrator, never as root."""
import argparse
import grp
import os
from pathlib import Path
import pwd
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sunquestos_core.accounts import validate_login

LIGHTDM = Path("/etc/lightdm/lightdm.conf")
LIGHTDM_DROPINS = Path("/etc/lightdm/lightdm.conf.d")
GETTY = Path("/etc/systemd/system/getty@tty1.service.d/autologin.conf")


def _autologin_targets():
    targets = [
        (LIGHTDM, "autologin-user="),
        (GETTY, "ExecStart=-/sbin/agetty --autologin "),
    ]
    if LIGHTDM_DROPINS.is_dir():
        for dropin in sorted(LIGHTDM_DROPINS.glob("*.conf")):
            targets.append((dropin, "autologin-user="))
    return targets


def autologin_changes(old, new):
    for file, prefix in _autologin_targets():
        if not file.exists():
            continue
        if file.is_symlink() or not file.is_file():
            raise ValueError(f"Review {file} manually")
        lines = file.read_text().splitlines()
        matches = [line for line in lines if line == prefix + old or
                   line.startswith(prefix + old + " ")]
        if matches:
            # Both names are restricted to simple login characters.
            expression = f"s#^{prefix}{old}([[:space:]]|$)#{prefix}{new}\\1#"
            backup = Path(str(file) + ".sunquestos-backup")
            if os.path.lexists(backup):
                raise ValueError(f"Archive the previous backup first: {backup}")
            yield ["/usr/bin/sed", "-E", "-i.sunquestos-backup", expression, str(file)]


def rollback_plan(old, new):
    """Return conservative reversal steps for a partial or completed rename."""
    old_home = Path("/home") / old
    new_home = Path("/home") / new
    steps = [
        ["/usr/bin/rm", "-f", "--", str(old_home)],
        ["/usr/sbin/usermod", "-l", old, "-d", str(old_home), "-m", new],
    ]
    for file, _ in _autologin_targets():
        backup = Path(str(file) + ".sunquestos-backup")
        if file.exists() or backup.exists():
            steps.append(["/usr/bin/mv", "-f", "--", str(backup), str(file)])
    return steps


def plan(old, new):
    if not re.fullmatch("[a-z][a-z0-9_-]{0,31}", old):
        raise ValueError("Unsupported source login")
    validate_login(new)
    user = pwd.getpwnam(old)
    if user.pw_uid < 1000 or user.pw_uid >= 60000 or user.pw_uid == os.getuid():
        raise ValueError("Use a separate administrator for a regular learner account")
    if not any(line.startswith(old + ":") for line in Path("/etc/passwd").read_text().splitlines()):
        raise ValueError("Only local accounts are supported")
    home = Path("/home") / old
    dest = home.with_name(new)
    if user.pw_dir != str(home) or home.is_symlink() or not home.is_dir() or home.is_mount():
        raise ValueError("Expected a regular home directory under /home")
    if home.stat().st_uid != user.pw_uid:
        raise ValueError("Unexpected home ownership")
    for option in ("-u", "-U"):
        result = subprocess.run(["/usr/bin/pgrep", option, str(user.pw_uid)],
                                stdout=subprocess.DEVNULL)
        if result.returncode != 1:
            raise ValueError("Cannot confirm an idle account. Stop all learner sessions first.")
    groups = set(os.getgrouplist(old, user.pw_gid))
    commands = [["/usr/sbin/usermod", "-l", new, "-d", str(dest), "-m", old],
                ["/usr/bin/ln", "-sT", str(dest), str(home)]]
    commands.extend(autologin_changes(old, new))
    return user, groups, commands


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--rollback-plan", action="store_true",
                        help="Print conservative rollback commands without making changes.")
    args = parser.parse_args()
    if args.rollback_plan:
        for step in rollback_plan(args.old, args.new):
            print(step)
        return
    if os.geteuid() == 0:
        parser.error("Run unprivileged. Only native system commands use sudo.")
    user, groups, commands = plan(args.old, args.new)
    print(f"Keep UID {user.pw_uid}, primary group {grp.getgrgid(user.pw_gid).gr_name}")
    for command in commands:
        print(command)
    if not args.apply:
        return
    print("Read docs/learner-experience.md and back up the home and account files first.")
    if input("Confirm by typing the old login: ") != args.old:
        raise SystemExit("Cancelled")
    # Check authorization for each actual command under the local sudo policy.
    for command in commands:
        subprocess.run(["/usr/bin/sudo", "-l", "--", *command], check=True,
                       stdout=subprocess.DEVNULL)
    if plan(args.old, args.new) != (user, groups, commands):
        raise SystemExit("Account or configuration changed. Plan again.")
    for command in commands:
        subprocess.run(["/usr/bin/sudo", "--", *command], check=True)
    updated = pwd.getpwnam(args.new)
    if (updated.pw_uid != user.pw_uid or updated.pw_gid != user.pw_gid or
            updated.pw_dir != f"/home/{args.new}" or
            set(os.getgrouplist(args.new, updated.pw_gid)) != groups):
        raise SystemExit("Identity verification failed. Follow recovery before rebooting.")
    print("Verify SSH and autologin before closing the administrator session.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"{error}. If changes began, follow recovery in docs/learner-experience.md.")
