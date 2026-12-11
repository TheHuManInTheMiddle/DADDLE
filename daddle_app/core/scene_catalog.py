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
