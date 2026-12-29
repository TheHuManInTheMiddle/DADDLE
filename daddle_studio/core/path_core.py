# core/path_core.py
# -*- coding: utf-8 -*-
"""
core/path_core.py

Standardiserad, traversal-skyddad sökvägshantering för D.A.D.D.L.E. Studio.
Skiljer strikt på:
- BUNDLE_ROOT: Inbakade, skrivskyddade UI-resurser (web/) via sys._MEIPASS i --onefile.
- PROJECT_ROOT: Användarens arbetskatalog bredvid binären (workspace/, output/).
"""

from __future__ import annotations

import os
import sys


class PathUnsafeError(ValueError):
    """Höjs när en sökväg försöker bryta sig ut ur sin tillåtna rotkatalog."""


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
        """Kombinerar sökvägar förankrat i BUNDLE_ROOT (inbakade resurser)."""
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
    def get_workspace_path(cls, *paths: str) -> str:
        """Traversal-skyddad sökväg till användarens workspace/ bredvid binären."""
        base = cls.get_absolute_path("workspace")
        os.makedirs(base, exist_ok=True)
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_output_path(cls, *paths: str) -> str:
        """Traversal-skyddad sökväg till användarens output/ bredvid binären."""
        base = cls.get_absolute_path("output")
        os.makedirs(base, exist_ok=True)
        return cls.safe_join(base, *paths) if paths else base

    @classmethod
    def get_web_path(cls, *paths: str) -> str:
        """Traversal-skyddad sökväg till inbakade web/-filer."""
        base = cls.get_bundle_path("web")
        if not getattr(sys, "frozen", False):
            os.makedirs(base, exist_ok=True)
        return cls.safe_join(base, *paths) if paths else base
