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
