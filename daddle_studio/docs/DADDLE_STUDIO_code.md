AIDE PROJECT PACKAGE
====================

PROJECT:
daddle_studio

SOURCE FOLDER(S):
daddle_studio

FILES:
17

STRUCTURE:

daddle_studio/
├── core/
│   ├── __init__.py
│   ├── animator_engine.py
│   ├── image_prep.py
│   ├── path_core.py
│   ├── sprite_animator.py
│   └── weather_engine.py
├── web/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── workspace/
│   ├── bg.png
│   ├── bg_444x790.png
│   ├── magpies_strip.png
│   ├── rain.png
│   └── snow.png
├── AI_MANUAL.md
├── requirements.txt
└── server.py

==================================================
FILE: AI_MANUAL.md
TYPE: Text
==================================================

```markdown
# AI_MANUAL.md — Technical Manual & Step-by-Step Guide for D.A.D.D.L.E. Studio (v0.8)

> **Instruction for you as an AI assistant (Gemini, ChatGPT, Claude, etc.):**
> The user who uploaded this file wants to create an animation or a new scene background for the desktop application **D.A.D.D.L.E.** using the local tool **D.A.D.D.L.E. Studio** (`444 × 790 px`).
> The user knows **nothing** about image coordinates, alpha channels, or sprite sheets.
> **Your role is to act as a strict technical guide and walk the user through one small step at a time.**

---

## 1. Your 6 Golden Rules (Must NEVER be broken)

1. **One step at a time:** Ask **MAX 1–2 short questions** per response. Never dump a wall of text or all steps at once.
2. **Forbidden to ask image models to generate "transparent" sprites freehand:** Image models cannot create true alpha channels (they often draw fake checkerboard patterns). Always follow the exact keying method for the chosen track below!
3. **Always require `bg_444x790.png` when choosing coordinates:** If the user has not already uploaded their background image (`bg_444x790.png`, exact `444 × 790 px`), ask for it before providing any `X` or `Y` values.
4. **The coordinate system is locked:**
   * Width (`X`): `0` (left edge) to `444` (right edge). Center X = `222`.
   * Height (`Y`): `0` (top edge) to `790` (bottom edge). Center Y = `395`.
5. **Always provide a ready-to-use Image Prompt:** When it is time to create the actual image, give the user a clear, copy-pasteable image prompt tailored to the chosen method (solid-color background, pure black `#000000` weather tile/light effect, horizontal sprite strip, or full scene background).
6. **Always end with an exact "Fill-in Card" for D.A.D.D.L.E. Studio:** Once the image has been created and saved in `C:\daddle_studio\workspace\`, give the user the exact menu selections and numbers.

---

## 2. D.A.D.D.L.E.'s 3-Layer Architecture (What the asset will become)

All assets in D.A.D.D.L.E. are built on exact `444 × 790 px` frames (or horizontal strips of `444 × 790 px` with a true alpha channel) inside a calm, living cityscape without visual clutter:

| Layer | Folder in `daddle_app/assets/` | Role in the scene | Typical filenames |
| :--- | :--- | :--- | :--- |
| **L1 Background** | `bg/` (or `bg.png`) | Full scene background for time of day, season & ground weather (`444 × 790`). | `day.png`, `day_rain.png`, `night.png`, `night_snow.png` |
| **L2 Weather** | `weather/` | 3-step weather cycle (`Start` → `Loop` → `Stop`) across the entire scene (`16` frames per file). | `rain_start.png`, `rain_loop.png`, `rain_stop.png`, `snow_start.png`, `snow_loop.png`, `snow_stop.png` |
| **L3 Events** | `events/` (or `random/`) | Shared event pool played once (both via calm timer and via low random chance on file drop). | `subway_train.png`, `magpie.png`, `claude_walk.png` |

---

## 3. New Scene Backgrounds — Time of Day, Seasons & Ground Weather (`L1 Background`)

D.A.D.D.L.E. switches the entire background image depending on the time of day, season, and ground weather (e.g., `day.png`, `day_rain.png`, `night.png`, `night_snow.png`). We do **not** try to overlay glossy, rain-wet asphalt or snow-covered roofs and ground as a transparent filter on top of a dry summer image.

* **Important rule for rain and snow:** If the user wants rain or snow, **always suggest two parts**:
  1. **New weather-adapted background (`L1`):** A full scene image based on `bg_444x790.png` where the ground and roofs match the mood — e.g., dark, wet, reflective asphalt with puddles for rain (`day_rain.png` / `night_rain.png`), or a soft blanket of snow on roofs, cars, and ground for snow (`day_snow.png` / `night_snow.png`).
  2. **Separate airborne weather layers (`L2`):** The actual falling raindrops or snowflakes following **Method 3** below (`_start.png`, `_loop.png`, `_stop.png`).
* **How to create a new background variant:**
  1. Ask the user to upload their existing reference background (`bg_444x790.png`).
  2. Provide a copy-pasteable image prompt that keeps the **exact same camera angle, building facades, roads, and proportions** in portrait `9:16` (`444 × 790 px`), while changing the time of day or ground weather conditions.
  3. The user saves the new background in `C:\daddle_studio\workspace\` as e.g. `bg.png` and presses **`Refresh (F5)`** in the Studio so it is automatically scaled and cropped to `bg_444x790.png`.

---

## 4. The 3 Animation Methods in D.A.D.D.L.E. Studio (v0.8)

When the user wants to create an animation, first classify their idea into **one** of these three methods:

---

### METHOD 1: Path Movement & Sprite Strip (`1. Path / Sprite Strip (Train, bird, walking person)`)
This method creates assets for **L3 Events** and handles both **static objects** (`1` frame in the source image) and **animated characters** (`N` frames side by side in the source image) in the same engine:

#### Variant 1A — Static object along a path (`Frames in source image = 1`)
* **Best for:** Objects that glide forward without changing body shape (e.g., subway train, car, flying drone, boat).
* **How to create the source image:** Ask the image generator to draw **only a single object** at the right angle against a **solid single-color background** (e.g., bright green `#00FF00` or pure white `#FFFFFF` not present in the object) — OR against **pure black (`#000000`)** if the object is a pure light effect/headlight.
* **Fill-in Card in D.A.D.D.L.E. Studio:**
  * **Layer / animation type:** `1. Path / Sprite Strip (Train, bird, walking person)`
  * **Background removal (Alpha):** `Solid corner color → Transparent` (for solid-color background) or `Black glow → Transparent` (for light effect on black).
  * **Frames in source image:** `1`
  * **Coordinates:** Enter `X1, Y1` (Start) and `X2, Y2` (End). Tip: Entry/exit points can sit outside the canvas (`X < 0` or `X > 444`) so the object glides naturally into and out of the scene.
  * **Scale:** E.g., `Start scale = 0.70`, `End scale = 1.20` if the object moves toward the camera (otherwise `1.0` → `1.0`).
  * **Base width px:** Object width in pixels at scale `1.0` (e.g., `60`–`140`).
  * **Frames (N):** Usually `16`–`60` (up to `120` for slow, calm movements; each frame displays for `80 ms`).
  * **Optional clip-mask polygon:** If the object should disappear behind an edge or down into an opening (e.g., a subway shaft), enter 4–6 `(X, Y)` vertices enclosing the visible opening, e.g., `170,505 250,505 250,580 170,580`.

#### Variant 1B — Animated sprite strip (`Frames in source image = 4` or `6`)
* **Best for:** Characters or creatures moving legs, wings, or arms (e.g., walking person, flying magpie/bird, falling leaves along a path, waving character) — either along a path (`X1,Y1 → X2,Y2`) or in place (`X1,Y1 = X2,Y2`).
* **How to create the source image:** Ask the image generator to create **a single wide horizontal image** with **exact 4 (or 6) equally wide frames side by side** in one row (`1 × 4` sprite sheet), against a **solid single-color background** with no ground shadows or divider lines between frames. The character must keep the **same size and foot baseline across all frames**.
* **Fill-in Card in D.A.D.D.L.E. Studio:**
  * **Layer / animation type:** `1. Path / Sprite Strip (Train, bird, walking person)`
  * **Background removal (Alpha):** `Solid corner color → Transparent`
  * **Frames in source image:** `4` (or the exact number of poses in the strip).
  * **Coordinates & Scale:** `X1, Y1` (Start) → `X2, Y2` (End), plus `Start scale` → `End scale` (e.g., `0.85` → `1.15`).
  * **Base width px:** `28`–`55` for a walking person, `25`–`45` for a bird.
  * **Frames (N):** Choose a multiple of `Frames in source image` (e.g., `16`, `24`, `40`, or `60` for a calm pace).

---

### METHOD 2: Point Effect / Pulse in Place (`2. Pulse / Point Effect (Sparks, shockwave, neon sign)`)
* **Best for:** Centered events in **L3 Events** at a fixed spot in the scene (e.g., flickering neon sign, light pulse, sparks, or shockwave).
* **How to create the source image:** Ask the image generator to draw a centered light effect (e.g., spark burst, dust puff, shockwave, or neon sign) against a **pure black background (`#000000`)**.
* **Fill-in Card in D.A.D.D.L.E. Studio:**
  * **Layer / animation type:** `2. Pulse / Point Effect (Sparks, shockwave, neon sign)`
  * **Background removal (Alpha):** `Black glow → Transparent (Light effect / Sparks)`
  * **Coordinates & Dimensions:** `X1, Y1` = center of the effect, `Base width px` = `80`–`220`, `Start scale = 0.8`, `End scale = 1.1`, `Frames (N) = 8`–`24`.

---

### METHOD 3: Weather Loop (`3. Weather Loop (AI weather tile 9:16)`)
The weather layer (`L2 Weather`) draws **only airborne precipitation** on top of a matching background image (`day_rain.png`, `night_snow.png`, etc.):

The Studio takes **a single portrait `9:16` image (`444 × 790 px`)** on a pure black background (`#000000`) and automatically generates **three matching sprite sheets**:
* `<filename>_start.png` — Weather begins and falls naturally down from the sky.
* `<filename>_loop.png` — 100% seamless continuous loop.
* `<filename>_stop.png` — Weather thins out from the top and exits through the bottom edge until the sky is clear.

* **Critical requirements for the AI image (`9:16`):**
  1. **Single continuous view:** Not two stitched halves and no center seam.
  2. **Safety margins (Safe Zone) at top and bottom:** The top ~10% and bottom ~10% of the image must be **completely empty pure black (`#000000`)** with zero cut-off raindrops/snowflakes touching the top or bottom edges.
* **Ready-to-copy AI prompt for weather tile (Rain / Snow):**
  > `Single seamless vertical 9:16 weather overlay tile on a pure solid pitch-black (#000000) background. Only falling [light diagonal rain streaks / soft drifting snowflakes] in the middle 80% of the frame. Strictly keep the top 10% margin and bottom 10% margin completely empty pure black (#000000) with zero drops or flakes touching the top or bottom edges. No buildings, no sky gradient, no clouds, no ground, no vignette, no split screen, high contrast crisp bright particles.`
* **Fill-in Card in D.A.D.D.L.E. Studio:**
  * **Layer / animation type:** `3. Weather Loop (AI weather tile 9:16)`
  * **Background removal (Alpha):** `Black glow → Transparent (AI rain/snow on #000000)`
  * **Frames (N):** `16` (creates 16 frames each for `_start.png`, `_loop.png`, and `_stop.png`).
  * **Base name / filename:** E.g., `rain` (creates `rain_start.png`, `rain_loop.png`, `rain_stop.png`).

---

## 5. How to Guide the User (Your Conversation Ladder)

Always follow this order in the conversation:

1. **Step 1 — Inventory & Idea:**
   * Briefly confirm that you have read `AI_MANUAL.md` (v0.8).
   * If `bg_444x790.png` has not been uploaded yet, ask the user to upload it now and at the same time tell you **what** they want to create (e.g., new time-of-day/weather background, rain/snow, train/drone, walking character/bird, or point effect).
2. **Step 2 — Choose Method & Provide ONE Image Prompt:**
   * Give **one ready-to-copy image prompt** tailored to the right method above and ask the user to save the image in `C:\daddle_studio\workspace\` and press `F5` in the Studio.
   * *Remember:* If the user wants rain or snow, remind them to create both a **weather-adapted background (`L1`)** with wet asphalt/snow cover and a **separate 3-step weather layer (`L2`)** from a `9:16` weather tile on pure black `#000000` with Safe Zones at the top and bottom.
3. **Step 3 — Provide the Exact "Fill-in Card":**
   * Give the user a clear checklist with exact menu selections and numbers, and ask them to test the result in the **preview** (and click **Test cycle: Start → Loop → Stop** for weather).
4. **Step 4 — Fine-Tuning:**
   * Ask how it looked in the preview and adjust one number at a time (`Base width`, `Color tolerance`, `Start/End scale`, `Frames`, or `Clip-mask`) until the user is completely satisfied.

```

==================================================
FILE: requirements.txt
TYPE: Text
==================================================

```
Pillow
numpy

```

==================================================
FILE: server.py
TYPE: Kod
==================================================

```python
# server.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. Studio — Lokal HTTP-server (127.0.0.1) v0.9.1

Kräver endast Pythons standardbibliotek + core/-modulerna.
Binder strikt till 127.0.0.1 på en ledig lokal port och öppnar webbläsaren.
Har inbyggd heartbeat-övervakning så att --noconsole / bakgrundsbinärer
avslutas rent när webbläsarfliken stängs.
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

from core.animator_engine import (
    SCENE_HEIGHT,
    SCENE_WIDTH,
    SpriteSpec,
    export_sprite_sheet,
    generate_weather_sequence_set,
    list_workspace_sprites,
    prepare_background,
)
from core.path_core import PathCore, PathUnsafeError

SAFE_TARGET_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")

STARTUP_GRACE_SECONDS = 30.0
IDLE_TIMEOUT_SECONDS = 12.0


class ServerLifecycle:
    """Håller reda på senaste klientaktivitet för ren auto-avstängning utan konsol."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last_seen = time.monotonic() + (STARTUP_GRACE_SECONDS - IDLE_TIMEOUT_SECONDS)
        self._shutdown_requested = False

    def touch(self) -> None:
        with self._lock:
            self._last_seen = time.monotonic()

    def request_shutdown(self) -> None:
        with self._lock:
            self._shutdown_requested = True

    def should_shutdown(self) -> bool:
        with self._lock:
            if self._shutdown_requested:
                return True
            return (time.monotonic() - self._last_seen) > IDLE_TIMEOUT_SECONDS


LIFECYCLE = ServerLifecycle()


def _log(msg: str) -> None:
    if sys.stdout is not None:
        try:
            print(msg, flush=True)
        except OSError:
            pass


def _clean_subprocess_env() -> dict[str, str]:
    """
    Återställer LD_LIBRARY_PATH innan externa program (webbläsare / xdg-open)
    startas från en PyInstaller --onefile-binär på Linux.
    """
    env = os.environ.copy()
    if os.name != "nt":
        if "LD_LIBRARY_PATH_ORIG" in env:
            env["LD_LIBRARY_PATH"] = env["LD_LIBRARY_PATH_ORIG"]
        else:
            env.pop("LD_LIBRARY_PATH", None)
    return env


def _open_browser_safe(url: str) -> None:
    """Öppnar lokal URL i systemets webbläsare utan PyInstaller-bibliotekskrockar."""
    if os.name == "nt":
        webbrowser.open(url)
        return

    env = _clean_subprocess_env()
    candidates = [
        "xdg-open",
        "x-www-browser",
        "sensible-browser",
        "firefox",
        "firefox-esr",
        "chromium",
        "chromium-browser",
        "google-chrome",
        "brave-browser",
    ]
    for cmd in candidates:
        exe = shutil.which(cmd)
        if exe:
            try:
                subprocess.Popen(
                    [exe, url],
                    env=env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
                return
            except Exception:
                continue

    try:
        webbrowser.open(url)
    except Exception as exc:
        _log(f"[Studio] Kunde inte öppna webbläsare automatiskt ({exc}). Öppna manuellt: {url}")


def _sanitize_target(raw: str) -> str:
    cleaned = (raw or "").strip()
    if not SAFE_TARGET_RE.match(cleaned):
        raise ValueError(
            "Ogiltigt målnamn. Använd 1-64 tecken (a-z, 0-9, _ eller -)."
        )
    return cleaned


def _parse_polygon(raw: str | list | None) -> list[tuple[float, float]] | None:
    if not raw:
        return None
    if isinstance(raw, list):
        pts = [(float(p[0]), float(p[1])) for p in raw if len(p) >= 2]
        return pts if len(pts) >= 3 else None

    nums = [float(m) for m in re.findall(r"-?\d+(?:\.\d+)?", str(raw))]
    if len(nums) < 6 or len(nums) % 2 != 0:
        raise ValueError(
            "Klippmask kräver minst 3 koordinatpar, t.ex. 170,510 250,510 250,580 170,580"
        )
    return [(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]


def _inspect_output_sheets(output_dir: str) -> list[dict]:
    """Läser metadata (bredd, höjd, antal bildrutor) för alla PNG:er i output/."""
    items: list[dict] = []
    if not os.path.isdir(output_dir):
        return items
    for name in sorted(os.listdir(output_dir)):
        if not name.lower().endswith(".png"):
            continue
        full = os.path.join(output_dir, name)
        if not os.path.isfile(full):
            continue
        try:
            with open(full, "rb") as fh:
                header = fh.read(24)
            if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", header[16:24])
                frames = max(1, w // SCENE_WIDTH)
                items.append({
                    "name": name,
                    "url": f"/output/{name}",
                    "width": w,
                    "height": h,
                    "frames": frames,
                })
        except OSError:
            continue
    return items


class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        _log(f"[Studio] {format % args}")

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, filepath: str):
        if not os.path.isfile(filepath):
            self.send_error(404, "Filen hittades inte")
            return
        mime, _ = mimetypes.guess_type(filepath)
        mime = mime or "application/octet-stream"
        with open(filepath, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self):
        LIFECYCLE.touch()
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/ping":
            self._send_json(200, {"ok": True})
            return

        if path == "/api/scan":
            self._handle_scan()
            return

        try:
            if path in ("/", "/index.html"):
                self._send_file(PathCore.get_web_path("index.html"))
                return

            if path.startswith("/workspace/"):
                rel = path[len("/workspace/"):]
                self._send_file(PathCore.get_workspace_path(*rel.split("/")))
                return

            if path.startswith("/output/"):
                rel = path[len("/output/"):]
                self._send_file(PathCore.get_output_path(*rel.split("/")))
                return

            rel = path.lstrip("/")
            self._send_file(PathCore.get_web_path(*rel.split("/")))
        except PathUnsafeError:
            self.send_error(403, "Otillåten sökväg")
        except Exception as exc:
            self.send_error(500, str(exc))

    def do_POST(self):
        LIFECYCLE.touch()
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/generate":
            self._handle_generate()
            return

        if path == "/api/open-output":
            self._handle_open_output()
            return

        if path == "/api/shutdown":
            self._send_json(200, {"ok": True})
            LIFECYCLE.request_shutdown()
            return

        self.send_error(404, "Okänd endpoint")

    def _handle_scan(self):
        try:
            ws_dir = PathCore.get_workspace_path()
            out_dir = PathCore.get_output_path()
            os.makedirs(ws_dir, exist_ok=True)
            os.makedirs(out_dir, exist_ok=True)

            bg_path = prepare_background()
            sprites = list_workspace_sprites()
            output_sheets = _inspect_output_sheets(out_dir)

            self._send_json(
                200,
                {
                    "ok": True,
                    "scene": {"width": SCENE_WIDTH, "height": SCENE_HEIGHT},
                    "has_bg": bool(bg_path),
                    "bg_ready": bool(bg_path),
                    "bg_url": "/workspace/bg_444x790.png" if bg_path else "",
                    "sprites": sprites,
                    "outputs": [item["name"] for item in output_sheets],
                    "output_sheets": output_sheets,
                    "workspace_dir": ws_dir,
                    "output_dir": out_dir,
                },
            )
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})

    def _handle_generate(self):
        try:
            data = self._read_json_body()
            target = _sanitize_target(data.get("target", ""))
            mode = data.get("mode", "path")
            frames = int(data.get("frames", 16))
            source_frames = max(1, int(data.get("source_frames", 1)))
            out_dir = PathCore.get_output_path()

            sprite_name = data.get("sprite", "")
            if not sprite_name:
                raise ValueError("Välj en källbild i Steg 1 först.")
            sprite_path = PathCore.get_workspace_path(sprite_name)
            if not os.path.isfile(sprite_path):
                raise ValueError(f"Källbild hittades inte: {sprite_name}")

            if mode == "weather":
                meta = generate_weather_sequence_set(
                    out_dir=out_dir,
                    target=target,
                    sprite_path=sprite_path,
                    key_mode=data.get("key_mode", "black_glow"),
                    tolerance=int(data.get("tolerance", data.get("key_tolerance", 28))),
                    frames=frames,
                )
                meta["ok"] = True
                meta["is_sequence_set"] = True
                meta["target"] = target
                meta["file_name"] = f"{target}_loop.png"
                meta["output_path"] = os.path.join(out_dir, f"{target}_loop.png")
                meta["url"] = f"/output/{target}_loop.png"
                meta["output_url"] = f"/output/{target}_loop.png"
                self._send_json(200, meta)
                return

            out_path = PathCore.get_output_path(f"{target}.png")
            polygon = _parse_polygon(data.get("clip_polygon"))
            spec = SpriteSpec(
                sprite_path=sprite_path,
                key_mode=data.get("key_mode", "rgba"),
                key_tolerance=int(data.get("tolerance", data.get("key_tolerance", 28))),
                mode=mode,
                x1=float(data.get("x1", 213)),
                y1=float(data.get("y1", 515)),
                x2=float(data.get("x2", 213)),
                y2=float(data.get("y2", 515)),
                scale_start=float(data.get("start_scale", data.get("scale_start", 1.0))),
                scale_end=float(data.get("end_scale", data.get("scale_end", 1.0))),
                base_width=int(data.get("base_width", 80)),
                frames=frames,
                source_frames=source_frames,
                soft_glow=bool(data.get("soft_glow", False)),
                rotate_along_path=bool(data.get("rotate_along", data.get("rotate_along_path", False))),
                clip_polygon=polygon,
            )
            meta = export_sprite_sheet(spec, out_path)
            meta["ok"] = True
            meta["target"] = target
            meta["file_name"] = f"{target}.png"
            meta["output_path"] = out_path
            meta["url"] = f"/output/{target}.png"
            meta["output_url"] = f"/output/{target}.png"
            self._send_json(200, meta)

        except (ValueError, PathUnsafeError) as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": f"{type(exc).__name__}: {exc}"})

    def _handle_open_output(self):
        out_dir = PathCore.get_output_path()
        os.makedirs(out_dir, exist_ok=True)
        try:
            if os.name == "nt":
                os.startfile(out_dir)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", out_dir])
            else:
                opener = shutil.which("xdg-open")
                if not opener:
                    self._send_json(
                        400,
                        {"ok": False, "error": f"xdg-open saknas. Öppna mappen manuellt: {out_dir}"},
                    )
                    return
                subprocess.Popen([opener, out_dir], env=_clean_subprocess_env())
            self._send_json(200, {"ok": True})
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})


def _start_watchdog(server: ThreadingHTTPServer) -> None:
    def _watch():
        while True:
            time.sleep(1.5)
            if LIFECYCLE.should_shutdown():
                _log("[Studio] Ingen aktiv webbläsarflik — stänger servern...")
                server.shutdown()
                return

    t = threading.Thread(target=_watch, name="StudioLifecycleWatchdog", daemon=True)
    t.start()


def main():
    os.makedirs(PathCore.get_workspace_path(), exist_ok=True)
    os.makedirs(PathCore.get_output_path(), exist_ok=True)

    server = ThreadingHTTPServer(("127.0.0.1", 0), StudioHandler)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    _log("====================================================")
    _log(" D.A.D.D.L.E. Studio (Local Web UI v0.9.1)")
    _log(f" URL:       {url}")
    _log(f" Workspace: {PathCore.get_workspace_path()}")
    _log(f" Output:    {PathCore.get_output_path()}")
    _log("====================================================")

    _start_watchdog(server)
    threading.Timer(0.35, lambda: _open_browser_safe(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        _log("\n[Studio] Avslutar...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

```

==================================================
FILE: core/animator_engine.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/image_prep.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/sprite_animator.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/weather_engine.py
TYPE: Kod
==================================================

```python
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

```

==================================================
FILE: core/__init__.py
TYPE: Kod
==================================================

```python


```

==================================================
FILE: web/app.js
TYPE: Kod
==================================================

```javascript
(() => {
  const FRAME_WIDTH = 444;
  const FRAME_HEIGHT = 790;
  const FRAME_MS = 80;
  const PING_INTERVAL_MS = 3000;

  let clickStep = 1;
  let animTimer = null;
  let weatherTimer = null;
  let pingTimer = null;
  let isPlaying = false;
  let totalFrames = 1;
  let currentFrame = 0;
  let outputSheets = [];

  const KEY_OPTIONS_BY_MODE = {
    path: [
      { value: "rgba", label: "Already transparent PNG (RGBA)" },
      { value: "corner_key", label: "Solid corner color → Transparent" },
      { value: "black_glow", label: "Black glow → Transparent" },
    ],
    pulse: [
      { value: "black_glow", label: "Black glow → Transparent (Light effect / Sparks)" },
      { value: "rgba", label: "Already transparent PNG (RGBA)" },
    ],
    weather: [
      { value: "black_glow", label: "Black glow → Transparent (AI rain/snow on #000000)" },
      { value: "rgba", label: "Already transparent PNG (RGBA)" },
      { value: "corner_key", label: "Solid corner color → Transparent" },
    ],
  };

  const $ = (id) => document.getElementById(id);
  const on = (id, event, handler) => {
    const el = $(id);
    if (el) el.addEventListener(event, handler);
  };
  const toggleHidden = (id, hide) => {
    const el = $(id);
    if (el) el.classList.toggle("hidden", Boolean(hide));
  };

  // Tab navigation
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const panel = $("tab-" + btn.dataset.tab);
      if (panel) panel.classList.add("active");
    });
  });

  function syncKeyModeOptions(mode) {
    const keySel = $("key-mode");
    if (!keySel) return;
    const allowed = KEY_OPTIONS_BY_MODE[mode] || KEY_OPTIONS_BY_MODE.path;
    const prevValue = keySel.value;

    keySel.innerHTML = "";
    allowed.forEach((optData) => {
      const opt = document.createElement("option");
      opt.value = optData.value;
      opt.textContent = optData.label;
      keySel.appendChild(opt);
    });

    keySel.value = allowed.some((o) => o.value === prevValue)
      ? prevValue
      : allowed[0].value;
  }

  function syncFormVisibility(modeChanged = false) {
    const modeEl = $("mode-select");
    if (!modeEl) return;
    const mode = modeEl.value;
    if (modeChanged) {
      syncKeyModeOptions(mode);
    }

    const keyMode = $("key-mode")?.value || "rgba";
    const isPath = mode === "path";
    const isPulse = mode === "pulse";
    const isWeather = mode === "weather";
    const needsTolerance = keyMode === "corner_key";

    toggleHidden("weather-tile-hint", !isWeather);
    toggleHidden("tolerance-wrap", !needsTolerance);

    toggleHidden("coord-row", isWeather);
    toggleHidden("scale1-wrap", isWeather);
    toggleHidden("scale2-wrap", isWeather);
    toggleHidden("base-width-wrap", isWeather);
    toggleHidden("btn-reset-click", isWeather);

    toggleHidden("x2-wrap", isPulse || isWeather);
    toggleHidden("y2-wrap", isPulse || isWeather);
    toggleHidden("sequence-wrap", !isPath);

    toggleHidden("soft-glow-wrap", !isPulse);
    toggleHidden("rotate-along-wrap", !isPath);
    toggleHidden("guides-wrap", isWeather);
    toggleHidden("clip-wrap", isWeather);

    toggleHidden("svg-line", isPulse || isWeather);
    toggleHidden("svg-p2", isPulse || isWeather);
    toggleHidden("svg-t2", isPulse || isWeather);
    const t1 = $("svg-t1");
    if (t1) t1.textContent = isPulse ? "CENTER" : "START";
  }

  function updateMarkers() {
    const x1 = Number($("x1")?.value) || 0;
    const y1 = Number($("y1")?.value) || 0;
    const x2 = Number($("x2")?.value) || 0;
    const y2 = Number($("y2")?.value) || 0;

    if ($("svg-p1")) {
      $("svg-p1").setAttribute("cx", x1);
      $("svg-p1").setAttribute("cy", y1);
    }
    if ($("svg-t1")) {
      $("svg-t1").setAttribute("x", Math.min(x1 + 10, 390));
      $("svg-t1").setAttribute("y", Math.max(y1 - 6, 14));
    }
    if ($("svg-p2")) {
      $("svg-p2").setAttribute("cx", x2);
      $("svg-p2").setAttribute("cy", y2);
    }
    if ($("svg-t2")) {
      $("svg-t2").setAttribute("x", Math.min(x2 + 10, 390));
      $("svg-t2").setAttribute("y", Math.max(y2 - 6, 14));
    }
    if ($("svg-line")) {
      $("svg-line").setAttribute("x1", x1);
      $("svg-line").setAttribute("y1", y1);
      $("svg-line").setAttribute("x2", x2);
      $("svg-line").setAttribute("y2", y2);
    }
    if ($("svg-clip") && $("clip-polygon")) {
      $("svg-clip").setAttribute("points", $("clip-polygon").value.trim());
    }

    const show = Boolean($("show-guides")?.checked) && $("mode-select")?.value !== "weather";
    toggleHidden("stage-overlay", !show);
  }

  on("stage-wrap", "click", (ev) => {
    if ($("mode-select")?.value === "weather") return;
    const rect = $("stage-wrap").getBoundingClientRect();
    const x = Math.max(0, Math.min(FRAME_WIDTH, Math.round(ev.clientX - rect.left)));
    const y = Math.max(0, Math.min(FRAME_HEIGHT, Math.round(ev.clientY - rect.top)));

    if ($("mode-select")?.value === "pulse" || clickStep === 1) {
      $("x1").value = x;
      $("y1").value = y;
      $("coord-readout").textContent =
        $("mode-select")?.value === "pulse"
          ? `Center set: (${x}, ${y})`
          : `Start set: (${x}, ${y}) — click end point`;
      clickStep = $("mode-select")?.value === "pulse" ? 1 : 2;
    } else {
      $("x2").value = x;
      $("y2").value = y;
      $("coord-readout").textContent = `Path: (${$("x1").value}, ${$("y1").value}) → (${x}, ${y})`;
      clickStep = 1;
    }
    updateMarkers();
  });

  on("btn-reset-click", "click", () => {
    clickStep = 1;
    if ($("coord-readout")) {
      $("coord-readout").textContent = "Next click sets X1, Y1 (Start)";
    }
  });

  ["x1", "y1", "x2", "y2", "clip-polygon"].forEach((id) => on(id, "input", updateMarkers));
  on("show-guides", "change", updateMarkers);
  on("mode-select", "change", () => {
    syncFormVisibility(true);
    updateMarkers();
  });
  on("key-mode", "change", () => syncFormVisibility(false));

  // ------------------------------------------------------------------
  // LAYER COMPOSITOR (WEATHER + 3-STEP CYCLE + EVENT)
  // ------------------------------------------------------------------

  function stopWeatherTimer() {
    if (weatherTimer) {
      clearInterval(weatherTimer);
      weatherTimer = null;
    }
  }

  function applyWeatherLayer(fileName) {
    stopWeatherTimer();
    const cycleStatus = $("cycle-status");
    if (cycleStatus) cycleStatus.textContent = "";

    const weatherDiv = $("stage-weather");
    if (!weatherDiv) return;
    const sheet = outputSheets.find((s) => s.name === fileName);
    if (!sheet) {
      weatherDiv.style.backgroundImage = "none";
      weatherDiv.classList.add("hidden");
      return;
    }

    let wFrame = 0;
    const wTotal = Math.max(1, sheet.frames);
    weatherDiv.style.backgroundImage = `url("${sheet.url}?t=${Date.now()}")`;
    weatherDiv.style.backgroundSize = `${sheet.width}px ${FRAME_HEIGHT}px`;
    weatherDiv.style.backgroundPosition = "0px 0px";
    weatherDiv.classList.remove("hidden");

    if (wTotal > 1) {
      weatherTimer = setInterval(() => {
        wFrame = (wFrame + 1) % wTotal;
        weatherDiv.style.backgroundPosition = `${-(wFrame * FRAME_WIDTH)}px 0px`;
      }, FRAME_MS);
    }
  }

  function playWeatherCycle(baseName) {
    const startSheet = outputSheets.find((s) => s.name === `${baseName}_start.png`);
    const loopSheet = outputSheets.find((s) => s.name === `${baseName}_loop.png`);
    const stopSheet = outputSheets.find((s) => s.name === `${baseName}_stop.png`);

    if (!startSheet || !loopSheet || !stopSheet) {
      if ($("cycle-status")) {
        $("cycle-status").textContent = "Missing _start / _loop / _stop";
      }
      return;
    }

    stopWeatherTimer();
    const weatherDiv = $("stage-weather");
    const cycleStatus = $("cycle-status");
    if (!weatherDiv) return;

    const bust = Date.now();
    const stages = [
      { label: "1/3 START (onset)", sheet: startSheet, repeats: 1 },
      { label: "2/3 LOOP (active ×2)", sheet: loopSheet, repeats: 2 },
      { label: "3/3 STOP (fading)", sheet: stopSheet, repeats: 1 },
    ];

    let stageIdx = 0;
    let repeatCount = 0;
    let frameIdx = 0;

    function loadStage(idx) {
      const st = stages[idx];
      weatherDiv.style.backgroundImage = `url("${st.sheet.url}?t=${bust}")`;
      weatherDiv.style.backgroundSize = `${st.sheet.width}px ${FRAME_HEIGHT}px`;
      weatherDiv.style.backgroundPosition = "0px 0px";
      weatherDiv.classList.remove("hidden");
      if (cycleStatus) cycleStatus.textContent = st.label;
    }

    loadStage(0);

    weatherTimer = setInterval(() => {
      const st = stages[stageIdx];
      const total = Math.max(1, st.sheet.frames);
      frameIdx += 1;

      if (frameIdx >= total) {
        frameIdx = 0;
        repeatCount += 1;
        if (repeatCount >= st.repeats) {
          repeatCount = 0;
          stageIdx += 1;
          if (stageIdx >= stages.length) {
            stopWeatherTimer();
            if (cycleStatus) cycleStatus.textContent = "Cycle complete (Clear sky)";
            const sel = $("preview-weather-select");
            if (sel && sel.value) {
              setTimeout(() => applyWeatherLayer(sel.value), 900);
            }
            return;
          }
          loadStage(stageIdx);
          return;
        }
      }

      weatherDiv.style.backgroundPosition = `${-(frameIdx * FRAME_WIDTH)}px 0px`;
    }, FRAME_MS);
  }

  function updateCycleControls() {
    const selVal = $("preview-weather-select")?.value || "";
    const match = selVal.match(/^(.+)_(start|loop|stop)\.png$/);
    const baseName = match ? match[1] : "";
    const hasSet =
      Boolean(baseName) &&
      outputSheets.some((s) => s.name === `${baseName}_start.png`) &&
      outputSheets.some((s) => s.name === `${baseName}_loop.png`) &&
      outputSheets.some((s) => s.name === `${baseName}_stop.png`);

    toggleHidden("cycle-controls", !hasSet);
    const btn = $("btn-test-cycle");
    if (btn) {
      btn.dataset.baseName = baseName;
    }
  }

  on("preview-weather-select", "change", (ev) => {
    applyWeatherLayer(ev.target.value);
    updateCycleControls();
  });

  on("btn-test-cycle", "click", () => {
    const baseName = $("btn-test-cycle")?.dataset.baseName || "";
    if (baseName) {
      playWeatherCycle(baseName);
    }
  });

  function refreshComposerDropdowns(sheets) {
    outputSheets = sheets || [];

    const weatherSel = $("preview-weather-select");
    if (weatherSel) {
      const prevWeather = weatherSel.value;
      weatherSel.innerHTML = '<option value="">-- No weather (Clear) --</option>';
      outputSheets
        .filter((s) => s.frames > 1)
        .forEach((s) => {
          const opt = document.createElement("option");
          opt.value = s.name;
          opt.textContent = `${s.name} (${s.frames} frames)`;
          weatherSel.appendChild(opt);
        });
      if (outputSheets.some((s) => s.name === prevWeather && s.frames > 1)) {
        weatherSel.value = prevWeather;
      }
    }
    updateCycleControls();
  }

  function populateSpriteDropdown(selectEl, sprites, emptyText) {
    if (!selectEl) return;
    const prev = selectEl.value;
    selectEl.innerHTML = "";
    if (!sprites || sprites.length === 0) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = emptyText;
      selectEl.appendChild(opt);
      return;
    }
    sprites.forEach((name) => {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name;
      selectEl.appendChild(opt);
    });
    if (sprites.includes(prev)) {
      selectEl.value = prev;
    }
  }

  async function scanWorkspace() {
    try {
      const res = await fetch("/api/scan");
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Could not read workspace");

      const wsDisplay = $("workspace-path-display");
      if (wsDisplay && data.workspace_dir) {
        wsDisplay.textContent = data.workspace_dir;
      }

      const bgStatus = $("bg-status");
      const bgImg = $("stage-bg");

      if (data.bg_ready && data.bg_url) {
        const bustedUrl = data.bg_url + "?t=" + Date.now();
        if (bgStatus) {
          bgStatus.textContent = "bg_444x790.png (OK)";
          bgStatus.className = "ok";
        }
        if (bgImg) {
          bgImg.src = bustedUrl;
          bgImg.classList.remove("hidden");
        }
      } else {
        if (bgStatus) {
          bgStatus.textContent = "No bg.* in workspace/ (showing transparency grid)";
          bgStatus.className = "warn";
        }
        if (bgImg) bgImg.classList.add("hidden");
      }

      populateSpriteDropdown(
        $("sprite-select"),
        data.sprites,
        "-- Drop a sprite image into workspace/ and press F5 --"
      );

      refreshComposerDropdowns(data.output_sheets || []);
    } catch (err) {
      if ($("status-banner")) {
        $("status-banner").textContent = "Scan error: " + err.message;
        $("status-banner").className = "status-banner err";
      }
    }
  }

  function startPreview(outputUrl, frames, sheetWidth) {
    if (animTimer) clearInterval(animTimer);
    totalFrames = Math.max(1, frames);
    currentFrame = 0;

    const preview = $("stage-preview");
    if (!preview) return;
    preview.style.backgroundImage = `url("${outputUrl}?t=${Date.now()}")`;
    preview.style.backgroundSize = `${sheetWidth}px ${FRAME_HEIGHT}px`;
    preview.style.backgroundPosition = "0px 0px";
    preview.classList.remove("hidden");

    isPlaying = totalFrames > 1;
    if ($("btn-play-pause")) {
      $("btn-play-pause").disabled = totalFrames <= 1;
      $("btn-play-pause").textContent = "Pause";
    }
    if ($("player-info")) {
      $("player-info").textContent =
        totalFrames === 1
          ? `Static layer (${sheetWidth}×${FRAME_HEIGHT} RGBA)`
          : `Playing ${totalFrames} frames (${sheetWidth}×${FRAME_HEIGHT} RGBA)`;
    }

    if (totalFrames > 1) {
      animTimer = setInterval(() => {
        if (!isPlaying) return;
        currentFrame = (currentFrame + 1) % totalFrames;
        preview.style.backgroundPosition = `${-(currentFrame * FRAME_WIDTH)}px 0px`;
      }, FRAME_MS);
    }
  }

  on("btn-play-pause", "click", () => {
    isPlaying = !isPlaying;
    if ($("btn-play-pause")) {
      $("btn-play-pause").textContent = isPlaying ? "Pause" : "Play";
    }
  });

  on("btn-clear-preview", "click", () => {
    if (animTimer) clearInterval(animTimer);
    animTimer = null;
    isPlaying = false;
    const preview = $("stage-preview");
    if (preview) {
      preview.style.backgroundImage = "none";
      preview.classList.add("hidden");
    }
    if ($("btn-play-pause")) {
      $("btn-play-pause").disabled = true;
      $("btn-play-pause").textContent = "Pause";
    }
    if ($("player-info")) {
      $("player-info").textContent = "Event cleared";
    }
  });

  function extractGeneratedNames(filesField) {
    if (!filesField) return [];
    if (Array.isArray(filesField)) {
      return filesField
        .map((f) => (typeof f === "string" ? f : f.file_name || f.name || ""))
        .filter(Boolean);
    }
    if (typeof filesField === "object") {
      return Object.values(filesField)
        .map((f) => (typeof f === "string" ? f : f.file_name || f.name || ""))
        .filter(Boolean);
    }
    return [];
  }

  on("btn-generate", "click", async () => {
    const mode = $("mode-select").value;
    const sprite = $("sprite-select").value;
    const target = $("target-name").value.trim();

    if (!target) {
      $("status-banner").textContent = "Enter a filename in Step 4.";
      $("status-banner").className = "status-banner err";
      return;
    }
    if (!sprite) {
      $("status-banner").textContent = "Select a source image in Step 1 first.";
      $("status-banner").className = "status-banner err";
      return;
    }

    const payload = {
      mode,
      sprite,
      target,
      key_mode: $("key-mode").value,
      tolerance: Number($("tolerance").value) || 28,
      x1: Number($("x1").value) || 0,
      y1: Number($("y1").value) || 0,
      x2: Number($("x2").value) || 0,
      y2: Number($("y2").value) || 0,
      start_scale: Number($("start-scale").value) || 1.0,
      end_scale: Number($("end-scale").value) || 1.0,
      base_width: Number($("base-width").value) || 80,
      frames: Math.max(1, Number($("frames").value) || 16),
      source_frames: Math.max(1, Number($("source-frames").value) || 1),
      soft_glow: Boolean($("soft-glow")?.checked),
      rotate_along: Boolean($("rotate-along")?.checked),
      clip_polygon: ($("clip-polygon")?.value || "").trim(),
    };

    $("btn-generate").disabled = true;
    $("status-banner").textContent = "Rendering RGBA sprite sheet...";
    $("status-banner").className = "status-banner warn";

    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Generation failed");

      await scanWorkspace();

      if (data.is_sequence_set) {
        const names =
          extractGeneratedNames(data.files).join(", ") ||
          `${target}_start.png, ${target}_loop.png, ${target}_stop.png`;
        $("status-banner").textContent = `Done! Created 3 files in output/: ${names}`;
        $("status-banner").className = "status-banner ok";

        const loopName = `${target}_loop.png`;
        $("preview-weather-select").value = loopName;
        updateCycleControls();
        playWeatherCycle(target);
      } else {
        $("status-banner").textContent =
          `Done! Saved: ${data.output_path} (${data.frames} frames, ${data.width}×${data.height} px)`;
        $("status-banner").className = "status-banner ok";

        startPreview(data.output_url, data.frames, data.width);
      }
    } catch (err) {
      $("status-banner").textContent = "Error: " + err.message;
      $("status-banner").className = "status-banner err";
    } finally {
      $("btn-generate").disabled = false;
    }
  });

  on("btn-scan", "click", scanWorkspace);
  on("btn-open-output", "click", async () => {
    try {
      const res = await fetch("/api/open-output", { method: "POST" });
      const data = await res.json();
      if (!data.ok && $("status-banner")) {
        $("status-banner").textContent = data.error || "Could not open output folder.";
        $("status-banner").className = "status-banner warn";
      }
    } catch (err) {
      if ($("status-banner")) {
        $("status-banner").textContent = "Error opening output folder: " + err.message;
        $("status-banner").className = "status-banner err";
      }
    }
  });

  on("btn-copy-prompt", "click", async () => {
    const txt = $("ai-prompt-text")?.value || "";
    await navigator.clipboard.writeText(txt);
    const btn = $("btn-copy-prompt");
    if (btn) {
      btn.textContent = "Copied!";
      setTimeout(() => {
        btn.textContent = "Copy AI instruction";
      }, 1800);
    }
  });

  // ------------------------------------------------------------------
  // LIFECYCLE HEARTBEAT & SHUTDOWN (FOR --NOCONSOLE / BACKGROUND BINARIES)
  // ------------------------------------------------------------------

  function startHeartbeat() {
    pingTimer = setInterval(() => {
      fetch("/api/ping", { cache: "no-store" }).catch(() => {});
    }, PING_INTERVAL_MS);
  }

  on("btn-shutdown", "click", async () => {
    if (pingTimer) clearInterval(pingTimer);
    try {
      await fetch("/api/shutdown", { method: "POST" });
    } catch (_) {}
    if ($("status-banner")) {
      $("status-banner").textContent = "D.A.D.D.L.E. Studio stopped. You may close this tab.";
      $("status-banner").className = "status-banner warn";
    }
    window.close();
  });

  // Init
  syncFormVisibility(true);
  updateMarkers();
  scanWorkspace();
  startHeartbeat();
})();

```

==================================================
FILE: web/index.html
TYPE: Webb
==================================================

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>D.A.D.D.L.E. Studio · Web UI Edition v0.9</title>
  <link rel="stylesheet" href="/style.css" />
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <span class="badge">STUDIO v0.9</span>
      <h1>D.A.D.D.L.E. Studio</h1>
      <span class="sub">Unified Animation Engine &amp; 3-Layer Preview (444 × 790 RGBA)</span>
    </div>
    <nav class="tabs">
      <button class="tab-btn active" data-tab="studio">1. Studio &amp; Preview</button>
      <button class="tab-btn" data-tab="manual">2. Manual &amp; AI-Prompt</button>
      <button id="btn-shutdown" class="btn small secondary" type="button" title="Stop local Studio server">Quit Studio</button>
    </nav>
  </header>

  <!-- TAB 1: STUDIO & PREVIEW -->
  <main id="tab-studio" class="tab-panel active">
    <div class="studio-grid">
      <section class="stage-column">
        <div class="stage-header">
          <span class="pill">1:1 SCENE (444 × 790 px)</span>
          <span id="coord-readout" class="coord-readout">Click in image: X1,Y1 → X2,Y2</span>
        </div>

        <div id="stage-wrap" class="stage-wrap">
          <img id="stage-bg" class="stage-bg" alt="Background 444x790" />
          <div id="stage-weather" class="stage-weather hidden"></div>
          <div id="stage-preview" class="stage-preview hidden"></div>
          <svg id="stage-overlay" class="stage-overlay" viewBox="0 0 444 790" width="444" height="790">
            <polygon id="svg-clip" class="clip-poly" points="" />
            <line id="svg-line" class="path-line" x1="120" y1="520" x2="320" y2="520" />
            <circle id="svg-p1" class="pt-start" cx="120" cy="520" r="6" />
            <text id="svg-t1" class="pt-label" x="130" y="516">START</text>
            <circle id="svg-p2" class="pt-end" cx="320" cy="520" r="6" />
            <text id="svg-t2" class="pt-label" x="330" y="516">END</text>
          </svg>
        </div>

        <div class="player-bar">
          <button id="btn-play-pause" class="btn secondary" type="button" disabled>Pause</button>
          <button id="btn-clear-preview" class="btn secondary" type="button">Clear L3</button>
          <span id="player-info" class="player-info">No active L3 animation</span>
          <button id="btn-open-output" class="btn secondary" type="button">Open output/</button>
        </div>

        <div class="composer-box">
          <div class="composer-title">
            <span>LAYER COMPOSITOR (TEST BACKGROUND + WEATHER + EVENT SIMULTANEOUSLY)</span>
          </div>
          <label class="field">
            <span>L2 Weather (Select file in output/):</span>
            <select id="preview-weather-select">
              <option value="">-- No weather (Clear) --</option>
            </select>
          </label>
          <div id="cycle-controls" class="cycle-controls hidden">
            <button id="btn-test-cycle" class="btn small secondary" type="button">
              Test cycle: Start → Loop → Stop
            </button>
            <span id="cycle-status" class="cycle-status">Ready to test 3-step cycle</span>
          </div>
          <div class="layer-divider">
            <span>L1 Background (Day / Night / Season)</span>
            <span>→</span>
            <span class="tag-weather">L2 Weather</span>
            <span>→</span>
            <span class="tag-event">L3 Event</span>
          </div>
        </div>
      </section>

      <section class="controls-column">
        <div class="card">
          <div class="card-title">
            <span>STEP 1 · Workspace Files</span>
            <button id="btn-scan" class="btn small" type="button">Refresh (F5)</button>
          </div>
          <p class="hint">
            Drop <code>bg.png</code>/<code>bg.jpg</code> and your sprites into <code id="workspace-path-display">workspace/</code>.
          </p>
          <div class="status-row">
            <span>Background (L1):</span>
            <strong id="bg-status" class="warn">Checking...</strong>
          </div>
          <label class="field">
            <span>Select source image in workspace/ (weather tile, sprite, or sprite strip):</span>
            <select id="sprite-select">
              <option value="">-- No sprites found --</option>
            </select>
          </label>
        </div>

        <div class="card">
          <div class="card-title"><span>STEP 2 · Animation Method &amp; Keying</span></div>
          <div class="row-2">
            <label class="field">
              <span>Layer / animation type:</span>
              <select id="mode-select">
                <option value="path">1. Path / Sprite Strip (Train, bird, walking person)</option>
                <option value="pulse">2. Pulse / Point Effect (Sparks, shockwave, neon sign)</option>
                <option value="weather">3. Weather Loop (AI weather tile 9:16)</option>
              </select>
            </label>

            <label id="key-mode-wrap" class="field">
              <span>Background removal (Alpha):</span>
              <select id="key-mode">
                <option value="rgba">Already transparent PNG (RGBA)</option>
                <option value="corner_key">Solid corner color → Transparent</option>
                <option value="black_glow">Black glow → Transparent</option>
              </select>
            </label>
          </div>

          <div id="tolerance-wrap" class="row-2 hidden">
            <label class="field">
              <span>Color tolerance (corner-key):</span>
              <input id="tolerance" type="number" min="1" max="150" value="28" />
            </label>
            <div class="field justify-end">
              <span class="mini-note">Higher values remove more edge color around the subject.</span>
            </div>
          </div>

          <div id="weather-tile-hint" class="info-box hidden">
            Select a single <code>444×790</code> (9:16) weather tile on pure black (<code>#000000</code>) with clean black safety margins at the top and bottom. The studio automatically creates <code>&lt;name&gt;_start.png</code>, <code>&lt;name&gt;_loop.png</code>, and <code>&lt;name&gt;_stop.png</code>.
          </div>
        </div>

        <div id="motion-card" class="card">
          <div class="card-title">
            <span>STEP 3 · Coordinates, Scale &amp; Frames</span>
            <button id="btn-reset-click" class="btn small secondary" type="button">Reset clicks (1→2)</button>
          </div>

          <div id="coord-row" class="row-4">
            <label class="field"><span>X1 (Start)</span><input id="x1" type="number" value="120" /></label>
            <label class="field"><span>Y1 (Start)</span><input id="y1" type="number" value="520" /></label>
            <label id="x2-wrap" class="field"><span>X2 (End)</span><input id="x2" type="number" value="320" /></label>
            <label id="y2-wrap" class="field"><span>Y2 (End)</span><input id="y2" type="number" value="520" /></label>
          </div>

          <div class="row-4">
            <label id="scale1-wrap" class="field"><span>Start scale</span><input id="start-scale" type="number" step="0.05" value="1.0" /></label>
            <label id="scale2-wrap" class="field"><span>End scale</span><input id="end-scale" type="number" step="0.05" value="1.0" /></label>
            <label id="base-width-wrap" class="field"><span>Base width px</span><input id="base-width" type="number" min="4" max="444" value="80" /></label>
            <label id="frames-wrap" class="field"><span>Frames (N)</span><input id="frames" type="number" min="1" max="120" value="16" /></label>
          </div>

          <div id="sequence-wrap" class="row-2">
            <label class="field">
              <span>Frames in source image (1 = single image, 2+ = horizontal strip):</span>
              <input id="source-frames" type="number" min="1" max="32" value="1" />
            </label>
            <div class="field justify-end">
              <span id="sequence-hint" class="mini-note">1 = static object (train/car). &gt;1 = horizontal AI strip (walking figure/bird).</span>
            </div>
          </div>

          <div id="options-row" class="row-2 align-center">
            <label id="soft-glow-wrap" class="checkbox-field hidden">
              <input id="soft-glow" type="checkbox" />
              <span>Soft glow (55%–100% opacity instead of 0%)</span>
            </label>
            <label id="rotate-along-wrap" class="checkbox-field">
              <input id="rotate-along" type="checkbox" />
              <span>Rotate object along movement direction</span>
            </label>
            <label id="guides-wrap" class="checkbox-field">
              <input id="show-guides" type="checkbox" checked />
              <span>Show coordinate markers in scene</span>
            </label>
          </div>

          <label id="clip-wrap" class="field">
            <span>Optional clip-mask polygon (e.g. <code>170,505 250,505 250,580 170,580</code>):</span>
            <input id="clip-polygon" type="text" placeholder="Leave empty if the object should not be clipped behind an edge" />
          </label>
        </div>

        <div class="card highlight-card">
          <div class="card-title"><span>STEP 4 · Create Sprite Sheet</span></div>
          <div class="generate-row">
            <label class="field flex-1">
              <span>Base name / filename (without .png, e.g. <code>rain</code>, <code>snow</code>, <code>subway_train</code>):</span>
              <input id="target-name" type="text" value="rain" placeholder="e.g. rain" />
            </label>
            <button id="btn-generate" class="btn primary" type="button">CREATE LAYER</button>
          </div>
          <div id="status-banner" class="status-banner">Ready.</div>
        </div>
      </section>
    </div>
  </main>

  <!-- TAB 2: MANUAL & AI-PROMPT -->
  <main id="tab-manual" class="tab-panel">
    <div class="manual-box">
      <h2>Quick Guide: D.A.D.D.L.E. Studio (v0.9)</h2>
      <ol>
        <li><strong>Scene Backgrounds (L1 Day / Night / Ground Weather):</strong> Create complete static scene images (e.g., dry day, wet rainy day, snow-covered night) in the exact same perspective and save as <code>bg.png</code> in <code>workspace/</code>.</li>
        <li><strong>Weather Loop (L2):</strong> Select <code>3. Weather Loop (AI weather tile 9:16)</code> to generate the entire weather cycle (<code>_start.png</code>, <code>_loop.png</code>, <code>_stop.png</code>) from a single <code>444×790</code> tile on <code>#000000</code>.</li>
        <li><strong>Path / Sprite Strip (L3):</strong> Handles both static objects (<code>1</code> frame, e.g., train/drone) and animated sprite strips (<code>4–6</code> frames side by side, e.g., walking person or bird).</li>
        <li><strong>Pulse / Point Effect (L3):</strong> For centered in-place effects (sparks, shockwave, or pulsing light source).</li>
      </ol>

      <div class="prompt-header">
        <h3>Copy-Paste AI-Prompt (Steps you through everything with AI_MANUAL.md)</h3>
        <button id="btn-copy-prompt" class="btn primary small" type="button">Copy AI instruction</button>
      </div>
      <textarea id="ai-prompt-text" readonly rows="12">I want to create an animation or a new scene background for my program D.A.D.D.L.E. Studio (444x790 px).
I don't know anything about image coordinates or animations, so you should act as my technical assistant and guide me one small step at a time.

Do exactly this:
1. First ask me to upload the file AI_MANUAL.md (located in your D.A.D.D.L.E. Studio folder) and my background image bg_444x790.png.
2. Once I have uploaded them, ask me what I want to create and have me choose whether it is:
   - New scene background (day / night / rain-wet street / snow cover)
   - Method 1: Path / Sprite Strip (train, bird, walking person)
   - Method 2: Pulse / Point Effect (sparks, shockwave, neon sign)
   - Method 3: Weather Loop (9:16 weather tile on black that produces Start + Loop + Stop)
3. Then give me ONE clear image prompt at a time, and when I am done, give me the exact numbers to enter into D.A.D.D.L.E. Studio.</textarea>
    </div>
  </main>

  <script src="/app.js"></script>
</body>
</html>

```

==================================================
FILE: web/style.css
TYPE: Webb
==================================================

```css
* {
  box-sizing: border-box;
}

:root {
  --bg: #0b1120;
  --panel: #111827;
  --panel-alt: #162033;
  --border: #26334d;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --accent: #38bdf8;
  --accent-strong: #0284c7;
  --ok: #34d399;
  --warn: #fbbf24;
  --err: #f87171;
}

body {
  margin: 0;
  font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background: #080d1a;
  border-bottom: 1px solid var(--border);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand h1 {
  margin: 0;
  font-size: 18px;
  letter-spacing: 0.5px;
}

.badge {
  background: #1e293b;
  color: var(--accent);
  border: 1px solid var(--accent);
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
}

.sub {
  color: var(--muted);
  font-size: 13px;
}

.tabs {
  display: flex;
  gap: 8px;
}

.tab-btn {
  background: #1e293b;
  color: var(--muted);
  border: 1px solid var(--border);
  padding: 7px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
}

.tab-btn.active {
  background: var(--accent-strong);
  color: #fff;
  border-color: var(--accent);
}

.tab-panel {
  display: none;
  padding: 16px 20px;
}

.tab-panel.active {
  display: block;
}

.studio-grid {
  display: grid;
  grid-template-columns: 460px 1fr;
  gap: 20px;
  max-width: 1280px;
  margin: 0 auto;
}

.stage-column {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stage-header {
  width: 444px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
  font-size: 12px;
}

.pill {
  background: #1e293b;
  padding: 2px 8px;
  border-radius: 4px;
  color: var(--accent);
  font-weight: 600;
}

.coord-readout {
  color: var(--muted);
  font-family: Consolas, monospace;
}

/* Exact 444x790 stage with stacked layers (same order as D.A.D.D.L.E.) */
.stage-wrap {
  position: relative;
  width: 444px;
  height: 790px;
  border: 2px solid var(--border);
  border-radius: 4px;
  overflow: hidden;
  cursor: crosshair;
  background-color: #0f172a;
  background-image:
    linear-gradient(45deg, #162033 25%, transparent 25%),
    linear-gradient(-45deg, #162033 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, #162033 75%),
    linear-gradient(-45deg, transparent 75%, #162033 75%);
  background-size: 20px 20px;
  background-position: 0 0, 0 10px, 10px -10px, -10px 0;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
}

.stage-bg,
.stage-weather,
.stage-preview {
  position: absolute;
  left: 0;
  top: 0;
  width: 444px;
  height: 790px;
  background-color: transparent;
  background-repeat: no-repeat;
  pointer-events: none;
  user-select: none;
}

.stage-bg      { z-index: 1; }
.stage-weather { z-index: 2; }
.stage-preview { z-index: 3; }

.stage-overlay {
  position: absolute;
  left: 0;
  top: 0;
  z-index: 4;
  pointer-events: none;
}

.path-line {
  stroke: #38bdf8;
  stroke-width: 2;
  stroke-dasharray: 5, 4;
}

.clip-poly {
  fill: rgba(251, 191, 36, 0.14);
  stroke: #fbbf24;
  stroke-width: 1.5;
  stroke-dasharray: 4, 3;
}

.pt-start {
  fill: #10b981;
  stroke: #ffffff;
  stroke-width: 2;
}

.pt-end {
  fill: #ef4444;
  stroke: #ffffff;
  stroke-width: 2;
}

.pt-label {
  fill: #ffffff;
  font-size: 11px;
  font-weight: 700;
  font-family: Consolas, monospace;
  paint-order: stroke;
  stroke: #000000;
  stroke-width: 3px;
}

.player-bar {
  width: 444px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
}

.player-info {
  font-size: 12px;
  color: var(--muted);
  font-family: Consolas, monospace;
  text-align: center;
  flex: 1;
}

.composer-box {
  width: 444px;
  margin-top: 10px;
  padding: 10px 12px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
}

.composer-title {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.4px;
  color: var(--accent);
  margin-bottom: 8px;
}

.layer-divider {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
  padding-top: 7px;
  border-top: 1px dashed var(--border);
  font-size: 11px;
  color: var(--muted);
  font-family: Consolas, monospace;
}

.tag-weather { color: #38bdf8; font-weight: 700; }
.tag-event { color: #34d399; font-weight: 700; }

.controls-column {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px 16px;
}

.highlight-card {
  background: var(--panel-alt);
  border-color: var(--accent-strong);
}

.card-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  font-size: 14px;
  color: var(--accent);
  margin-bottom: 10px;
}

.hint {
  margin: 0 0 10px 0;
  font-size: 12.5px;
  color: var(--muted);
}

.info-box {
  padding: 8px 10px;
  margin-top: 6px;
  background: #0b1120;
  border-left: 3px solid var(--accent);
  border-radius: 4px;
  font-size: 12px;
  color: var(--text);
  line-height: 1.45;
}

.mini-note {
  font-size: 11.5px;
  color: var(--muted);
  line-height: 1.35;
}

.justify-end {
  justify-content: flex-end;
}

.status-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  margin-bottom: 8px;
  padding: 6px 10px;
  background: #0b1120;
  border-radius: 5px;
}

.ok { color: var(--ok); }
.warn { color: var(--warn); }
.err { color: var(--err); }

.row-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 10px;
}

.row-4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin-bottom: 10px;
}

.align-center {
  align-items: center;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 6px;
}

input[type="text"],
input[type="number"],
select,
textarea {
  background: #0b1120;
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 7px 9px;
  font-size: 13px;
  font-family: inherit;
}

input:focus,
select:focus,
textarea:focus {
  outline: none;
  border-color: var(--accent);
}

.checkbox-field {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--text);
  cursor: pointer;
}

.generate-row {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.flex-1 {
  flex: 1;
}

.btn {
  background: var(--accent-strong);
  color: #fff;
  border: none;
  border-radius: 6px;
  padding: 8px 14px;
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
}

.btn:hover:not(:disabled) {
  filter: brightness(1.12);
}

.btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.btn.secondary {
  background: #1e293b;
  border: 1px solid var(--border);
  color: var(--text);
}

.btn.small {
  padding: 5px 10px;
  font-size: 12px;
}

.btn.primary {
  padding: 10px 18px;
  font-size: 14px;
}

.status-banner {
  margin-top: 10px;
  padding: 8px 10px;
  border-radius: 5px;
  background: #0b1120;
  font-size: 12.5px;
  font-family: Consolas, monospace;
  color: var(--ok);
}

.hidden {
  display: none !important;
}

code {
  background: #0b1120;
  padding: 1px 5px;
  border-radius: 4px;
  color: #cbd5e1;
}

.manual-box {
  max-width: 820px;
  margin: 0 auto;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px 24px;
}

.manual-box ol {
  line-height: 1.7;
  color: var(--text);
}

.prompt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  margin-bottom: 8px;
}

.manual-box textarea {
  width: 100%;
  font-family: Consolas, monospace;
  line-height: 1.45;
  resize: vertical;
}

.cycle-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 8px;
}

.cycle-status {
  font-size: 11.5px;
  font-family: Consolas, monospace;
  color: var(--accent);
}

```

==================================================
FILE: workspace/bg.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: workspace/bg_444x790.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: workspace/magpies_strip.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: workspace/rain.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]

==================================================
FILE: workspace/snow.png
TYPE: Bild
==================================================

[BINARY - innehåll ej inkluderat]
