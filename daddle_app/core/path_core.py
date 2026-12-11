# core/path_core.py
# -*- coding: utf-8 -*-
"""
core/path_core.py

Standardiserad, centraliserad sökvägshantering för D.A.D.D.L.E.
"""

from __future__ import annotations

import os
import sys


class PathUnsafeError(ValueError):
    """Höjs när en sökväg försöker bryta sig ut ur sin tillåtna rotkatalog."""


class PathCore:
    if getattr(sys, "frozen", False):
        PROJECT_ROOT = os.path.dirname(os.path.abspath(sys.executable))
    else:
        _CORE_DIR = os.path.dirname(os.path.abspath(__file__))
        PROJECT_ROOT = os.path.dirname(_CORE_DIR)

    @classmethod
    def get_absolute_path(cls, *paths: str) -> str:
        """Kombinerar sökvägar förankrat i PROJECT_ROOT."""
        return os.path.abspath(os.path.join(cls.PROJECT_ROOT, *paths))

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
        base = cls.get_absolute_path("assets")
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_config_path(cls, *paths: str) -> str:
        """Absolut, traversal-skyddad sökväg till config/."""
        base = cls.get_absolute_path("config")
        os.makedirs(base, exist_ok=True)
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_crashsite_root(cls) -> str:
        """Returnerar Desktop/crashsite via Windows KnownFolder eller ~/Desktop."""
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
