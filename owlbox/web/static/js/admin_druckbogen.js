// Cover-Druckbogen: setzt die gewählten Cover in Originalgröße (mm) auf
// A4-Seiten. Gedruckt wird über den Browser (window.print), die Größen
// stecken als CSS-Millimeter in den Variablen --cover-w / --cover-h.
(function () {
  var STORAGE_KEY = "owlbox-cover-sheet";
  var stories = JSON.parse(document.getElementById("sheet-data").textContent);
  var byId = {};
  stories.forEach(function (s) { byId[String(s.id)] = s; });

  var sheet = document.getElementById("sheet");
  var grid = document.getElementById("sheet-grid");
  var widthInput = document.getElementById("sheet-width");
  var heightInput = document.getElementById("sheet-height");
  var copiesInput = document.getElementById("sheet-copies");
  var list = document.getElementById("sheet-list");
  var DEFAULT_W = parseFloat(sheet.dataset.defaultWidth);
  var DEFAULT_H = parseFloat(sheet.dataset.defaultHeight);

  function clamp(value, min, max, fallback) {
    var n = parseFloat(value);
    if (!isFinite(n)) return fallback;
    return Math.min(max, Math.max(min, n));
  }

  function checkboxes() {
    return list ? Array.prototype.slice.call(list.querySelectorAll("input[type=checkbox]")) : [];
  }

  function load() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
      if (saved.width) widthInput.value = saved.width;
      if (saved.height) heightInput.value = saved.height;
    } catch (e) { /* ohne gespeicherte Werte geht es auch */ }
  }

  function save(width, height) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ width: width, height: height }));
    } catch (e) { /* privater Modus o. ä. */ }
  }

  // Acht kurze Striche je Cover, außerhalb der Schnittkante.
  function addCropMarks(cell) {
    ["tl-h", "tl-v", "tr-h", "tr-v", "bl-h", "bl-v", "br-h", "br-v"].forEach(function (pos) {
      var mark = document.createElement("span");
      mark.className = "crop-mark " + pos;
      cell.appendChild(mark);
    });
  }

  function buildCell(story) {
    var cell = document.createElement("div");
    cell.className = "cover-sheet-cell";
    if (story.cover_url) {
      var img = document.createElement("img");
      img.src = story.cover_url;
      img.alt = story.title;
      // Fehlt die Datei, steht der Titel statt eines Bruchbild-Symbols auf dem Bogen.
      img.addEventListener("error", function () {
        var text = document.createElement("div");
        text.className = "cover-sheet-text";
        text.textContent = story.title;
        img.replaceWith(text);
      });
      cell.appendChild(img);
    } else {
      var text = document.createElement("div");
      text.className = "cover-sheet-text";
      text.textContent = story.title;
      cell.appendChild(text);
    }
    addCropMarks(cell);
    return cell;
  }

  function render() {
    var width = clamp(widthInput.value, 20, 120, DEFAULT_W);
    var height = clamp(heightInput.value, 20, 120, DEFAULT_H);
    var copies = Math.round(clamp(copiesInput.value, 1, 20, 1));
    save(width, height);
    sheet.style.setProperty("--cover-w", width + "mm");
    sheet.style.setProperty("--cover-h", height + "mm");

    grid.textContent = "";
    var count = 0;
    checkboxes().forEach(function (box) {
      if (!box.checked) return;
      var story = byId[box.value];
      if (!story) return;
      for (var i = 0; i < copies; i++) {
        grid.appendChild(buildCell(story));
        count++;
      }
    });
    document.getElementById("sheet-print").disabled = count === 0;
    if (count === 0) {
      var empty = document.createElement("p");
      empty.className = "hint";
      empty.textContent = "Keine Geschichte ausgewählt.";
      grid.appendChild(empty);
    }
  }

  function selectWhere(predicate) {
    checkboxes().forEach(function (box) { box.checked = predicate(box); });
    render();
  }

  load();
  [widthInput, heightInput, copiesInput].forEach(function (input) {
    input.addEventListener("input", render);
  });
  if (list) list.addEventListener("change", render);
  document.getElementById("sheet-select-all").addEventListener("click", function () {
    selectWhere(function () { return true; });
  });
  document.getElementById("sheet-select-chip").addEventListener("click", function () {
    selectWhere(function (box) { return box.dataset.chip === "true"; });
  });
  document.getElementById("sheet-select-none").addEventListener("click", function () {
    selectWhere(function () { return false; });
  });
  document.getElementById("sheet-reset").addEventListener("click", function () {
    widthInput.value = DEFAULT_W;
    heightInput.value = DEFAULT_H;
    copiesInput.value = 1;
    render();
  });
  // Erst drucken, wenn alle Cover geladen sind (sonst bleiben Felder leer).
  document.getElementById("sheet-print").addEventListener("click", function () {
    var pending = Array.prototype.slice.call(grid.querySelectorAll("img")).filter(function (img) {
      return !img.complete;
    }).map(function (img) {
      return new Promise(function (resolve) {
        img.addEventListener("load", resolve);
        img.addEventListener("error", resolve);
      });
    });
    if (!pending.length) { window.print(); return; }
    var timeout = new Promise(function (resolve) { setTimeout(resolve, 10000); });
    Promise.race([Promise.all(pending), timeout]).then(function () { window.print(); });
  });

  // Vorauswahl per Link aus der Bibliothek: /admin/druckbogen?ids=3,7
  var ids = new URLSearchParams(window.location.search).get("ids");
  if (ids) {
    var wanted = ids.split(",").map(function (v) { return v.trim(); });
    checkboxes().forEach(function (box) { box.checked = wanted.indexOf(box.value) !== -1; });
  }
  render();
})();
