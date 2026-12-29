AIDE PROJECT PACKAGE
====================

PROJECT:
daddle_app

SOURCE FOLDER(S):
daddle_app

FILES:
37

STRUCTURE:

daddle_app/
├── assets/
│   ├── bg/
│   │   ├── autumn/
│   │   │   ├── day.png
│   │   │   ├── day_weather.png
│   │   │   ├── night.png
│   │   │   └── night_weather.png
│   │   ├── spring/
│   │   │   ├── day.png
│   │   │   ├── day_weather.png
│   │   │   ├── night.png
│   │   │   └── night_weather.png
│   │   ├── summer/
│   │   │   ├── day.png
│   │   │   ├── day_weather.png
│   │   │   ├── night.png
│   │   │   └── night_weather.png
│   │   └── winter/
│   │       ├── day.png
│   │       ├── day_weather.png
│   │       ├── night.png
│   │       └── night_weather.png
│   ├── random/
│   │   ├── balloon.png
│   │   ├── magazine.png
│   │   ├── magpies.png
│   │   ├── subway1.png
│   │   ├── subway2.png
│   │   └── subway3.png
│   ├── weather/
│   │   ├── rain_loop.png
│   │   ├── rain_start.png
│   │   ├── rain_stop.png
│   │   ├── snow_loop.png
│   │   ├── snow_start.png
│   │   └── snow_stop.png
│   ├── bg_placeholder.png
│   └── org.png
├── config/
│   └── daddle_config.json
├── core/
│   ├── crashsite.py
│   ├── path_core.py
│   └── scene_catalog.py
├── gui.py
├── gui_frame.py
└── main.py

==================================================
FILE: gui.py
TYPE: Kod
==================================================

```python
# gui.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. GUI

Slår ihop de 3 lagren (L1 Bakgrund + L2 Väder + L3 Händelse) i PIL med äkta
8-bitars alfakanal och renderar resultatet direkt i en hårdvarunära tk.Canvas
via ImageTk.PhotoImage (0 blink, 0 hopp, 0 diskskrivning under animation).
"""

from __future__ import annotations

import os
import queue
import random
import threading
import tkinter as tk
from dataclasses import dataclass

from PIL import Image, ImageTk

try:
    from tkinterdnd2 import DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

from core.crashsite import Crashsite, Unsupported, classify
from core.scene_catalog import (
    WeatherSet,
    current_season,
    ensure_season_folders,
    is_night,
    list_random_events,
    list_weather_sets,
    select_background,
)

FRAME_MS = 80

# Klock- och vädertimers
CLOCK_TICK_MS = 60_000                      # Kontrollera dag/natt och årstid varje minut
WEATHER_MIN_INTERVAL_MS = 3 * 3600 * 1000   # Minst 3 timmar mellan väderbyten
WEATHER_BG_LEAD_IN_MS = 10_000              # Byt till _weather-bakgrund 10 s före start-loop
WEATHER_BG_LEAD_OUT_MS = 15_000             # Vänta 15 s efter stop-loop innan återgång till torr/klar bg
WEATHER_START_CHANCE = 0.45                 # Chans att väder drar in vid utvärdering

# Gemensamt händelselager (L3)
RANDOM_EVENT_INTERVAL_MS = 60_000           # Kontrollera slumpad händelse varje minut
RANDOM_EVENT_CHANCE = 0.35                  # 35 % chans per kontroll
DROP_EVENT_CHANCE = 0.25                    # 25 % chans att fil-drop triggar en lugn händelse

@dataclass
class SpriteSheet:
    """Håller färdigkapade 444x790 RGBA PIL-bilder i RAM."""
    cell_images: list[Image.Image]

    @property
    def frames(self) -> int:
        return len(self.cell_images)

def _load_background_image(path: str, width: int, height: int) -> Image.Image:
    """Laddar och normaliserar bakgrundsbild till exakt 444x790 RGBA."""
    if path and os.path.isfile(path):
        with Image.open(path) as im:
            rgba = im.convert("RGBA")
            if rgba.size != (width, height):
                rgba = rgba.resize((width, height), Image.Resampling.LANCZOS)
            return rgba
    return Image.new("RGBA", (width, height), (15, 23, 42, 255))

def _load_sprite_sheet(path: str, frame_width: int, frame_height: int) -> SpriteSheet | None:
    """
    Validerar och delar upp en horisontell sprite sheet-remsa (444*N x 790 px)
    till PIL RGBA-bildrutor i RAM. Avvisar filer med fel dimensioner.
    """
    if not path or not os.path.isfile(path):
        return None

    name = os.path.basename(path)
    try:
        with Image.open(path) as im:
            w, h = im.size
            if h != frame_height or w < frame_width or (w % frame_width) != 0:
                print(
                    f"[D.A.D.D.L.E.] Ogiltigt sprite sheet '{name}': "
                    f"fick {w}x{h} px, kräver (444*N)x{frame_height} px."
                )
                return None

            if im.mode not in ("RGBA", "LA", "PA") and "transparency" not in im.info:
                print(f"[D.A.D.D.L.E.] Varning: '{name}' saknar alfakanal (läge: {im.mode}).")

            rgba = im.convert("RGBA")
            count = w // frame_width
            cells: list[Image.Image] = []
            for idx in range(count):
                left = idx * frame_width
                cells.append(rgba.crop((left, 0, left + frame_width, frame_height)))
    except Exception as exc:
        print(f"[D.A.D.D.L.E.] Kunde inte läsa sprite sheet '{name}': {exc}")
        return None

    return SpriteSheet(cell_images=cells)


class DaddleGUI:
    def __init__(self, gui_frame, site: Crashsite | None = None):
        self.gui_frame = gui_frame
        self.site = site or Crashsite()

        self.width = gui_frame.PRESENTATION_WIDTH
        self.height = gui_frame.PRESENTATION_HEIGHT

        # Lager 1: Background
        self._bg_path: str = ""
        self._bg_image: Image.Image = Image.new("RGBA", (self.width, self.height), (15, 23, 42, 255))
        self._bg_weather_state: bool = False

        # Lager 2: Weather (3-stegscykel: start -> loop -> stop)
        self._active_weather_set: WeatherSet | None = None
        self._weather_phase: str = "clear"
        self._weather_sheet: SpriteSheet | None = None
        self._weather_frame: int = 0
        self._weather_anim_job = None
        self._weather_phase_job = None

        # Lager 3: Event (gemensamt händelselager)
        self._event_sheet: SpriteSheet | None = None
        self._event_frame: int = 0
        self._event_job = None

        # Håll stark referens till aktuell PhotoImage så Python inte garbage-collectar den
        self._tk_photo: ImageTk.PhotoImage | None = None
        self.drag_drop_layer = None

        self._jobs: "queue.Queue" = queue.Queue()

        ensure_season_folders()
        self._build_layers()

        threading.Thread(target=self._worker, daemon=True).start()
        self._jobs.put(("cleanup", None))

        self.gui_frame.after(CLOCK_TICK_MS, self._clock_tick)
        self.gui_frame.after(RANDOM_EVENT_INTERVAL_MS, self._maybe_random_event)
        self.gui_frame.after(WEATHER_MIN_INTERVAL_MS, self._evaluate_weather)

    def _build_layers(self):
        presentation = self.gui_frame.presentation_frame

        self.canvas = tk.Canvas(
            presentation,
            width=self.width,
            height=self.height,
            bg="#0F172A",
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        season = current_season()
        bg = select_background(season=season, night=is_night(), has_weather=False)
        self._bg_path = bg
        self._bg_image = _load_background_image(bg, self.width, self.height)

        self._tk_photo = ImageTk.PhotoImage(self._bg_image)
        self._canvas_img = self.canvas.create_image(0, 0, anchor="nw", image=self._tk_photo)

        self.drag_drop_layer = self._create_drag_drop_layer()

        print(f"[D.A.D.D.L.E.] Årstid: {season} | Dag/Natt: {'night' if is_night() else 'day'}")
        print(f"[D.A.D.D.L.E.] Bakgrund: {bg!r}")

    def _create_drag_drop_layer(self):
        if not HAS_DND:
            print("[D.A.D.D.L.E.] tkinterdnd2 saknas: drag & drop är avstängd")
            return None

        self.canvas.drop_target_register(DND_FILES)
        self.canvas.dnd_bind("<<Drop>>", self._on_drop)
        return self.canvas

    # ------------------------------------------------------------------
    # Rendering (PIL slår ihop L1 + L2 + L3 -> uppdaterar Canvas direkt i RAM)
    # ------------------------------------------------------------------

    def _rebuild_scene(self):
        has_overlay = bool(self._weather_sheet or self._event_sheet)

        if not has_overlay:
            frame_im = self._bg_image
        else:
            composed = self._bg_image.copy()
            if self._weather_sheet and self._weather_sheet.frames > 0:
                w_cell = self._weather_sheet.cell_images[self._weather_frame % self._weather_sheet.frames]
                composed.alpha_composite(w_cell)
            if self._event_sheet and self._event_sheet.frames > 0:
                e_cell = self._event_sheet.cell_images[self._event_frame % self._event_sheet.frames]
                composed.alpha_composite(e_cell)
            frame_im = composed

        new_photo = ImageTk.PhotoImage(frame_im)
        self.canvas.itemconfig(self._canvas_img, image=new_photo)
        self._tk_photo = new_photo

    # ------------------------------------------------------------------
    # Lager 1: Bakgrund (Årstid + Dag/Natt + Väderläge)
    # ------------------------------------------------------------------

    def _refresh_background(self, force_rebuild: bool = False):
        season = current_season()
        night_mode = is_night()
        bg = select_background(
            season=season,
            night=night_mode,
            has_weather=self._bg_weather_state,
        )
        if bg != self._bg_path or force_rebuild:
            self._bg_path = bg
            self._bg_image = _load_background_image(bg, self.width, self.height)
            self._rebuild_scene()

    def _clock_tick(self):
        if (
            self._active_weather_set
            and "snow" in self._active_weather_set.name
            and current_season() != "winter"
            and self._weather_phase == "loop"
        ):
            self.stop_weather_cycle()
        else:
            self._refresh_background()

        self.gui_frame.after(CLOCK_TICK_MS, self._clock_tick)

    # ------------------------------------------------------------------
    # Lager 2: Vädercykel (10s bg-byte -> start -> loop -> stop -> 15s -> klar bg)
    # ------------------------------------------------------------------

    def _cancel_weather_timers(self):
        if self._weather_anim_job is not None:
            self.gui_frame.after_cancel(self._weather_anim_job)
            self._weather_anim_job = None
        if self._weather_phase_job is not None:
            self.gui_frame.after_cancel(self._weather_phase_job)
            self._weather_phase_job = None

    def _evaluate_weather(self):
        self.gui_frame.after(WEATHER_MIN_INTERVAL_MS, self._evaluate_weather)

        if self._weather_phase == "clear":
            if random.random() >= WEATHER_START_CHANCE:
                return
            sets = list_weather_sets(current_season())
            if not sets:
                return
            chosen = random.choice(sets)
            self.start_weather_cycle(chosen)
        elif self._weather_phase == "loop":
            self.stop_weather_cycle()

    def start_weather_cycle(self, weather_set: WeatherSet):
        self._cancel_weather_timers()
        self._active_weather_set = weather_set
        self._weather_phase = "lead_in"
        self._weather_sheet = None
        self._weather_frame = 0

        print(f"[D.A.D.D.L.E.] Väder på väg ({weather_set.name}): byter bakgrund, startar om 10 s")
        self._bg_weather_state = True
        self._refresh_background(force_rebuild=True)

        self._weather_phase_job = self.gui_frame.after(
            WEATHER_BG_LEAD_IN_MS,
            self._begin_weather_start_sheet,
        )

    def _begin_weather_start_sheet(self):
        if not self._active_weather_set:
            return
        sheet = _load_sprite_sheet(self._active_weather_set.start_path, self.width, self.height)
        if not sheet:
            self._begin_weather_loop_sheet()
            return

        self._weather_phase = "start"
        self._weather_sheet = sheet
        self._weather_frame = 0
        self._rebuild_scene()
        self._weather_anim_job = self.gui_frame.after(FRAME_MS, self._advance_weather)

    def _begin_weather_loop_sheet(self):
        if not self._active_weather_set:
            return
        sheet = _load_sprite_sheet(self._active_weather_set.loop_path, self.width, self.height)
        if not sheet:
            self._finish_weather_to_clear()
            return

        self._weather_phase = "loop"
        self._weather_sheet = sheet
        self._weather_frame = 0
        self._rebuild_scene()
        if sheet.frames > 1:
            self._weather_anim_job = self.gui_frame.after(FRAME_MS, self._advance_weather)

    def stop_weather_cycle(self):
        if not self._active_weather_set:
            return
        self._cancel_weather_timers()

        sheet = _load_sprite_sheet(self._active_weather_set.stop_path, self.width, self.height)
        if not sheet:
            self._enter_weather_lead_out()
            return

        print(f"[D.A.D.D.L.E.] Vädret avtar ({self._active_weather_set.name})")
        self._weather_phase = "stop"
        self._weather_sheet = sheet
        self._weather_frame = 0
        self._rebuild_scene()
        self._weather_anim_job = self.gui_frame.after(FRAME_MS, self._advance_weather)

    def _enter_weather_lead_out(self):
        self._weather_phase = "lead_out"
        self._weather_sheet = None
        self._weather_frame = 0
        self._rebuild_scene()

        self._weather_phase_job = self.gui_frame.after(
            WEATHER_BG_LEAD_OUT_MS,
            self._finish_weather_to_clear,
        )

    def _finish_weather_to_clear(self):
        self._cancel_weather_timers()
        self._active_weather_set = None
        self._weather_phase = "clear"
        self._weather_sheet = None
        self._weather_frame = 0

        print("[D.A.D.D.L.E.] Klart väder återställt på bakgrunden")
        self._bg_weather_state = False
        self._refresh_background(force_rebuild=True)

    def _advance_weather(self):
        if not self._weather_sheet:
            return

        self._weather_frame += 1

        if self._weather_phase == "start":
            if self._weather_frame >= self._weather_sheet.frames:
                self._begin_weather_loop_sheet()
                return
        elif self._weather_phase == "loop":
            self._weather_frame %= self._weather_sheet.frames
        elif self._weather_phase == "stop":
            if self._weather_frame >= self._weather_sheet.frames:
                self._enter_weather_lead_out()
                return

        self._rebuild_scene()
        self._weather_anim_job = self.gui_frame.after(FRAME_MS, self._advance_weather)

    # ------------------------------------------------------------------
    # Lager 3: Gemensamt händelselager (Timer + slumpad drop-trigger)
    # ------------------------------------------------------------------

    def play_event_sheet(self, png_path: str):
        sheet = _load_sprite_sheet(png_path, self.width, self.height)
        if not sheet:
            return
        if self._event_job is not None:
            self.gui_frame.after_cancel(self._event_job)

        self._event_sheet = sheet
        self._event_frame = 0
        self._rebuild_scene()
        self._event_job = self.gui_frame.after(FRAME_MS, self._advance_event)

    def _advance_event(self):
        if not self._event_sheet:
            return
        self._event_frame += 1
        if self._event_frame >= self._event_sheet.frames:
            self._event_sheet = None
            self._event_frame = 0
            self._event_job = None
            self._rebuild_scene()
            return
        self._rebuild_scene()
        self._event_job = self.gui_frame.after(FRAME_MS, self._advance_event)

    def trigger_random_event(self, force: bool = False):
        if self._event_sheet is not None and not force:
            return
        options = list_random_events()
        if not options:
            return
        chosen = random.choice(options)
        print(f"[D.A.D.D.L.E.] Händelse: {os.path.basename(chosen)}")
        self.play_event_sheet(chosen)

    def _maybe_random_event(self):
        self.gui_frame.after(RANDOM_EVENT_INTERVAL_MS, self._maybe_random_event)
        if self._event_sheet is None and random.random() < RANDOM_EVENT_CHANCE:
            self.trigger_random_event()

    # ------------------------------------------------------------------
    # Drag & Drop + Bakgrundstråd
    # ------------------------------------------------------------------

    def _on_drop(self, event):
        paths = self.gui_frame.tk.splitlist(event.data)
        accepted_any = False

        for path in paths:
            try:
                classify(path)
            except Unsupported as exc:
                print(f"[D.A.D.D.L.E.] Avvisad: {os.path.basename(path)} ({exc})")
                continue

            accepted_any = True
            self._jobs.put(("teleport", path))

        if accepted_any and self._event_sheet is None and random.random() < DROP_EVENT_CHANCE:
            self.trigger_random_event()

        return getattr(event, "action", None)

    def _worker(self):
        while True:
            kind, payload = self._jobs.get()
            try:
                if kind == "teleport":
                    event = self.site.teleport(payload)
                    print(f"[D.A.D.D.L.E.] Teleporterad: {event['filename']} -> {event['stored']}")
                elif kind == "cleanup":
                    moved, removed = self.site.cleanup()
                    if moved or removed:
                        print(f"[D.A.D.D.L.E.] Städning: {moved} till wreckage, {removed} till papperskorgen")
            except Unsupported as exc:
                print(f"[D.A.D.D.L.E.] Avvisad i worker: {exc}")
            except Exception as exc:
                print(f"[D.A.D.D.L.E.] Fel vid {kind}: {type(exc).__name__}: {exc}")


DDandDGUI = DaddleGUI

```

==================================================
FILE: gui_frame.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: main.py
TYPE: Kod
==================================================

```python
# main.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. — Drag And Drop Detect Launch Event

    python main.py
"""

from __future__ import annotations

import os
import socket
import sys
import threading

from core.crashsite import Crashsite
from gui import DaddleGUI
from gui_frame import GUIFrame

SINGLE_INSTANCE_HOST = "127.0.0.1"
SINGLE_INSTANCE_PORT = 47291


def _acquire_single_instance_lock() -> socket.socket | None:
    """
    Binder en lokal TCP-socket som instanslås.
    Returnerar socketen om detta är den enda instansen, annars None (efter att
    den befintliga instansen fått en signal om att visa sig).
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)

    try:
        sock.bind((SINGLE_INSTANCE_HOST, SINGLE_INSTANCE_PORT))
        sock.listen(5)
        return sock
    except OSError:
        sock.close()
        try:
            with socket.create_connection(
                (SINGLE_INSTANCE_HOST, SINGLE_INSTANCE_PORT), timeout=0.5
            ) as client:
                client.sendall(b"RAISE\n")
        except OSError:
            pass
        return None


def _listen_for_raise(lock_sock: socket.socket, frame: GUIFrame) -> None:
    """Lyssnar på lokala RAISE-signaler och lyfter befintligt fönster till förgrunden."""
    def _bring_to_front():
        try:
            frame.deiconify()
            frame.lift()
            frame.attributes("-topmost", True)
            frame.after(150, lambda: frame.attributes("-topmost", False))
            frame.focus_force()
        except Exception:
            pass

    while True:
        try:
            conn, _ = lock_sock.accept()
            with conn:
                data = conn.recv(64)
                if b"RAISE" in data:
                    frame.after(0, _bring_to_front)
        except OSError:
            break


def main():
    lock_sock = _acquire_single_instance_lock()
    if lock_sock is None:
        print("[D.A.D.D.L.E.] Redan igång — lyfter befintligt fönster och avslutar.")
        sys.exit(0)

    try:
        frame = GUIFrame()
        site = Crashsite()
        frame.content = DaddleGUI(frame, site)
        threading.Thread(
            target=_listen_for_raise, args=(lock_sock, frame), daemon=True
        ).start()
        print(f"[D.A.D.D.L.E.] Crashsite: {site.root}")
        frame.mainloop()
    finally:
        lock_sock.close()


if __name__ == "__main__":
    main()

```

==================================================
FILE: assets/bg_placeholder.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/org.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/autumn/day.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/autumn/day_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/autumn/night.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/autumn/night_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/spring/day.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/spring/day_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/spring/night.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/spring/night_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/summer/day.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/summer/day_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/summer/night.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/summer/night_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/winter/day.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/winter/day_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/winter/night.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/bg/winter/night_weather.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/balloon.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/magazine.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/magpies.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/subway1.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/subway2.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/random/subway3.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/rain_loop.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/rain_start.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/rain_stop.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/snow_loop.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/snow_start.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: assets/weather/snow_stop.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: config/daddle_config.json
TYPE: Konfiguration/Data
==================================================

```json
{
  "hemisphere": "north"
}

```

==================================================
FILE: core/crashsite.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/path_core.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/scene_catalog.py
TYPE: Kod
==================================================

```python
# core/scene_catalog.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. CORE — Scene Catalog

Ansvarar enbart för konfiguration (halvklot) och val av scenresurser:
- Config: config/daddle_config.json ("hemisphere": "north" | "south")
- L1 Bakgrunder: assets/bg/<årstid>/{day, day_weather, night, night_weather}.{png,jpg}
  med trygg fallback inom årstiden och därefter till assets/bg_placeholder.png.
- L2 Väderpaket: assets/weather/<namn>_{start,loop,stop}.png (snö endast på vintern)
- L3 Händelser:  assets/random/*.png (en-fils sprite sheets)
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime

from core.path_core import PathCore

SUPPORTED_BG_EXTS = (".png", ".jpg", ".jpeg", ".webp")
SEASONS = ("winter", "spring", "summer", "autumn")
NORTH_TO_SOUTH = {
    "winter": "summer",
    "spring": "autumn",
    "summer": "winter",
    "autumn": "spring",
}


@dataclass(frozen=True)
class WeatherSet:
    """Representerar en komplett 3-stegscykel (start -> loop -> stop) för ett väder."""
    name: str
    start_path: str
    loop_path: str
    stop_path: str


def load_hemisphere() -> str:
    """
    Läser 'hemisphere' ('north' eller 'south') från config/daddle_config.json.
    Skapar en ren standardfil med 'north' om den saknas.
    """
    cfg_path = PathCore.get_config_path("daddle_config.json")
    if not os.path.isfile(cfg_path):
        try:
            with open(cfg_path, "w", encoding="utf-8") as fh:
                json.dump({"hemisphere": "north"}, fh, indent=2)
        except OSError:
            pass
        return "north"

    try:
        with open(cfg_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        hemi = str(data.get("hemisphere", "north")).strip().lower()
        return "south" if hemi == "south" else "north"
    except (OSError, ValueError):
        return "north"


def current_season(now: datetime | None = None, hemisphere: str | None = None) -> str:
    """Returnerar aktuell årstid ('winter', 'spring', 'summer', 'autumn') för valt halvklot."""
    dt = now or datetime.now()
    if dt.month in (12, 1, 2):
        north_season = "winter"
    elif dt.month in (3, 4, 5):
        north_season = "spring"
    elif dt.month in (6, 7, 8):
        north_season = "summer"
    else:
        north_season = "autumn"

    hemi = hemisphere or load_hemisphere()
    return NORTH_TO_SOUTH[north_season] if hemi == "south" else north_season


def is_night(now: datetime | None = None) -> bool:
    """Returnerar True mellan 18:00 och 05:59, annars False (dag)."""
    dt = now or datetime.now()
    return dt.hour >= 18 or dt.hour < 6


def ensure_season_folders() -> None:
    """Skapar mappstrukturen assets/bg/<årstid>/ så det är tydligt var bilderna ska ligga."""
    for season in SEASONS:
        os.makedirs(PathCore.get_asset_path("bg", season), exist_ok=True)


def _find_named_bg(folder: str, stem: str) -> str:
    """Letar efter <stem>.png / .jpg / .jpeg / .webp i angiven mapp."""
    if not os.path.isdir(folder):
        return ""
    for ext in SUPPORTED_BG_EXTS:
        candidate = os.path.join(folder, f"{stem}{ext}")
        if os.path.isfile(candidate):
            return candidate
    return ""


def select_background(
    season: str | None = None,
    night: bool | None = None,
    has_weather: bool = False,
) -> str:
    """
    Väljer bakgrundsbild utifrån årstid, dag/natt och väderläge:
      1. <day|night>_weather  (om has_weather=True)
      2. <day|night>          (grundläge eller fallback om _weather saknas)
      3. Motsatt dygn         (om bara dag- eller nattbilder är klara än)
      4. assets/bg_placeholder.png eller assets/bg.png
    """
    active_season = season or current_season()
    night_mode = is_night() if night is None else night
    folder = PathCore.get_asset_path("bg", active_season)

    time_key = "night" if night_mode else "day"
    other_time = "day" if night_mode else "night"

    priority: list[str] = []
    if has_weather:
        priority.append(f"{time_key}_weather")
    priority.append(time_key)
    if has_weather:
        priority.append(f"{other_time}_weather")
    priority.append(other_time)

    for stem in priority:
        found = _find_named_bg(folder, stem)
        if found:
            return found

    for fallback_stem in ("bg_placeholder", "bg"):
        found = _find_named_bg(PathCore.get_asset_path(), fallback_stem)
        if found:
            return found

    return ""


def list_weather_sets(season: str | None = None) -> list[WeatherSet]:
    """
    Hittar alla kompletta väderpaket (<namn>_start.png, <namn>_loop.png, <namn>_stop.png)
    i assets/weather/. Filtrerar bort snö ('snow') om årstiden inte är 'winter'.
    """
    active_season = season or current_season()
    folder = PathCore.get_asset_path("weather")
    if not os.path.isdir(folder):
        return []

    files = {
        name.lower(): os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(".png") and os.path.isfile(os.path.join(folder, name))
    }

    bases: set[str] = set()
    for fname in files:
        if fname.endswith("_loop.png"):
            bases.add(fname[: -len("_loop.png")])

    sets: list[WeatherSet] = []
    for base in sorted(bases):
        if "snow" in base and active_season != "winter":
            continue

        start_p = files.get(f"{base}_start.png", "")
        loop_p = files.get(f"{base}_loop.png", "")
        stop_p = files.get(f"{base}_stop.png", "")

        if start_p and loop_p and stop_p:
            sets.append(
                WeatherSet(
                    name=base,
                    start_path=start_p,
                    loop_path=loop_p,
                    stop_path=stop_p,
                )
            )
    return sets


def list_random_events() -> list[str]:
    """Returnerar alla en-fils sprite sheets (.png) i assets/random/."""
    folder = PathCore.get_asset_path("random")
    if not os.path.isdir(folder):
        return []

    return sorted(
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(".png") and os.path.isfile(os.path.join(folder, name))
    )

```
