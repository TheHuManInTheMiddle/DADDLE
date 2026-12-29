# core/crashsite.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. CORE — Crashsite

D.A.D.D.L.E. läser. AI tänker. D.A.D.D.L.E. flyttar.
Gemensam för Windows (Win32 Recycle Bin) och Linux XFCE/MATE/GNOME (FreeDesktop XDG Trash).
"""

from __future__ import annotations

import json
import os
import shutil
import threading
from datetime import datetime, timedelta
from urllib.parse import quote

from core.path_core import PathCore

CRATER_DAYS = 30
WRECKAGE_DAYS = 7
PERMANENT_DELETE = False

BLOCKED_EXT = {
    ".zip", ".rar", ".7z", ".tar", ".gz",
    ".exe", ".msi", ".bat", ".cmd", ".ps1", ".sh", ".com", ".scr",
}


def log(message: str) -> None:
    print(f"[D.A.D.D.L.E.] {message}")


class Unsupported(Exception):
    """Filen accepteras inte (mapp, arkiv, körbar, D.A.D.D.L.E.:s egna filer)."""


def classify(path: str) -> None:
    """Kastar Unsupported om filen inte får hanteras. Analyserar inget."""
    if not os.path.isfile(path):
        raise Unsupported("Inte en fil")
    ext = os.path.splitext(path)[1].lower()
    if ext in BLOCKED_EXT:
        raise Unsupported(f"Ej tillåten filtyp: {ext}")


def _send_to_xdg_trash(path: str) -> bool:
    """
    Flyttar en fil till användarens papperskorg enligt FreeDesktop.org Trash-specifikationen
    (~/.local/share/Trash/files + info/*.trashinfo). Fungerar i XFCE (Thunar), MATE (Caja)
    och GNOME utan externa tredjepartspaket.
    """
    try:
        abs_path = os.path.abspath(path)
        xdg_data = os.environ.get("XDG_DATA_HOME") or os.path.join(
            os.path.expanduser("~"), ".local", "share"
        )
        trash_root = os.path.join(xdg_data, "Trash")
        files_dir = os.path.join(trash_root, "files")
        info_dir = os.path.join(trash_root, "info")
        os.makedirs(files_dir, exist_ok=True)
        os.makedirs(info_dir, exist_ok=True)

        orig_name = os.path.basename(abs_path)
        stem, ext = os.path.splitext(orig_name)
        candidate_name = orig_name
        counter = 1

        while (
            os.path.exists(os.path.join(files_dir, candidate_name))
            or os.path.exists(os.path.join(info_dir, f"{candidate_name}.trashinfo"))
        ):
            candidate_name = f"{stem}_{counter}{ext}"
            counter += 1

        info_path = os.path.join(info_dir, f"{candidate_name}.trashinfo")
        tmp_info = f"{info_path}.tmp"
        deleted_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        encoded_path = quote(abs_path, safe="/")

        with open(tmp_info, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("[Trash Info]\n")
            fh.write(f"Path={encoded_path}\n")
            fh.write(f"DeletionDate={deleted_at}\n")
        os.replace(tmp_info, info_path)

        shutil.move(abs_path, os.path.join(files_dir, candidate_name))
        return True
    except Exception as exc:
        log(f"XDG Trash misslyckades för {path}: {exc}")
        return False


def _send_to_recycle_bin(path: str) -> bool:
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class SHFILEOPSTRUCTW(ctypes.Structure):
            _pack_ = 1 if ctypes.sizeof(ctypes.c_void_p) == 4 else 8
            _fields_ = [
                ("hwnd", wintypes.HWND),
                ("wFunc", wintypes.UINT),
                ("pFrom", wintypes.LPCWSTR),
                ("pTo", wintypes.LPCWSTR),
                ("fFlags", wintypes.USHORT),
                ("fAborted", wintypes.BOOL),
                ("hMappings", ctypes.c_void_p),
                ("title", wintypes.LPCWSTR),
            ]

        shell32 = ctypes.windll.shell32
        shell32.SHFileOperationW.argtypes = [ctypes.POINTER(SHFILEOPSTRUCTW)]
        shell32.SHFileOperationW.restype = ctypes.c_int

        FO_DELETE, FOF_SILENT, FOF_NOCONFIRMATION = 3, 0x4, 0x10
        FOF_ALLOWUNDO, FOF_NOERRORUI = 0x40, 0x400
        op = SHFILEOPSTRUCTW(
            None,
            FO_DELETE,
            path + "\0",
            None,
            FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI,
            False,
            None,
            None,
        )
        return shell32.SHFileOperationW(ctypes.byref(op)) == 0 and not op.fAborted

    return _send_to_xdg_trash(path)


def _write_json(path: str, data) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _unique_path(folder: str, name: str) -> str:
    base, ext = os.path.splitext(name)
    candidate, counter = os.path.join(folder, name), 1
    while os.path.exists(candidate):
        candidate = os.path.join(folder, f"{base} ({counter}){ext}")
        counter += 1
    return candidate


class Crashsite:
    STAGES = ("crater", "wreckage")

    def __init__(self, root: str | None = None):
        self.root = root or PathCore.get_crashsite_root()
        self.state_path = PathCore.safe_join(self.root, "dd_state.json")
        self.last_drop_path = PathCore.safe_join(self.root, "last_drop.json")
        self._lock = threading.Lock()
        for stage in self.STAGES:
            os.makedirs(PathCore.safe_join(self.root, stage), exist_ok=True)

    def _load_synced(self) -> dict:
        try:
            with open(self.state_path, "r", encoding="utf-8") as fh:
                saved = json.load(fh)
        except (OSError, ValueError):
            saved = {}

        if not isinstance(saved, dict):
            log("Varning: dd_state.json saknar giltigt JSON-objekt, återställer metadata.")
            saved = {}

        live, now = {}, datetime.now().isoformat(timespec="seconds")
        for stage in self.STAGES:
            folder = PathCore.safe_join(self.root, stage)
            for name in os.listdir(folder):
                if os.path.isfile(os.path.join(folder, name)):
                    rel = f"{stage}/{name}"
                    entry = saved.get(rel)
                    if isinstance(entry, dict) and isinstance(entry.get("since"), str):
                        live[rel] = {
                            "since": entry["since"],
                            "original_path": str(entry.get("original_path", "")),
                        }
                    else:
                        live[rel] = {"since": now, "original_path": ""}
        return live

    def _save(self, items: dict) -> None:
        _write_json(self.state_path, items)

    def _abs(self, rel: str) -> str:
        return PathCore.safe_join(self.root, *rel.split("/"))

    def _inside(self, path: str) -> str | None:
        try:
            rel = os.path.relpath(path, self.root)
        except ValueError:
            return None
        return None if rel.startswith("..") else rel.replace(os.sep, "/")

    def teleport(self, src: str) -> dict:
        src = os.path.abspath(src)
        classify(src)
        now = datetime.now().isoformat(timespec="seconds")

        with self._lock:
            items = self._load_synced()
            inside = self._inside(src)

            if inside is not None:
                if inside not in items:
                    raise Unsupported("Intern D.A.D.D.L.E.-fil")
                original = items.pop(inside).get("original_path", "")
                dest = src
                if inside.startswith("wreckage/"):
                    dest = _unique_path(PathCore.safe_join(self.root, "crater"), os.path.basename(src))
                    shutil.move(src, dest)
            else:
                original = src
                dest = _unique_path(PathCore.safe_join(self.root, "crater"), os.path.basename(src))
                shutil.move(src, dest)

            rel = self._inside(dest)
            items[rel] = {"since": now, "original_path": original}
            self._save(items)

            event = {
                "filename": os.path.basename(dest),
                "extension": os.path.splitext(dest)[1].lower(),
                "size_bytes": os.path.getsize(dest),
                "dropped_at": now,
                "stored": rel,
                "stored_path": dest,
            }
            _write_json(self.last_drop_path, event)

        return event

    def cleanup(self) -> tuple[int, int]:
        moved = removed = 0
        now = datetime.now()
        with self._lock:
            items = self._load_synced()
            for rel, meta in list(items.items()):
                try:
                    age = now - datetime.fromisoformat(meta["since"])
                    path = self._abs(rel)
                    if rel.startswith("crater/") and age >= timedelta(days=CRATER_DAYS):
                        dest = _unique_path(PathCore.safe_join(self.root, "wreckage"), os.path.basename(path))
                        shutil.move(path, dest)
                        del items[rel]
                        items[self._inside(dest)] = {
                            "since": now.isoformat(timespec="seconds"),
                            "original_path": meta.get("original_path", ""),
                        }
                        moved += 1
                    elif rel.startswith("wreckage/") and age >= timedelta(days=WRECKAGE_DAYS):
                        if self._dispose(path):
                            del items[rel]
                            removed += 1
                except Exception as exc:
                    log(f"Städning hoppade över {rel}: {exc}")
            self._save(items)
        return moved, removed

    def counts(self) -> dict[str, int]:
        items = self._load_synced()
        return {
            stage: sum(1 for rel in items if rel.startswith(f"{stage}/"))
            for stage in self.STAGES
        }

    @staticmethod
    def _dispose(path: str) -> bool:
        if PERMANENT_DELETE:
            os.remove(path)
            return True
        if _send_to_recycle_bin(path):
            return True
        log(f"Kunde inte skicka till papperskorgen, lämnar kvar: {path}")
        return False
