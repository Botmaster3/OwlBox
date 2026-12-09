(function () {
  const npCover = document.getElementById("np-cover");
  const npCoverPlaceholder = document.getElementById("np-cover-placeholder");
  const npTitle = document.getElementById("np-title");
  const npTrack = document.getElementById("np-track");
  const npTimePos = document.getElementById("np-time-pos");
  const npTimeRemaining = document.getElementById("np-time-remaining");
  const npProgressRow = document.getElementById("np-progress-row");
  const npProgressBar = document.getElementById("np-progress-bar");
  const npProgressFill = document.getElementById("np-progress-fill");
  const npUpcoming = document.getElementById("np-upcoming");
  const npUpcomingList = document.getElementById("np-upcoming-list");
  const npQueue = document.getElementById("np-queue");
  const npQueueList = document.getElementById("np-queue-list");
  const npQueueClear = document.getElementById("np-queue-clear");
  let lastQueueKey = null;
  const npSleepTimerBadge = document.getElementById("np-sleep-timer-badge");
  const npSleepTimerRemaining = document.getElementById("np-sleep-timer-remaining");
  const npAutoSleepBadge = document.getElementById("np-auto-sleep-badge");
  const npBtnShuffle = document.getElementById("np-btn-shuffle");
  const npBtnPrev = document.getElementById("np-btn-prev");
  const npBtnToggle = document.getElementById("np-btn-toggle");
  const npBtnNext = document.getElementById("np-btn-next");
  const npBtnStop = document.getElementById("np-btn-stop");
  const npBtnGameMode = document.getElementById("np-btn-game-mode");
  const npRepeatToggle = document.getElementById("np-repeat-toggle");
  const npRepeatButtons = npRepeatToggle.querySelectorAll(".segmented-btn");
  const npVolumeInput = document.getElementById("np-volume");
  const npVolumeValue = document.getElementById("np-volume-value");
  const npBrightnessInput = document.getElementById("np-brightness");
  const npBrightnessValue = document.getElementById("np-brightness-value");
  const npNightModeSwitch = document.getElementById("np-night-mode");
  const npWifiBars = document.querySelectorAll("#np-wifi-bars .wifi-bar");
  const npWifiLabel = document.getElementById("np-wifi-label");
  const hotspotBanner = document.getElementById("hotspot-banner");
  const hotspotSsidEl = document.getElementById("hotspot-ssid");
  const hotspotPasswordEl = document.getElementById("hotspot-password");
  const hotspotUrlEl = document.getElementById("hotspot-url");
  const npVuBars = document.querySelectorAll("#np-vu-meter .vu-bar");
  let lastCoverUrl = null;
  let volumeSliderBeingDragged = false;
  let brightnessSliderBeingDragged = false;
  let vuTimer = null;
  let lastDuration = 0;
  let currentStory = null;

  // Decorative "is audio playing" animation, not a real audio-level analysis -
  // mpv doesn't expose one over the IPC socket we already talk to it through.
  function setVuPlaying(playing) {
    if (playing) {
      if (vuTimer) return;
      vuTimer = setInterval(() => {
        npVuBars.forEach((bar) => {
          bar.style.height = `${12 + Math.random() * 85}%`;
        });
      }, 130);
    } else if (vuTimer) {
      clearInterval(vuTimer);
      vuTimer = null;
      npVuBars.forEach((bar) => {
        bar.style.height = "12%";
      });
    }
  }

  async function postJson(url, body) {
    await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  }

  npBtnPrev.addEventListener("click", () => fetch("/api/control/prev", { method: "POST" }));
  npBtnToggle.addEventListener("click", () => fetch("/api/control/toggle", { method: "POST" }));
  npBtnNext.addEventListener("click", () => fetch("/api/control/next", { method: "POST" }));
  npBtnStop.addEventListener("click", () => fetch("/api/control/stop", { method: "POST" }));

  // Warteschlange: ein Listener für alle Zeilen-Buttons, weil die Liste bei
  // jeder Änderung neu aufgebaut wird.
  npQueueList.addEventListener("click", async (event) => {
    const btn = event.target.closest("button[data-queue-action]");
    if (!btn) return;
    const index = Number(btn.dataset.index);
    const storyId = Number(btn.dataset.storyId);
    const action = btn.dataset.queueAction;
    btn.disabled = true;
    if (action === "remove") {
      await fetch(`/api/queue/${index}?story_id=${storyId}`, { method: "DELETE" });
    } else {
      await fetch(`/api/queue/${index}/move`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ direction: action === "up" ? -1 : 1, story_id: storyId }),
      });
    }
    poll();
  });
  npQueueClear.addEventListener("click", async () => {
    await fetch("/api/queue", { method: "DELETE" });
    poll();
  });

  function applyQueue(queue) {
    const key = JSON.stringify(queue);
    if (key === lastQueueKey) return; // nur neu aufbauen, wenn sich etwas geändert hat
    lastQueueKey = key;
    npQueue.hidden = queue.length === 0;
    npQueueList.replaceChildren(
      ...queue.map((entry, pos) => {
        const li = document.createElement("li");
        const title = document.createElement("span");
        title.className = "np-queue-title";
        title.textContent = entry.title;
        li.append(title);
        const buttons = [
          ["up", "▲", "Nach oben", pos === 0],
          ["down", "▼", "Nach unten", pos === queue.length - 1],
          ["remove", "✕", "Aus der Warteschlange entfernen", false],
        ];
        for (const [action, label, hint, disabled] of buttons) {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "btn small secondary";
          b.textContent = label;
          b.title = hint;
          b.dataset.queueAction = action;
          b.dataset.index = entry.index;
          b.dataset.storyId = entry.id;
          b.disabled = disabled;
          li.append(b);
        }
        return li;
      })
    );
  }
  npBtnGameMode.addEventListener("click", () => fetch("/api/game-mode/toggle", { method: "POST" }));

  npBtnShuffle.addEventListener("click", () => {
    if (!currentStory) return;
    postJson(`/api/stories/${currentStory.id}/flags`, { shuffle: !currentStory.shuffle });
  });

  npRepeatButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!currentStory) return;
      postJson(`/api/stories/${currentStory.id}/flags`, { repeat: btn.dataset.mode });
    });
  });

  npProgressBar.addEventListener("click", (event) => {
    if (lastDuration <= 0) return;
    const rect = npProgressBar.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
    const seconds = ratio * lastDuration;
    // Reflect the new position immediately instead of waiting for the next poll tick.
    npProgressFill.style.width = `${ratio * 100}%`;
    npTimePos.textContent = formatTime(seconds);
    npTimeRemaining.textContent = `-${formatTime(lastDuration - seconds)}`;
    postJson("/api/control/seek", { seconds });
  });

  // Applied live while dragging, not just once on release: "input" fires on
  // every move, "change" only once the slider is let go. Posting on every
  // single "input" tick would fire dozens of requests per second while
  // dragging though, so those are throttled to ~10/s (still reads as
  // instant to a person, but doesn't hammer the hardware mixer/backlight
  // write on every pixel of movement) - "change" always posts the exact
  // final value regardless of the throttle, so letting go never gets
  // dropped by bad timing.
  let lastVolumePost = 0;
  npVolumeInput.addEventListener("input", () => {
    volumeSliderBeingDragged = true;
    npVolumeValue.textContent = npVolumeInput.value;
    const now = Date.now();
    if (now - lastVolumePost > 100) {
      lastVolumePost = now;
      postJson("/api/settings/volume", { current_volume: parseInt(npVolumeInput.value, 10) });
    }
  });
  npVolumeInput.addEventListener("change", async () => {
    await postJson("/api/settings/volume", { current_volume: parseInt(npVolumeInput.value, 10) });
    volumeSliderBeingDragged = false;
  });

  let lastBrightnessPost = 0;
  npBrightnessInput.addEventListener("input", () => {
    brightnessSliderBeingDragged = true;
    npBrightnessValue.textContent = npBrightnessInput.value;
    const now = Date.now();
    if (now - lastBrightnessPost > 100) {
      lastBrightnessPost = now;
      postJson("/api/settings/brightness", { brightness: parseInt(npBrightnessInput.value, 10) });
    }
  });
  npBrightnessInput.addEventListener("change", async () => {
    await postJson("/api/settings/brightness", { brightness: parseInt(npBrightnessInput.value, 10) });
    brightnessSliderBeingDragged = false;
  });

  npNightModeSwitch.addEventListener("change", () => {
    postJson("/api/settings/brightness", { night_mode_active: npNightModeSwitch.checked });
  });

  const FUNCTION_LABELS = {
    play: "Play",
    pause: "Pause",
    toggle_pause: "Play/Pause umschalten",
    next: "Weiter",
    previous: "Zurück",
    volume_up: "Lauter",
    volume_down: "Leiser",
    wifi_on: "WLAN an",
    wifi_off: "WLAN aus",
    shuffle_toggle: "Shuffle an/aus",
    repeat_folder_toggle: "Wiederholung Ordner an/aus",
    repeat_track_toggle: "Wiederholung Track an/aus",
    sleep_timer_15: "Einschlaf-Timer 15 Min",
    sleep_timer_30: "Einschlaf-Timer 30 Min",
    sleep_timer_45: "Einschlaf-Timer 45 Min",
    sleep_timer_60: "Einschlaf-Timer 60 Min",
    sleep_timer_cancel: "Einschlaf-Timer abbrechen",
    restart: "Pi neu starten",
    shutdown: "Pi herunterfahren",
  };

  // Traffic-light coloring: green from a solid connection, yellow once it's
  // getting weak, red when it's barely usable or there's no connection at all.
  function wifiSignalClass(enabled, signal) {
    if (!enabled || typeof signal !== "number") return "critical";
    if (signal >= 60) return "good";
    if (signal >= 30) return "warn";
    return "critical";
  }

  function applyWifi(wifi) {
    wifi = wifi || {};
    const cls = wifiSignalClass(wifi.enabled, wifi.signal);
    const activeBars =
      wifi.enabled && typeof wifi.signal === "number"
        ? Math.min(4, Math.max(0, Math.ceil((wifi.signal / 100) * 4)))
        : 0;
    npWifiBars.forEach((bar, index) => {
      bar.classList.remove("active", "good", "warn", "critical");
      if (index < activeBars) {
        bar.classList.add("active", cls);
      }
    });
    if (!wifi.enabled) {
      npWifiLabel.textContent = "Aus";
    } else if (typeof wifi.signal !== "number") {
      npWifiLabel.textContent = "Getrennt";
    } else {
      npWifiLabel.textContent = `${wifi.signal}%`;
    }
  }

  function applyHotspotBanner(wifi) {
    wifi = wifi || {};
    if (!wifi.hotspot_active) {
      hotspotBanner.hidden = true;
      return;
    }
    hotspotSsidEl.textContent = wifi.hotspot_ssid;
    hotspotPasswordEl.textContent = wifi.hotspot_password;
    const port = window.location.port ? `:${window.location.port}` : "";
    hotspotUrlEl.textContent = `http://${wifi.hotspot_ip}${port}/admin`;
    hotspotBanner.hidden = false;
  }

  function formatTime(seconds) {
    seconds = Math.max(0, Math.floor(seconds || 0));
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function applyState(state) {
    const story = state.story;
    const player = state.player || {};
    currentStory = story;

    // Shuffle/Repeat only make sense for a local track list, not a
    // livestream (no fixed playlist to shuffle or loop) or when nothing is
    // loaded at all (there'd be no story id to send the change to).
    npBtnStop.disabled = !story;

    const shuffleRepeatUsable = !!(story && !story.is_stream);
    npBtnShuffle.disabled = !shuffleRepeatUsable;
    npBtnShuffle.classList.toggle("active", shuffleRepeatUsable && story.shuffle);
    const activeRepeatMode = shuffleRepeatUsable ? story.repeat : "off";
    npRepeatButtons.forEach((btn) => {
      btn.disabled = !shuffleRepeatUsable;
      btn.classList.toggle("active", btn.dataset.mode === activeRepeatMode);
    });

    if (story) {
      npTitle.textContent = story.title;
    } else if (state.function_tag) {
      npTitle.textContent = `Funktions-Chip: ${FUNCTION_LABELS[state.function_tag] || state.function_tag}`;
    } else if (state.unknown_tag) {
      npTitle.textContent = "Unbekannter Chip aufgelegt";
    } else {
      npTitle.textContent = "Kein Chip aufgelegt";
    }

    if (story && story.is_stream) {
      npTrack.textContent = "🔴 Livestream";
      npTrack.hidden = false;
    } else if (story && story.track_title) {
      npTrack.textContent = story.track_title;
      npTrack.hidden = false;
    } else {
      npTrack.hidden = true;
    }
    npProgressRow.hidden = !!(story && story.is_stream);

    const coverUrl = story && story.cover_url ? story.cover_url : null;
    if (coverUrl !== lastCoverUrl) {
      lastCoverUrl = coverUrl;
      if (coverUrl) {
        npCover.src = coverUrl;
        npCover.hidden = false;
        npCoverPlaceholder.hidden = true;
      } else {
        npCover.hidden = true;
        npCoverPlaceholder.hidden = false;
      }
    }

    const timePos = player.time_pos || 0;
    const duration = player.duration || 0;
    lastDuration = duration;
    npTimePos.textContent = formatTime(timePos);
    npTimeRemaining.textContent = `-${formatTime(duration - timePos)}`;
    npProgressFill.style.width = duration > 0 ? `${Math.min(100, (timePos / duration) * 100)}%` : "0%";
    applyWifi(state.wifi);
    applyHotspotBanner(state.wifi);
    setVuPlaying(!!player.playing);
    // Shows the action the button performs, not the current state - a
    // pause icon while playing (clicking it pauses), a play icon
    // otherwise. ⏯️ (the combined play/pause glyph the button used to
    // show unconditionally) has spotty font support and doesn't say which
    // way it's about to switch, unlike swapping between the two here.
    npBtnToggle.textContent = player.playing ? "⏸️ Pause" : "▶️ Play";

    const gameModeActive = !!(state.game_mode && state.game_mode.active);
    npBtnGameMode.textContent = gameModeActive ? "🎮 Spiele-Menü schließen" : "🎮 Spiele-Menü öffnen";
    npBtnGameMode.classList.toggle("active", gameModeActive);

    if (!volumeSliderBeingDragged) {
      npVolumeInput.value = player.volume || 0;
      npVolumeValue.textContent = player.volume || 0;
    }

    const settings = state.settings || {};
    if (!brightnessSliderBeingDragged && typeof settings.brightness === "number") {
      npBrightnessInput.min = settings.min_brightness;
      npBrightnessInput.max = settings.max_brightness;
      npBrightnessInput.value = settings.brightness;
      npBrightnessValue.textContent = settings.brightness;
    }
    // Also flipped by the brightness-encoder's push switch directly on the
    // device (see docs/hardware.md) - keeps the web UI in sync with that.
    npNightModeSwitch.checked = !!settings.night_mode_active;

    const trackList = (story && story.tracks) || [];
    if (trackList.length === 0) {
      npUpcoming.hidden = true;
    } else {
      npUpcoming.hidden = false;
      npUpcomingList.innerHTML = trackList
        .map((title, index) => `<li class="${index === story.current_track_index ? "current" : ""}">${title}</li>`)
        .join("");
    }

    applyQueue(state.queue || []);

    const sleepTimer = state.sleep_timer || {};
    if (sleepTimer.active) {
      npSleepTimerBadge.hidden = false;
      npSleepTimerRemaining.textContent = formatTime(sleepTimer.remaining_seconds);
    } else {
      npSleepTimerBadge.hidden = true;
    }

    const autoSleep = state.auto_sleep || {};
    npAutoSleepBadge.hidden = !autoSleep.active;
  }

  async function poll() {
    try {
      const res = await fetch("/api/state");
      if (res.ok) applyState(await res.json());
    } catch (err) {
      // network hiccup, just try again next tick
    } finally {
      setTimeout(poll, 1000);
    }
  }

  poll();
})();
