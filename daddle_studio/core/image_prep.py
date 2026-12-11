# core/image_prep.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. STUDIO — Image Prep (v0.8)

Ansvarar enbart för bildförberedelse och maskning:
- Skala och centrumbeskära bakgrund till exakt 444x790 px RGBA
- Lista tillgängliga spritefiler i workspace/
- Frilägga sprites (RGBA, svart glöd -> alfa, enfärgat hörn -> alfa)
- Bygga och applicera polygon-klippmasker
"""

from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw

from core.path_core import PathCore

SCENE_WIDTH = 444
SCENE_HEIGHT = 790
SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def normalize_background(src_path: str, dst_path: str) -> str:
    """Skalar och centrumbeskär en bakgrundsbild till exakt 444x790 px RGBA."""
    with Image.open(src_path) as im:
        rgba = im.convert("RGBA")
        src_w, src_h = rgba.size
        target_ratio = SCENE_WIDTH / SCENE_HEIGHT
        src_ratio = src_w / src_h

        if src_ratio > target_ratio:
            new_h = SCENE_HEIGHT
            new_w = max(SCENE_WIDTH, round(src_w * (SCENE_HEIGHT / src_h)))
        else:
            new_w = SCENE_WIDTH
            new_h = max(SCENE_HEIGHT, round(src_h * (SCENE_WIDTH / src_w)))

        resized = rgba.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - SCENE_WIDTH) // 2
        top = (new_h - SCENE_HEIGHT) // 2
        cropped = resized.crop((left, top, left + SCENE_WIDTH, top + SCENE_HEIGHT))
        cropped.save(dst_path, "PNG")
    return dst_path


def prepare_background(workspace_dir: str | None = None) -> str | None:
    """Hittar bg.* i workspace/, skapar bg_444x790.png och returnerar sökvägen."""
    ws = workspace_dir or PathCore.get_workspace_path()
    if not os.path.isdir(ws):
        return None

    bg_source = None
    for name in sorted(os.listdir(ws)):
        full = os.path.join(ws, name)
        if not os.path.isfile(full):
            continue
        lower = name.lower()
        _, ext = os.path.splitext(lower)
        if lower != "bg_444x790.png" and lower.startswith("bg.") and ext in SUPPORTED_EXTS:
            bg_source = full
            break

    dst_path = os.path.join(ws, "bg_444x790.png")
    if bg_source:
        return normalize_background(bg_source, dst_path)
    if os.path.isfile(dst_path):
        return dst_path
    return None


def list_workspace_sprites(workspace_dir: str | None = None) -> list[str]:
    """Returnerar sorterad lista med bildfiler i workspace/ (exklusive bg.*)."""
    ws = workspace_dir or PathCore.get_workspace_path()
    if not os.path.isdir(ws):
        return []

    sprites: list[str] = []
    for name in sorted(os.listdir(ws)):
        full = os.path.join(ws, name)
        if not os.path.isfile(full):
            continue
        lower = name.lower()
        _, ext = os.path.splitext(lower)
        if ext not in SUPPORTED_EXTS:
            continue
        if lower == "bg_444x790.png" or lower.startswith("bg."):
            continue
        sprites.append(name)
    return sprites


def key_out_image(
    im: Image.Image,
    key_mode: str = "rgba",
    tolerance: int = 35,
    crop_to_content: bool = True,
) -> Image.Image:
    """Konverterar en PIL-bild till äkta RGBA genom vald friläggningsmetod."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    if key_mode == "black_glow":
        lum = np.maximum(np.maximum(r, g), b)
        alpha = np.clip(lum, 0.0, 255.0)
        factor = np.where(lum > 1.0, 255.0 / np.maximum(lum, 1.0), 0.0)
        arr[:, :, 0] = np.clip(r * factor, 0, 255)
        arr[:, :, 1] = np.clip(g * factor, 0, 255)
        arr[:, :, 2] = np.clip(b * factor, 0, 255)
        arr[:, :, 3] = np.minimum(a, alpha)

    elif key_mode == "corner_key":
        corners = np.array(
            [arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]],
            dtype=np.float32,
        )
        bg_rgb = np.median(corners, axis=0)
        dist = np.sqrt(
            (r - bg_rgb[0]) ** 2 + (g - bg_rgb[1]) ** 2 + (b - bg_rgb[2]) ** 2
        )
        tol = max(1.0, float(tolerance))
        feather = max(6.0, tol * 0.35)
        alpha_factor = np.clip((dist - tol) / feather, 0.0, 1.0)
        arr[:, :, 3] = a * alpha_factor

    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    if crop_to_content:
        bbox = out.getbbox()
        return out.crop(bbox) if bbox else out
    return out


def extract_sprite(
    src_path: str,
    key_mode: str = "rgba",
    tolerance: int = 35,
    crop_to_content: bool = True,
) -> Image.Image:
    """Öppnar en bildfil och returnerar frilagd RGBA-bild."""
    with Image.open(src_path) as im:
        return key_out_image(
            im,
            key_mode=key_mode,
            tolerance=tolerance,
            crop_to_content=crop_to_content,
        )


def build_clip_mask(polygon: list[tuple[float, float]] | None) -> Image.Image | None:
    """Skapar en gråskalemask (444x790) för polygonklippning."""
    if not polygon or len(polygon) < 3:
        return None
    mask = Image.new("L", (SCENE_WIDTH, SCENE_HEIGHT), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(polygon, fill=255)
    return mask


def apply_clip(canvas: Image.Image, clip_mask: Image.Image | None) -> Image.Image:
    """Begränsar alfakanalen på en 444x790-duk till insidan av klippmasken."""
    if clip_mask is None:
        return canvas
    r, g, b, a = canvas.split()
    a_np = np.minimum(np.array(a, dtype=np.uint8), np.array(clip_mask, dtype=np.uint8))
    return Image.merge("RGBA", (r, g, b, Image.fromarray(a_np, mode="L")))
