# SPDX-License-Identifier: GPL-2.0-only
"""Configure an application process without modifying system paths."""

import os
from pathlib import Path

_EXTRA_BIN_DIRS = ("/usr/games", "/usr/local/games")
_BROADCOM_VULKAN_ICD = Path("/usr/share/vulkan/icd.d/broadcom_icd.json")


def app_environment(root, existing=None):
    root = Path(root).resolve()
    env = dict(os.environ if existing is None else existing)
    env["SUNQUESTOS_COMPAT_ROOT"] = str(root / "compatibility")
    python_path = [str(root / "src")]
    if env.get("PYTHONPATH"):
        python_path.extend(env["PYTHONPATH"].split(os.pathsep))
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(python_path))
    return env


def graphical_environment(root, existing=None):
    """Build a graphical launch environment for Wayland/XWayland on Raspberry Pi OS."""
    root = Path(root).resolve()
    env = app_environment(root, existing)
    env["SUNQUESTOS_ROOT"] = str(root)

    # Ensure /usr/games is in PATH so Debian game packages resolve consistently.
    path_entries = [p for p in env.get("PATH", "/usr/local/bin:/usr/bin:/bin").split(os.pathsep) if p]
    for extra in _EXTRA_BIN_DIRS:
        if extra not in path_entries:
            path_entries.append(extra)
    env["PATH"] = os.pathsep.join(path_entries)

    # Auto-detect active Wayland socket when launched from SSH or non-desktop shells.
    runtime_dir = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
    if not env.get("WAYLAND_DISPLAY") and runtime_dir.is_dir():
        wayland_zero = runtime_dir / "wayland-0"
        if wayland_zero.is_socket():
            env["XDG_RUNTIME_DIR"] = str(runtime_dir)
            env["WAYLAND_DISPLAY"] = "wayland-0"
        else:
            for sock in sorted(runtime_dir.glob("wayland-*")):
                if not sock.name.endswith(".lock") and sock.is_socket():
                    env["XDG_RUNTIME_DIR"] = str(runtime_dir)
                    env["WAYLAND_DISPLAY"] = sock.name
                    break

    # Also auto-detect XWayland / X11 DISPLAY so X11/SDL1.2/Electron apps work from SSH.
    if not env.get("DISPLAY"):
        x11_dir = Path("/tmp/.X11-unix")
        if (x11_dir / "X0").exists():
            env["DISPLAY"] = ":0"
        elif x11_dir.is_dir():
            for sock in sorted(x11_dir.glob("X*")):
                suffix = sock.name[1:]
                if suffix.isdigit():
                    env["DISPLAY"] = f":{suffix}"
                    break

    if env.get("WAYLAND_DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "wayland")

    env.setdefault("SAL_USE_VCLPLUGIN", "gtk3")
    env.setdefault("GTK_A11Y", "none")

    # Avoid GTK4/Zenity probing incompatible Intel/Nouveau Vulkan ICDs on Raspberry Pi.
    env.setdefault("GSK_RENDERER", "ngl")
    env.setdefault("GDK_DISABLE", "vulkan")
    if (
        _BROADCOM_VULKAN_ICD.is_file()
        and not env.get("VK_DRIVER_FILES")
        and not env.get("VK_ICD_FILENAMES")
    ):
        env["VK_DRIVER_FILES"] = str(_BROADCOM_VULKAN_ICD)

    # Suppress Qt6 WebEngine Vulkan loader warnings on platforms without libvulkan-dev.
    qt_flags = env.get("QTWEBENGINE_CHROMIUM_FLAGS", "").split()
    if "--disable-vulkan" not in qt_flags:
        qt_flags.append("--disable-vulkan")
    env["QTWEBENGINE_CHROMIUM_FLAGS"] = " ".join(qt_flags)

    return env
