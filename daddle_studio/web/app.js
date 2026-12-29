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
