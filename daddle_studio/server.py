# server.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. Studio — Lokal HTTP-server (127.0.0.1) v0.8

Kräver endast Pythons standardbibliotek + core/-modulerna.
Binder strikt till 127.0.0.1 på en ledig lokal port och öppnar webbläsaren.
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
import struct
import subprocess
import sys
import threading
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
        print(f"[Studio] {format % args}")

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
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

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
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/generate":
            self._handle_generate()
            return

        if path == "/api/open-output":
            self._handle_open_output()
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
                subprocess.Popen(["xdg-open", out_dir])
            self._send_json(200, {"ok": True})
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})


def main():
    os.makedirs(PathCore.get_workspace_path(), exist_ok=True)
    os.makedirs(PathCore.get_output_path(), exist_ok=True)
    os.makedirs(PathCore.get_web_path(), exist_ok=True)

    server = ThreadingHTTPServer(("127.0.0.1", 0), StudioHandler)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    print("====================================================")
    print(" D.A.D.D.L.E. Studio (Local Web UI v0.8)")
    print(f" URL:       {url}")
    print(f" Workspace: {PathCore.get_workspace_path()}")
    print(f" Output:    {PathCore.get_output_path()}")
    print(" Tryck Ctrl+C i detta fönster för att avsluta.")
    print("====================================================")

    threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[Studio] Avslutar...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
