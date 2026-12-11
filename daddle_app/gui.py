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
