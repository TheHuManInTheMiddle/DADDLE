# D.A.D.D.L.E. â€” Architecture & Operations Manual (v1.0.0)

**D.A.D.D.L.E.** (*Drag And Drop Detect Launch Event*)

*D.A.D.D.L.E. reads. AI thinks. D.A.D.D.L.E. moves.*

This document is the single source of truth for how `daddle_app` is structured, how assets are discovered and validated, and how the rendering and file-lifecycle engines operate.

---

## 1. Directory Structure

```text
daddle_app/
â”œâ”€â”€ main.py                      Entry point + single-instance TCP lock (127.0.0.1:47291)
â”œâ”€â”€ gui_frame.py                 Borderless CTk window (444x815), 64-bit Win32 TRACE docking
â”œâ”€â”€ gui.py                       3-layer PIL compositor + tk.Canvas renderer, timers & DnD
â”œâ”€â”€ daddle_manual.md             This manual
â”œâ”€â”€ config/
â”‚   â””â”€â”€ daddle_config.json         Local configuration ("hemisphere": "north" | "south")
â”œâ”€â”€ core/
â”‚   â”œâ”€â”€ crashsite.py             File classification, teleportation & lifecycle cleanup
â”‚   â”œâ”€â”€ path_core.py             Centralized, traversal-safe path resolution
â”‚   â””â”€â”€ scene_catalog.py         Season, day/night, weather-set & random-event discovery
â””â”€â”€ assets/
    â”œâ”€â”€ bg_placeholder.png       Fallback scene (444x790) when a season folder is empty
    â”œâ”€â”€ bg/
    â”‚   â”œâ”€â”€ winter/              day, day_weather, night, night_weather (.png/.jpg)
    â”‚   â”œâ”€â”€ spring/              day, day_weather, night, night_weather (.png/.jpg)
    â”‚   â”œâ”€â”€ summer/              day, day_weather, night, night_weather (.png/.jpg)
    â”‚   â””â”€â”€ autumn/              day, day_weather, night, night_weather (.png/.jpg)
    â”œâ”€â”€ weather/                 3-stage weather sets: <name>_{start,loop,stop}.png
    â””â”€â”€ random/                  One-shot ambient/event sprite sheets: <name>.png
```

---

## 2. Core Functional Behavior

1. **Single-Instance Enforcement (`main.py`):**
   - Binds `127.0.0.1:47291` on startup. If another instance is already running, it sends a `RAISE` signal to bring the existing window to the foreground and exits immediately.
2. **File Teleportation & Lifecycle (`core/crashsite.py`):**
   - Dropped files are validated against `BLOCKED_EXT` (archives, executables, scripts) and directories. Rejected items are never moved.
   - Valid files are moved to `Desktop/crashsite/crater/`, recorded in `dd_state.json` with an interaction timestamp, and written to `last_drop.json` for downstream GameBridge plugins.
   - Automatic cleanup runs at startup and hourly: `crater` â†’ `wreckage` after `30` days, `wreckage` â†’ OS Recycle Bin/Trash after `7` additional days.
3. **Win32 TRACE Docking (`gui_frame.py`):**
   - Window dimensions are `444 Ã— 815 px` (`444 Ã— 790 px` presentation canvas + `25 px` bottom bar).
   - When `TRACE` is enabled on Windows, D.A.D.D.L.E. snaps to the right edge of the `G.A.M.E. B.R.I.D.G.E.` window using 64-bit-safe `ctypes` Win32/DWM bindings.
   - No audio is ever played.

---

## 3. 3-Layer Visual Architecture (`tk.Canvas` + PIL Compositor)

To avoid HTML layout reflows, flicker, and `z-index` limitations, the presentation surface is a native `tk.Canvas` (`444 Ã— 790 px`) backed by an in-memory PIL RGBA compositor running at `80 ms` per frame (`12.5 fps`):

```text
tk.Canvas (444 x 790) â€” Drag & Drop target (tkinterdnd2)
â””â”€â”€ PIL Alpha Composite (100% flicker-free PhotoImage swap in RAM)
    â”œâ”€â”€ L1 Background  assets/bg/<season>/{day, day_weather, night, night_weather}
    â”œâ”€â”€ L2 Weather     assets/weather/<name>_{start,loop,stop}.png (3-stage cycle)
    â””â”€â”€ L3 Event       assets/random/<name>.png (shared calm event channel)
```

### Layer Lifecycle Rules
- **L1 Background (`scene_catalog.py`):**
  - **Season:** Determined from the local system date and `"hemisphere"` (`"north"` or `"south"`) in `config/daddle_config.json` (auto-created with `"north"` if missing).
  - **Day / Night:** Checked every minute (`18:00â€“05:59` = `night`, `06:00â€“17:59` = `day`).
  - **Fallback Chain:** `<time>_weather` (when weather is active) â†’ `<time>` â†’ opposite time of day â†’ `assets/bg_placeholder.png` â†’ `assets/bg.png`.
- **L2 Weather (`gui.py`):**
  - Evaluated at most once every **3 hours** (`WEATHER_MIN_INTERVAL_MS`).
  - Sets containing `"snow"` in their base name are restricted strictly to `"winter"`.
  - **Weather Entry Sequence:** Switch L1 background to `<day|night>_weather` â†’ wait **10 seconds** â†’ play `<name>_start.png` once â†’ loop `<name>_loop.png` seamlessly.
  - **Weather Exit Sequence:** Play `<name>_stop.png` once â†’ clear L2 â†’ wait **15 seconds** â†’ restore L1 background to `<day|night>`.
- **L3 Shared Event Channel (`assets/random/`):**
  - Triggered periodically by timer or with low probability (`25%`) when a valid file is dropped, keeping the cityscape calm and unobtrusive.
  - Any `.png` sprite sheet placed in `assets/random/` is discovered automatically with zero code changes.

---

## 4. Strict Asset Contracts (D.A.D.D.L.E. Studio Output)

All overlays are generated by **D.A.D.D.L.E. Studio** as horizontal single-file RGBA PNG strips:

- **Format:** 8-bit RGBA PNG (`mode="RGBA"`).
- **L1 Backgrounds:** `444 Ã— 790 px` (automatically resized if needed, though exact `444 Ã— 790 px` is recommended).
- **L2 Weather & L3 Event Sprite Sheets:**
  - Width **must** be an exact multiple of `444 px` (`444 Ã— N`, where `N >= 1`).
  - Height **must** be exactly `790 px`.
  - Files failing dimension validation (`h != 790` or `w % 444 != 0`) are rejected with a console warning rather than silently padded.

---

## 5. Scene Coordinate Reference (Cyberpunk Stockholm, `444 Ã— 790 px`)

| Zone | Coordinates (`x`, `y`) | Description | Suitable For |
| :--- | :--- | :--- | :--- |
| **Crater Center** | `x: 213, y: 515` (radius ~`85 px`) | Sinkhole opening down to the metro tracks. | Energy pulses, effects |
| **Subway Tracks** | `x: 175â€“245, y: 510â€“575` | Track bed beneath the concrete beam. | Passing subway trains, sparks |
| **Street & Sidewalk** | `(x: 110, y: 785)` â†’ `(x: 440, y: 560)` | Asphalt road and walkway in front of crater. | Pedestrians, drones, vehicles |
| **Left Crater Edge** | `x: 115â€“155, y: 495â€“545` | Grass and concrete edge by the fence. | Peeking characters |
| **Neon Sign (High-rise)** | `x: 78â€“103, y: 95â€“275` | Vertical neon sign on the left building. | Neon flicker, night glow |
| **City Hall & Water** | `x: 0â€“444, y: 0â€“185` | RiddarfjÃ¤rden and horizon. | Weather overlays, birds, boats |

