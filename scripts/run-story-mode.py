#!/usr/bin/env python3

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunquestos_core.environment import app_environment
from sunquestos_core.profiles import ProfileStore

STORY = ROOT / "apps" / "story-mode"

APPS = {
    "make-pong": (
        [
            "/usr/bin/python3",
            str(ROOT / "scripts/import-make-pong.py"),
            "run",
        ],
        ROOT,
    ),
    "pong": (
        ["love", "."],
        ROOT / "apps/pong",
    ),
    "flappy-judoka": (
        ["love", "."],
        ROOT / "apps/flappy-judoka",
    ),
}


def main():
    env = app_environment(ROOT)
    try:
        ProfileStore().initialize()
    except (OSError, ValueError, TypeError) as error:
        print(f"[SunQuestOS] Cannot initialize local profile: {error}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(
        prefix="sunquestos-story-"
    ) as temporary:
        request = Path(temporary) / "launch-request"

        story_env = env.copy()

        story_env["SUNQUESTOS_LAUNCH_REQUEST"] = str(request)

        while True:
            request.unlink(missing_ok=True)

            print(
                "[SunQuestOS] Starting Story Mode",
                flush=True,
            )

            result = subprocess.run(
                ["love", "."],
                cwd=STORY,
                env=story_env,
            )

            if result.returncode != 0:
                print(
                    "[SunQuestOS] Story Mode exited with:",
                    result.returncode,
                )
                return result.returncode

            if not request.is_file():
                print("[SunQuestOS] Story Mode closed")
                return 0

            app = request.read_text().strip()

            if app not in APPS:
                print(
                    "[SunQuestOS] Application not supported:",
                    app,
                )
                continue

            command, directory = APPS[app]

            print(
                f"[SunQuestOS] Launching {app}",
                flush=True,
            )

            result = subprocess.run(
                command,
                cwd=directory,
                env=env,
            )

            print(
                f"[SunQuestOS] {app} exited: "
                f"{result.returncode}",
                flush=True,
            )

            print(
                "[SunQuestOS] Returning to Story Mode",
                flush=True,
            )


if __name__ == "__main__":
    sys.exit(main())
