# gui_frame.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. GUI FRAME

Ren GUI-ram för Drag And Drop Detect Launch Event.
Inkluderar 64-bitarssäker Win32 TRACE-dockning mot G.A.M.E. B.R.I.D.G.E. (Windows)
samt plattformsoberoende drag & drop via tkinterdnd2 (Windows, Rocky XFCE, Debian MATE).
"""

import os
import tkinter as tk

import customtkinter as ctk

try:
    from tkinterdnd2 import TkinterDnD
    HAS_DND = True
except ImportError:
    HAS_DND = False


class GUIFrame(ctk.CTk):
    PRESENTATION_WIDTH = 444
    PRESENTATION_HEIGHT = 790

    BOTTOM_PANEL_HEIGHT = 25

    WINDOW_WIDTH = PRESENTATION_WIDTH
    WINDOW_HEIGHT = PRESENTATION_HEIGHT + BOTTOM_PANEL_HEIGHT

    GAMEBRIDGE_TITLE_PREFIX = "G.A.M.E. B.R.I.D.G.E."

    def __init__(self):
        super().__init__()

        if HAS_DND:
            self.TkdndVersion = TkinterDnD._require(self)

        self.title("D.A.D.D.L.E.")

        self.resizable(False, False)
        self.minsize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self.maxsize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")

        self._trace_job = None
        self._build_frame()

    def _build_frame(self):
        self.main_frame = ctk.CTkFrame(
            self,
            width=self.WINDOW_WIDTH,
            height=self.WINDOW_HEIGHT,
            fg_color="#10172A",
            corner_radius=0,
        )
        self.main_frame.pack(fill="both", expand=True)
        self.main_frame.pack_propagate(False)

        self.presentation_frame = ctk.CTkFrame(
            self.main_frame,
            width=self.PRESENTATION_WIDTH,
            height=self.PRESENTATION_HEIGHT,
            corner_radius=0,
        )
        self.presentation_frame.place(x=0, y=0)
        self.presentation_frame.pack_propagate(False)

        self.bottom_panel = ctk.CTkFrame(
            self.main_frame,
            width=self.WINDOW_WIDTH,
            height=self.BOTTOM_PANEL_HEIGHT,
            corner_radius=0,
        )
        self.bottom_panel.place(x=0, y=self.PRESENTATION_HEIGHT)
        self.bottom_panel.pack_propagate(False)

        self.trace_switch = ctk.CTkSwitch(
            self.bottom_panel,
            text="TRACE",
            height=18,
            command=self._on_trace_changed,
        )
        if os.name == "nt":
            self.trace_switch.place(relx=1.0, x=-10, rely=0.5, anchor="e")

    def _on_trace_changed(self):
        if self._trace_job is not None:
            self.after_cancel(self._trace_job)
            self._trace_job = None

        if self.trace_switch.get() != 1:
            return

        if os.name != "nt":
            self.trace_switch.deselect()
            return

        self._trace_tick()

    def _trace_tick(self):
        if self.trace_switch.get() != 1:
            return
        try:
            self._snap_to_gamebridge()
        except Exception as exc:
            print(f"[D.A.D.D.L.E.] TRACE-fel: {exc}")
        self._trace_job = self.after(50, self._trace_tick)

    def _snap_to_gamebridge(self):
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        dwmapi = ctypes.windll.dwmapi

        # Explicita 64-bitars signaturer för alla Win32/DWM-anrop
        enum_proc_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows.argtypes = [enum_proc_type, wintypes.LPARAM]
        user32.EnumWindows.restype = wintypes.BOOL

        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL

        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.IsIconic.restype = wintypes.BOOL

        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int

        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowTextW.restype = ctypes.c_int

        user32.GetParent.argtypes = [wintypes.HWND]
        user32.GetParent.restype = wintypes.HWND

        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = wintypes.BOOL

        dwmapi.DwmGetWindowAttribute.argtypes = [
            wintypes.HWND,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        dwmapi.DwmGetWindowAttribute.restype = ctypes.HRESULT

        def find_gamebridge() -> int | None:
            found: list[int] = []

            def callback(hwnd, _):
                if user32.IsWindowVisible(hwnd) and not user32.IsIconic(hwnd):
                    n = user32.GetWindowTextLengthW(hwnd)
                    if n > 0:
                        buf = ctypes.create_unicode_buffer(n + 1)
                        user32.GetWindowTextW(hwnd, buf, n + 1)
                        if buf.value.startswith(self.GAMEBRIDGE_TITLE_PREFIX):
                            found.append(hwnd)
                            return False
                return True

            user32.EnumWindows(enum_proc_type(callback), 0)
            return found[0] if found else None

        def rect(hwnd: int, frame: bool) -> wintypes.RECT:
            r = wintypes.RECT()
            if frame:
                DWMWA_EXTENDED_FRAME_BOUNDS = 9
                if (
                    dwmapi.DwmGetWindowAttribute(
                        hwnd,
                        DWMWA_EXTENDED_FRAME_BOUNDS,
                        ctypes.byref(r),
                        ctypes.sizeof(r),
                    )
                    == 0
                ):
                    return r
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            return r

        gb = find_gamebridge()
        if not gb:
            return

        own = user32.GetParent(self.winfo_id()) or self.winfo_id()
        gb_frame = rect(gb, frame=True)
        own_outer = rect(own, frame=False)
        own_frame = rect(own, frame=True)

        x = gb_frame.right - (own_frame.left - own_outer.left)
        y = gb_frame.top - (own_frame.top - own_outer.top)

        if (own_outer.left, own_outer.top) != (x, y):
            tk.Tk.wm_geometry(self, f"+{x}+{y}")


DaddleFrame = GUIFrame
