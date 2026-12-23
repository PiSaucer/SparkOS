import json
from pathlib import Path

from backend.commands import (
    resolve,
    normalize,
    PENDING,
)

catalog = Path("share/kano-app-catalog")

ready = 0
pending = 0
unavailable = 0

for path in sorted(catalog.glob("*.app")):
    data = json.loads(path.read_text())

    if data.get("hidden", False):
        continue

    slug = data.get("slug", path.stem)
    result = resolve(slug, [])

    if result:
        command, directory = result

        if (
            Path(command[0]).is_file()
            and directory.is_dir()
        ):
            status = "MAPPED"
            ready += 1
        else:
            status = "MISSING FILE"
            unavailable += 1

    elif normalize(slug, []) in PENDING:
        status = "PORT REQUIRED"
        pending += 1

    else:
        status = "NOT INSTALLED"
        unavailable += 1

    print(f"{status:16} {slug}")

print()
print("Mapped:", ready)
print("Port required:", pending)
print("Unavailable:", unavailable)

assert normalize(
    "kano-dashboard-xapp",
    ["sudo kano-settings"]
) == "settings"

assert normalize(
    "/usr/bin/touch",
    ["/tmp/dashtest-kanoOverworld"]
) == "story-mode"

assert resolve("sudo rm -rf /", []) is None

print("PASS: Command normalization")
print("PASS: Unknown shell commands rejected")
