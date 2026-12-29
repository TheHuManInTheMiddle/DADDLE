# core/path_core.py
# -*- coding: utf-8 -*-
"""
core/path_core.py

Standardiserad, centraliserad sökvägshantering för D.A.D.D.L.E.
Gemensam för Windows, Rocky Linux (XFCE) och Debian (MATE).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys


class PathUnsafeError(ValueError):
    """Höjs när en sökväg försöker bryta sig ut ur sin tillåtna rotkatalog."""


def _resolve_linux_desktop() -> str:
    """Hittar användarens faktiska skrivbordsmapp på Linux via XDG (t.ex. ~/Skrivbord eller ~/Desktop)."""
    xdg_bin = shutil.which("xdg-user-dir")
    if xdg_bin:
        try:
            out = subprocess.check_output(
                [xdg_bin, "DESKTOP"], text=True, timeout=2.0
            ).strip()
            if out and os.path.isdir(out):
                return out
        except Exception:
            pass

    user_dirs = os.path.expanduser("~/.config/user-dirs.dirs")
    if os.path.isfile(user_dirs):
        try:
            with open(user_dirs, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line.startswith("XDG_DESKTOP_DIR="):
                        val = line.split("=", 1)[1].strip().strip('"\'')
                        val = val.replace("$HOME", os.path.expanduser("~"))
                        if val and os.path.isdir(val):
                            return val
        except OSError:
            pass

    return os.path.join(os.path.expanduser("~"), "Desktop")


class PathCore:
    if getattr(sys, "frozen", False):
        PROJECT_ROOT = os.path.dirname(os.path.abspath(sys.executable))
        BUNDLE_ROOT = getattr(sys, "_MEIPASS", PROJECT_ROOT)
    else:
        _CORE_DIR = os.path.dirname(os.path.abspath(__file__))
        PROJECT_ROOT = os.path.dirname(_CORE_DIR)
        BUNDLE_ROOT = PROJECT_ROOT

    @classmethod
    def get_absolute_path(cls, *paths: str) -> str:
        """Kombinerar sökvägar förankrat i PROJECT_ROOT (vid binären)."""
        return os.path.abspath(os.path.join(cls.PROJECT_ROOT, *paths))

    @classmethod
    def get_bundle_path(cls, *paths: str) -> str:
        """Kombinerar sökvägar förankrat i BUNDLE_ROOT (inbakat eller vid binären)."""
        return os.path.abspath(os.path.join(cls.BUNDLE_ROOT, *paths))

    @classmethod
    def safe_join(cls, base_dir: str, *paths: str) -> str:
        """Kombinerar sökvägar inom `base_dir` och blockerar path traversal."""
        base_real = os.path.realpath(base_dir)
        target_real = os.path.realpath(os.path.join(base_real, *paths))

        if not (target_real == base_real or target_real.startswith(base_real + os.sep)):
            raise PathUnsafeError(
                f"Osäker sökväg blockerad: {os.path.join(*paths)!r} ligger utanför {base_real!r}"
            )
        return target_real

    @classmethod
    def get_asset_path(cls, *paths: str) -> str:
        """Absolut, traversal-skyddad sökväg till en resurs i assets/."""
        external_base = cls.get_absolute_path("assets")
        base = external_base if os.path.isdir(external_base) else cls.get_bundle_path("assets")
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_config_path(cls, *paths: str) -> str:
        """Absolut, traversal-skyddad sökväg till config/."""
        base = cls.get_absolute_path("config")
        os.makedirs(base, exist_ok=True)
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_crashsite_root(cls) -> str:
        """Returnerar Desktop/crashsite via Windows KnownFolder eller Linux XDG Desktop."""
        if os.name == "nt":
            try:
                import ctypes
                from ctypes import wintypes

                class GUID(ctypes.Structure):
                    _fields_ = [
                        ("d1", wintypes.DWORD),
                        ("d2", wintypes.WORD),
                        ("d3", wintypes.WORD),
                        ("d4", ctypes.c_ubyte * 8),
                    ]

                folder_desktop = GUID(
                    0xB4BFCC3A,
                    0xDB2C,
                    0x424C,
                    (ctypes.c_ubyte * 8)(0xB0, 0x29, 0x7F, 0xE9, 0x9A, 0x87, 0xC6, 0x41),
                )
                ptr = ctypes.c_wchar_p()
                if (
                    ctypes.windll.shell32.SHGetKnownFolderPath(
                        ctypes.byref(folder_desktop), 0, None, ctypes.byref(ptr)
                    )
                    == 0
                ):
                    desktop = ptr.value
                    ctypes.windll.ole32.CoTaskMemFree(ctypes.cast(ptr, ctypes.c_void_p))
                    if desktop:
                        return os.path.join(desktop, "crashsite")
            except Exception:
                pass
            return os.path.join(os.path.expanduser("~"), "Desktop", "crashsite")

        return os.path.join(_resolve_linux_desktop(), "crashsite")
