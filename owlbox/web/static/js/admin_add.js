(function () {
  const AUDIO_EXTENSIONS = [".mp3", ".m4a", ".mp4", ".ogg", ".oga", ".flac", ".wav", ".opus", ".wma", ".aac"];
  const IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];

  const createForm = document.getElementById("create-form");
  const createError = document.getElementById("create-error");
  const titleInput = document.getElementById("title");
  const coverField = document.getElementById("cover-field");
  const coverInput = document.getElementById("cover");
  const coverAutoHint = document.getElementById("cover-auto-hint");
  const filesField = document.getElementById("files-field");
  const folderField = document.getElementById("folder-field");
  const streamField = document.getElementById("stream-field");
  const playlistField = document.getElementById("playlist-field");
  const playlistSelectedField = document.getElementById("playlist-selected-field");
  const audioFilesInput = document.getElementById("audio_files");
  const audioFolderInput = document.getElementById("audio_folder");
  const streamUrlInput = document.getElementById("stream_url");
  const folderSummary = document.getElementById("folder-summary");
  const folderHint = document.getElementById("folder-hint");
  const streamHint = document.getElementById("stream-hint");
  const playlistHint = document.getElementById("playlist-hint");
  const playlistSearch = document.getElementById("playlist-search");
  const playlistAvailable = document.getElementById("playlist-available");
  const playlistSelectedList = document.getElementById("playlist-selected");
  const playlistSelectedCount = document.getElementById("playlist-selected-count");
  const toggleButtons = document.querySelectorAll("#source-toggle .segmented-btn");

  let mode = "files";
  let folderAudioFiles = [];
  let folderCoverFile = null;
  let cdFolders = []; // [{name, files:[File], cover:File|null}] – mehrere CDs nacheinander
  const cdList = document.getElementById("cd-list");
  const addCdBtn = document.getElementById("add-cd-btn");
  const naturalCompare = (a, b) => a.localeCompare(b, "de", { numeric: true, sensitivity: "base" });
  let allTracks = null; // null = not fetched yet
  let selectedTracks = [];

  function formatDuration(seconds) {
    if (!seconds) return "";
    seconds = Math.floor(seconds);
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return ` (${m}:${String(s).padStart(2, "0")})`;
  }

  async function loadAllTracks() {
    if (allTracks !== null) return;
    playlistAvailable.innerHTML = '<p class="hint">Lädt…</p>';
    try {
      const res = await fetch("/api/tracks");
      allTracks = res.ok ? await res.json() : [];
    } catch (err) {
      allTracks = [];
    }
    renderAvailableTracks();
  }

  function renderAvailableTracks() {
    const query = playlistSearch.value.trim().toLowerCase();
    const selectedIds = new Set(selectedTracks.map((t) => t.id));
    const candidates = (allTracks || []).filter((t) => {
      if (selectedIds.has(t.id)) return false;
      if (!query) return true;
      return t.title.toLowerCase().includes(query) || t.story_title.toLowerCase().includes(query);
    });

    playlistAvailable.innerHTML = "";
    if (candidates.length === 0) {
      playlistAvailable.innerHTML = `<p class="hint" style="padding:8px 12px;">${
        allTracks && allTracks.length === 0 ? "Noch keine Titel in der Bibliothek." : "Keine Treffer."
      }</p>`;
      return;
    }
    for (const track of candidates) {
      const row = document.createElement("div");
      row.className = "playlist-track-row";
      row.innerHTML = `
        <div class="playlist-track-info">
          <div class="playlist-track-title">${track.title}${formatDuration(track.duration)}</div>
          <div class="playlist-track-story">${track.story_title}</div>
        </div>
        <button type="button" class="btn secondary small">+ Hinzufügen</button>
      `;
      row.querySelector("button").addEventListener("click", () => {
        selectedTracks.push(track);
        renderAvailableTracks();
        renderSelectedTracks();
      });
      playlistAvailable.appendChild(row);
    }
  }

  function renderSelectedTracks() {
    playlistSelectedCount.textContent = selectedTracks.length;
    playlistSelectedList.innerHTML = "";
    selectedTracks.forEach((track, index) => {
      const li = document.createElement("li");
      li.className = "playlist-track-row";
      li.innerHTML = `
        <span class="track-order">
          <button type="button" data-action="up" ${index === 0 ? "disabled" : ""}>▲</button>
          <button type="button" data-action="down" ${index === selectedTracks.length - 1 ? "disabled" : ""}>▼</button>
        </span>
        <div class="playlist-track-info">
          <div class="playlist-track-title">${index + 1}. ${track.title}${formatDuration(track.duration)}</div>
          <div class="playlist-track-story">${track.story_title}</div>
        </div>
        <button type="button" class="btn secondary small" data-action="remove">Entfernen</button>
      `;
      li.querySelector('[data-action="up"]').addEventListener("click", () => {
        [selectedTracks[index - 1], selectedTracks[index]] = [selectedTracks[index], selectedTracks[index - 1]];
        renderSelectedTracks();
      });
      li.querySelector('[data-action="down"]').addEventListener("click", () => {
        [selectedTracks[index + 1], selectedTracks[index]] = [selectedTracks[index], selectedTracks[index + 1]];
        renderSelectedTracks();
      });
      li.querySelector('[data-action="remove"]').addEventListener("click", () => {
        selectedTracks.splice(index, 1);
        renderSelectedTracks();
        renderAvailableTracks();
      });
      playlistSelectedList.appendChild(li);
    });
  }

  playlistSearch.addEventListener("input", renderAvailableTracks);

  function showToast(message, isError) {
    let toast = document.getElementById("toast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "toast";
      toast.className = "toast";
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.toggle("error", !!isError);
    toast.classList.add("show");
    clearTimeout(toast._hideTimeout);
    toast._hideTimeout = setTimeout(() => toast.classList.remove("show"), 2500);
  }

  function extOf(filename) {
    const idx = filename.lastIndexOf(".");
    return idx === -1 ? "" : filename.slice(idx).toLowerCase();
  }

  function setMode(newMode) {
    mode = newMode;
    toggleButtons.forEach((btn) => btn.classList.toggle("active", btn.dataset.mode === mode));
    filesField.hidden = mode !== "files";
    folderField.hidden = mode !== "folder";
    streamField.hidden = mode !== "stream";
    playlistField.hidden = mode !== "playlist";
    playlistSelectedField.hidden = mode !== "playlist";
    coverField.hidden = mode === "playlist";
    folderHint.hidden = mode !== "folder";
    streamHint.hidden = mode !== "stream";
    playlistHint.hidden = mode !== "playlist";
    audioFilesInput.required = mode === "files";
    if (mode === "playlist") loadAllTracks();
  }

  toggleButtons.forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
  });

  function rebuildFolderSelection() {
    folderAudioFiles = cdFolders.flatMap((cd) => cd.files);
    const firstCover = cdFolders.map((cd) => cd.cover).find((c) => c) || null;
    folderCoverFile = firstCover;
    const total = folderAudioFiles.length;
    folderSummary.textContent = total
      ? `${total} Audiodatei(en) aus ${cdFolders.length} Ordner(n)` + (folderCoverFile ? `, Cover: ${folderCoverFile.name}` : "")
      : "";
    if (folderCoverFile) {
      coverAutoHint.hidden = false;
      coverAutoHint.textContent = `Automatisch erkannt: ${folderCoverFile.name} (manuelle Auswahl oben überschreibt das)`;
    } else {
      coverAutoHint.hidden = true;
    }
    cdList.hidden = cdFolders.length === 0;
    addCdBtn.hidden = cdFolders.length === 0;
    cdList.innerHTML = "";
    cdFolders.forEach((cd, index) => {
      // Unterordner innerhalb dieses Ordners (z. B. CD1, CD2) gleich mit anzeigen
      const subs = [...new Set(cd.files.map((f) => f.webkitRelativePath.split("/").slice(1, -1).join("/")).filter(Boolean))];
      const li = document.createElement("li");
      li.className = "playlist-track-row";
      li.innerHTML = `
        <span class="track-order">
          <button type="button" data-action="up" ${index === 0 ? "disabled" : ""}>▲</button>
          <button type="button" data-action="down" ${index === cdFolders.length - 1 ? "disabled" : ""}>▼</button>
        </span>
        <div class="playlist-track-info">
          <div class="playlist-track-title"></div>
          <div class="playlist-track-story"></div>
        </div>
        <button type="button" class="btn secondary small" data-action="remove">Entfernen</button>`;
      li.querySelector(".playlist-track-title").textContent = `${index + 1}. ${cd.name} – ${cd.files.length} Datei(en)`;
      li.querySelector(".playlist-track-story").textContent = subs.length > 1 ? `enthält ${subs.join(", ")} (in dieser Reihenfolge)` : "";
      li.querySelector('[data-action="up"]').addEventListener("click", () => {
        [cdFolders[index - 1], cdFolders[index]] = [cdFolders[index], cdFolders[index - 1]];
        rebuildFolderSelection();
      });
      li.querySelector('[data-action="down"]').addEventListener("click", () => {
        [cdFolders[index + 1], cdFolders[index]] = [cdFolders[index], cdFolders[index + 1]];
        rebuildFolderSelection();
      });
      li.querySelector('[data-action="remove"]').addEventListener("click", () => {
        cdFolders.splice(index, 1);
        rebuildFolderSelection();
      });
      cdList.appendChild(li);
    });
  }

  addCdBtn.addEventListener("click", () => audioFolderInput.click());

  audioFolderInput.addEventListener("change", () => {
    const allFiles = Array.from(audioFolderInput.files);
    audioFolderInput.value = ""; // derselbe Ordner darf erneut gewählt werden
    if (allFiles.length === 0) return;

    allFiles.sort((a, b) => naturalCompare(a.webkitRelativePath, b.webkitRelativePath));
    const files = allFiles.filter((f) => AUDIO_EXTENSIONS.includes(extOf(f.name)));
    const images = allFiles.filter((f) => IMAGE_EXTENSIONS.includes(extOf(f.name)));
    const cover = images.find((f) => /^(cover|folder|art)\./i.test(f.name)) || images[0] || null;
    const name = allFiles[0].webkitRelativePath.split("/")[0] || `CD ${cdFolders.length + 1}`;
    if (files.length === 0) {
      showToast(`Im Ordner „${name}“ sind keine unterstützten Audiodateien.`, true);
      return;
    }
    if (cdFolders.some((cd) => cd.name === name && cd.files.length === files.length)) {
      showToast(`„${name}“ ist schon in der Liste.`, true);
      return;
    }
    cdFolders.push({ name, files, cover });
    if (!titleInput.value.trim()) {
      // "Hörspiel CD1" -> "Hörspiel"
      titleInput.value = name.replace(/[\s_-]*(cd|disc|teil)\s*\d+\s*$/i, "").trim() || name;
    }
    rebuildFolderSelection();
  });

  async function submitPlaylist() {
    if (selectedTracks.length === 0) {
      createError.textContent = "Bitte mindestens einen Titel zur Playlist hinzufügen.";
      return false;
    }
    const submitBtn = createForm.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    try {
      const res = await fetch("/api/stories/from-tracks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: titleInput.value,
          track_ids: selectedTracks.map((t) => t.id),
          cover_story_id: selectedTracks[0].story_id,
        }),
      });
      const body = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(body.error || `HTTP ${res.status}`);
      }
      showToast(`"${body.title}" wurde als Playlist angelegt.`);
      setTimeout(() => {
        window.location.href = "/admin/library";
      }, 900);
    } catch (err) {
      createError.textContent = err.message;
      showToast(err.message, true);
      submitBtn.disabled = false;
    }
    return true;
  }

  createForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    createError.textContent = "";

    if (mode === "playlist") {
      await submitPlaylist();
      return;
    }

    const manualCover = coverInput.files[0];
    const formData = new FormData();
    formData.append("title", titleInput.value);

    if (mode === "folder") {
      if (folderAudioFiles.length === 0) {
        createError.textContent = "Der ausgewählte Ordner enthält keine unterstützten Audiodateien.";
        return;
      }
      for (const f of folderAudioFiles) {
        // relativer Pfad mitschicken (z. B. "Hörspiel/CD2/01.mp3"): der Server macht daraus
        // eindeutige Dateinamen, damit gleich benannte Titel verschiedener CDs sich nicht überschreiben
        formData.append("audio_files", f, f.webkitRelativePath || f.name);
      }
      const cover = manualCover || folderCoverFile;
      if (cover) formData.append("cover", cover, cover.name);
    } else if (mode === "stream") {
      const url = streamUrlInput.value.trim();
      if (!url.startsWith("http://") && !url.startsWith("https://")) {
        createError.textContent = "Bitte eine gültige URL eingeben (http:// oder https://).";
        return;
      }
      formData.append("stream_url", url);
      if (manualCover) formData.append("cover", manualCover, manualCover.name);
    } else {
      if (audioFilesInput.files.length === 0) {
        createError.textContent = "Bitte mindestens eine Audiodatei auswählen.";
        return;
      }
      for (const f of audioFilesInput.files) {
        formData.append("audio_files", f, f.name);
      }
      if (manualCover) formData.append("cover", manualCover, manualCover.name);
    }

    const submitBtn = createForm.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    try {
      const res = await fetch("/api/stories", { method: "POST", body: formData });
      const body = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(body.error || `HTTP ${res.status}`);
      }
      showToast(`"${body.title}" wurde hinzugefügt.`);
      setTimeout(() => {
        window.location.href = "/admin/library";
      }, 900);
    } catch (err) {
      createError.textContent = err.message;
      showToast(err.message, true);
      submitBtn.disabled = false;
    }
  });

  setMode("files");
})();
