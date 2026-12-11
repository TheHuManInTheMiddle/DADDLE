# core/weather_engine.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. STUDIO — Weather Engine (v0.8)

Ansvarar enbart för att rendera 444x790 RGBA-bildrutor för L2 Weather:
- 3-stegs vädersekvens ("tile_sequence"): Start -> Loop -> Stopp från en 444x790 väderbricka
"""

from __future__ import annotations

import os

from PIL import Image

from core.image_prep import SCENE_HEIGHT, SCENE_WIDTH, key_out_image


def _prepare_weather_tile(
    sprite_path: str,
    key_mode: str = "black_glow",
    tolerance: int = 35,
) -> Image.Image:
    """Öppnar, frilägger och normaliserar en 444x790 väderbricka till RGBA."""
    if not sprite_path or not os.path.isfile(sprite_path):
        raise FileNotFoundError("Ingen väderbricka vald i workspace/.")

    with Image.open(sprite_path) as im:
        tile = key_out_image(
            im,
            key_mode=key_mode,
            tolerance=tolerance,
            crop_to_content=False,
        )

    if tile.size != (SCENE_WIDTH, SCENE_HEIGHT):
        tile = tile.resize((SCENE_WIDTH, SCENE_HEIGHT), Image.Resampling.LANCZOS)

    return tile


def render_weather_sequence_set(
    sprite_path: str,
    key_mode: str = "black_glow",
    tolerance: int = 35,
    frames: int = 16,
) -> dict[str, list[Image.Image]]:
    """
    Skapar tre matchande sekvenser (start, loop, stop) från en 444x790 väderbricka
    genom deterministisk 444x1580 (9:32) kamerarullning nedåt:

    - start: [Bricka överst, Tomt nederst] -> kameran rullar Y: 790 -> 0 (infallande väder)
    - loop:  [Bricka överst, Bricka nederst] -> kameran rullar Y: 790 -> 0 (sömlös loop)
    - stop:  [Tomt överst, Bricka nederst] -> kameran rullar Y: 790 -> 0 (utfallande väder)
    """
    n_frames = max(4, int(frames))
    tile = _prepare_weather_tile(
        sprite_path=sprite_path,
        key_mode=key_mode,
        tolerance=tolerance,
    )

    strip_h = SCENE_HEIGHT * 2

    start_canvas = Image.new("RGBA", (SCENE_WIDTH, strip_h), (0, 0, 0, 0))
    start_canvas.paste(tile, (0, 0))

    loop_canvas = Image.new("RGBA", (SCENE_WIDTH, strip_h), (0, 0, 0, 0))
    loop_canvas.paste(tile, (0, 0))
    loop_canvas.paste(tile, (0, SCENE_HEIGHT))

    stop_canvas = Image.new("RGBA", (SCENE_WIDTH, strip_h), (0, 0, 0, 0))
    stop_canvas.paste(tile, (0, SCENE_HEIGHT))

    start_frames: list[Image.Image] = []
    loop_frames: list[Image.Image] = []
    stop_frames: list[Image.Image] = []

    for i in range(n_frames):
        t_linear = i / (n_frames - 1)
        y_linear = round(SCENE_HEIGHT * (1.0 - t_linear))

        t_loop = i / n_frames
        y_loop = round(SCENE_HEIGHT * (1.0 - t_loop))

        start_frames.append(
            start_canvas.crop((0, y_linear, SCENE_WIDTH, y_linear + SCENE_HEIGHT))
        )
        loop_frames.append(
            loop_canvas.crop((0, y_loop, SCENE_WIDTH, y_loop + SCENE_HEIGHT))
        )
        stop_frames.append(
            stop_canvas.crop((0, y_linear, SCENE_WIDTH, y_linear + SCENE_HEIGHT))
        )

    return {
        "start": start_frames,
        "loop": loop_frames,
        "stop": stop_frames,
    }
