# core/animator_engine.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. STUDIO — Animator Engine (Fasad v0.8)

Tunn samordnare som knyter ihop:
- core.image_prep      (bakgrund & friläggning)
- core.sprite_animator (bana/bildremsa & puls)
- core.weather_engine  (3-stegs vädersekvens: Start -> Loop -> Stopp)

och sparar färdiga en-fils horisontella RGBA sprite sheets (444*N x 790 px).
"""

from __future__ import annotations

import os

from PIL import Image

from core.image_prep import (
    SCENE_HEIGHT,
    SCENE_WIDTH,
    extract_sprite,
    list_workspace_sprites,
    normalize_background,
    prepare_background,
)
from core.sprite_animator import SpriteSpec, render_sprite_frames
from core.weather_engine import render_weather_sequence_set

__all__ = [
    "SCENE_WIDTH",
    "SCENE_HEIGHT",
    "SpriteSpec",
    "normalize_background",
    "prepare_background",
    "list_workspace_sprites",
    "extract_sprite",
    "export_sprite_sheet",
    "generate_weather_sequence_set",
]


def _save_strip(frames: list[Image.Image], out_path: str) -> dict:
    strip_w = SCENE_WIDTH * len(frames)
    strip = Image.new("RGBA", (strip_w, SCENE_HEIGHT), (0, 0, 0, 0))
    for idx, frame in enumerate(frames):
        strip.paste(frame, (idx * SCENE_WIDTH, 0))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    strip.save(out_path, "PNG")

    return {
        "frames": len(frames),
        "width": strip_w,
        "height": SCENE_HEIGHT,
    }


def export_sprite_sheet(spec: SpriteSpec, out_path: str) -> dict:
    """Renderar en objektanimation (path eller pulse) och sparar sprite sheet."""
    rendered = render_sprite_frames(spec)
    return _save_strip(rendered, out_path)


def generate_weather_sequence_set(
    out_dir: str,
    target: str,
    sprite_path: str,
    key_mode: str = "black_glow",
    tolerance: int = 35,
    frames: int = 16,
) -> dict:
    """
    Genererar och sparar tre matchande väder-sprite sheets:
    - <target>_start.png
    - <target>_loop.png
    - <target>_stop.png
    """
    sequences = render_weather_sequence_set(
        sprite_path=sprite_path,
        key_mode=key_mode,
        tolerance=tolerance,
        frames=frames,
    )

    os.makedirs(os.path.abspath(out_dir), exist_ok=True)
    files_meta: dict[str, dict] = {}

    for phase in ("start", "loop", "stop"):
        file_name = f"{target}_{phase}.png"
        out_path = os.path.join(out_dir, file_name)
        meta = _save_strip(sequences[phase], out_path)
        meta["file_name"] = file_name
        meta["output_path"] = out_path
        meta["url"] = f"/output/{file_name}"
        files_meta[phase] = meta

    loop_meta = files_meta["loop"]
    return {
        "sequence_set": True,
        "frames": loop_meta["frames"],
        "width": loop_meta["width"],
        "height": loop_meta["height"],
        "files": files_meta,
    }
