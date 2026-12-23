#!/usr/bin/env python3
"""Validate the original Kano avatar configuration offline."""

import os
import sys
import socket
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.dont_write_bytecode = True

sys.path[:0] = [
    str(ROOT / "compatibility" / "learner"),
    str(ROOT / "src"),
    str(ROOT / "core" / "profiles"),
    str(ROOT / "core" / "toolset"),
]


def deny_network(*args, **kwargs):
    raise RuntimeError(
        "Network access prohibited during avatar test"
    )


def main():
    with tempfile.TemporaryDirectory(
        prefix="sunquestos-avatar-"
    ) as directory:

        home = Path(directory)

        os.environ["HOME"] = str(home)
        os.environ["XDG_DATA_HOME"] = str(
            home / ".local/share"
        )
        os.environ["XDG_CONFIG_HOME"] = str(
            home / ".config"
        )
        os.environ["XDG_CACHE_HOME"] = str(
            home / ".cache"
        )

        socket.socket = deny_network
        socket.create_connection = deny_network

        from kano_i18n.init import install

        install("kano-profile")

        from kano_avatar.paths import AVATAR_CONF_FILE
        from kano_avatar.logic import get_avatar_conf

        print("Repository:", ROOT)
        print("Temporary home:", home)
        print("Configuration:", AVATAR_CONF_FILE)

        assert Path(AVATAR_CONF_FILE).is_file()

        configuration = get_avatar_conf()

        print("PASS: Avatar configuration loaded")
        print("Type:", type(configuration).__name__)

        if isinstance(configuration, dict):
            for key, value in configuration.items():
                print(key, type(value).__name__)
        else:
            for name in dir(configuration):
                if not name.startswith("_"):
                    print(name)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
