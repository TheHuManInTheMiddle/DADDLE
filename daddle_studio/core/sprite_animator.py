# core/sprite_animator.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. STUDIO — Sprite Animator (v0.8)

Ansvarar enbart för att rendera en lista med 444x790 RGBA-bildrutor för:
- path:  Enhetlig bana/bildremsa driven av `source_frames >= 1`:
         * source_frames == 1 -> statiskt objekt längs linjär bana (tåg, drönare, bil)
         * source_frames > 1  -> animerad horisontell bildremsa (gående person, fågel)
                                 längs bana eller på plats (utan individuell auto-beskärning
                                 per ruta så fotlinje och centrum hålls 100 % stabila)
- pulse: Punkt-effekt på plats (gnistor, stötvåg, blinkande skylt)

FRAMTIDA IDÉ (På hyllan):
Flerstegsbanor / Waypoints (A -> B -> C -> D) där varje delsträcka kan ha egen
slutskala och valfri ny sprite-remsa (t.ex. när en figur byter gångriktning vid en
hörnpunkt). Tills vidare kan delsträckor exporteras separat och läggas ihop.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass

from PIL import Image

from core.image_prep import (
    SCENE_HEIGHT,
    SCENE_WIDTH,
    apply_clip,
    build_clip_mask,
    extract_sprite,
    key_out_image,
)


@dataclass
class SpriteSpec:
    """Specifikation för en objektanimation (path eller pulse)."""
    sprite_path: str
    key_mode: str = "rgba"             # "rgba" | "black_glow" | "corner_key"
    key_tolerance: int = 35
    mode: str = "path"                 # "path" (1 eller N rutor) | "pulse"
    x1: float = 213.0
    y1: float = 515.0
    x2: float = 213.0
    y2: float = 515.0
    scale_start: float = 1.0
    scale_end: float = 1.0
    base_width: int = 80
    frames: int = 16
    source_frames: int = 1             # 1 = enskild sprite, >1 = antal poser i horisontell bildremsa
    soft_glow: bool = False            # True -> pulserar 55 %-100 % istället för 0 %-100 %
    rotate_along_path: bool = False
    fade_edges: bool = True
    clip_polygon: list[tuple[float, float]] | None = None


def _load_sequence_poses(
    src_path: str,
    source_frames: int,
    key_mode: str,
    tolerance: int,
) -> list[Image.Image]:
    """Delar upp en horisontell sprite-remsa i N frilagda poser utan att rubba fotfästet."""
    n_src = max(1, int(source_frames))
    with Image.open(src_path) as im:
        keyed_strip = key_out_image(
            im,
            key_mode=key_mode,
            tolerance=tolerance,
            crop_to_content=False,
        )

    strip_w, strip_h = keyed_strip.size
    cell_w = strip_w / n_src
    poses: list[Image.Image] = []
    for idx in range(n_src):
        left = round(idx * cell_w)
        right = round((idx + 1) * cell_w)
        if right <= left:
            right = min(strip_w, left + 1)
        poses.append(keyed_strip.crop((left, 0, right, strip_h)))
    return poses


def _apply_alpha_multiplier(im: Image.Image, alpha_mult: float) -> Image.Image:
    if alpha_mult >= 0.999:
        return im
    clamped = max(0.0, min(1.0, alpha_mult))
    r, g, b, a = im.split()
    a = a.point(lambda v: round(v * clamped))
    return Image.merge("RGBA", (r, g, b, a))


def render_sprite_frames(spec: SpriteSpec) -> list[Image.Image]:
    """Renderar och returnerar en lista med 444x790 RGBA-bildrutor."""
    if not spec.sprite_path or not os.path.isfile(spec.sprite_path):
        raise FileNotFoundError("Ingen spritefil vald i workspace/.")

    clip_mask = build_clip_mask(spec.clip_polygon)
    dx = spec.x2 - spec.x1
    dy = spec.y2 - spec.y1
    angle_deg = -math.degrees(math.atan2(dy, dx)) if (dx != 0 or dy != 0) else 0.0

    effective_mode = "path" if spec.mode in ("path", "sequence") else spec.mode
    n_src = max(1, int(spec.source_frames))
    is_fullframe = spec.base_width >= SCENE_WIDTH

    if effective_mode == "pulse":
        poses = [
            extract_sprite(
                spec.sprite_path,
                spec.key_mode,
                spec.key_tolerance,
                crop_to_content=not is_fullframe,
            )
        ]
        n_frames = max(1, int(spec.frames))
    elif n_src > 1:
        poses = _load_sequence_poses(
            spec.sprite_path,
            n_src,
            spec.key_mode,
            spec.key_tolerance,
        )
        n_frames = max(1, int(spec.frames))
    else:
        poses = [
            extract_sprite(
                spec.sprite_path,
                spec.key_mode,
                spec.key_tolerance,
                crop_to_content=not is_fullframe,
            )
        ]
        n_frames = max(2, int(spec.frames))

    rendered: list[Image.Image] = []
    for i in range(n_frames):
        t = 0.0 if n_frames == 1 else (i / (n_frames - 1))

        if effective_mode == "pulse":
            if n_frames == 1:
                pulse_t = 1.0
                alpha_mult = 1.0
            else:
                pulse_t = math.sin(t * math.pi)
                if spec.soft_glow:
                    wave = 0.5 - 0.5 * math.cos(t * math.tau)
                    alpha_mult = 0.55 + 0.45 * wave
                else:
                    alpha_mult = pulse_t if spec.fade_edges else 1.0

            cx = (SCENE_WIDTH / 2.0) if is_fullframe else spec.x1
            cy = (SCENE_HEIGHT / 2.0) if is_fullframe else spec.y1
            scale = 1.0 if is_fullframe else (spec.scale_start + (spec.scale_end - spec.scale_start) * pulse_t)
            pose_im = poses[0]
        else:
            cx = spec.x1 + dx * t
            cy = spec.y1 + dy * t
            scale = spec.scale_start + (spec.scale_end - spec.scale_start) * t
            pose_im = poses[i % len(poses)]
            if spec.fade_edges and n_frames > 2:
                edge_window = 0.12 if n_src > 1 else 0.15
                edge = min(t, 1.0 - t) / edge_window
                alpha_mult = max(0.0, min(1.0, edge))
            else:
                alpha_mult = 1.0

        if is_fullframe and effective_mode == "pulse":
            step_im = pose_im.resize((SCENE_WIDTH, SCENE_HEIGHT), Image.Resampling.LANCZOS)
        else:
            target_w = max(2, round(spec.base_width * scale))
            aspect = pose_im.height / max(1, pose_im.width)
            target_h = max(2, round(target_w * aspect))
            step_im = pose_im.resize((target_w, target_h), Image.Resampling.LANCZOS)

        if spec.rotate_along_path and effective_mode == "path":
            step_im = step_im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

        step_im = _apply_alpha_multiplier(step_im, alpha_mult)

        canvas = Image.new("RGBA", (SCENE_WIDTH, SCENE_HEIGHT), (0, 0, 0, 0))
        paste_x = round(cx - step_im.width / 2)
        paste_y = round(cy - step_im.height / 2)
        canvas.alpha_composite(step_im, dest=(paste_x, paste_y))
        canvas = apply_clip(canvas, clip_mask)
        rendered.append(canvas)

    return rendered
