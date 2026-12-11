// Cover-Druckbogen: setzt die gewählten Cover in Originalgröße auf A4-Seiten.
// Jedes Cover ist ein eigenes SVG mit Millimeter-Koordinaten: Bild,
// Schnittmarken und Kontrolllinie werden so exakt gedruckt (CSS-Kästen
// rundet Chromium im Druck auf 1/96 Zoll) und die Striche erscheinen auch,
// wenn im Druckdialog „Hintergrundgrafiken“ aus ist.
(function () {
  var STORAGE_KEY = "owlbox-cover-sheet";
  var SVG_NS = "http://www.w3.org/2000/svg";
  var MARGIN = 4;      // mm Rand um das Cover für die Schnittmarken
  var MARK_GAP = 1;    // mm Abstand der Marke von der Ecke
  var MARK_WIDTH = 0.2; // mm Strichstärke

  var stories = JSON.parse(document.getElementById("sheet-data").textContent);
  var byId = {};
  stories.forEach(function (s) { byId[String(s.id)] = s; });

  var sheet = document.getElementById("sheet");
  var grid = document.getElementById("sheet-grid");
  var widthInput = document.getElementById("sheet-width");
  var heightInput = document.getElementById("sheet-height");
  var copiesInput = document.getElementById("sheet-copies");
  var printButton = document.getElementById("sheet-print");
  var list = document.getElementById("sheet-list");
  var DEFAULT_W = parseFloat(sheet.dataset.defaultWidth);
  var DEFAULT_H = parseFloat(sheet.dataset.defaultHeight);

  // Ladezustand je Cover-URL: Promise<boolean> (true = Bild ladbar).
  var imageState = {};

  function clamp(value, min, max, fallback) {
    var n = parseFloat(value);
    if (!isFinite(n)) return fallback;
    return Math.min(max, Math.max(min, n));
  }

  function checkboxes() {
    return list ? Array.prototype.slice.call(list.querySelectorAll("input[type=checkbox]")) : [];
  }

  // Gespeicherte Maße gelten nur, solange sich das Standardmaß der Hülle
  // nicht geändert hat – sonst würde ein altes Maß das neue verdecken.
  function load() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
      if (saved.defaultWidth !== DEFAULT_W || saved.defaultHeight !== DEFAULT_H) return;
      if (saved.width) widthInput.value = saved.width;
      if (saved.height) heightInput.value = saved.height;
    } catch (e) { /* ohne gespeicherte Werte geht es auch */ }
  }

  function save(width, height) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        width: width, height: height, defaultWidth: DEFAULT_W, defaultHeight: DEFAULT_H,
      }));
    } catch (e) { /* privater Modus o. ä. */ }
  }

  function svgEl(name, attrs) {
    var el = document.createElementNS(SVG_NS, name);
    Object.keys(attrs).forEach(function (key) { el.setAttribute(key, attrs[key]); });
    return el;
  }

  function loadImage(url) {
    if (!imageState[url]) {
      imageState[url] = new Promise(function (resolve) {
        var probe = new Image();
        probe.onload = function () { resolve(true); };
        probe.onerror = function () { resolve(false); };
        probe.src = url;
      });
    }
    return imageState[url];
  }

  function titleBox(svg, story, width, height) {
    var fo = svgEl("foreignObject", { x: MARGIN, y: MARGIN, width: width, height: height });
    var text = document.createElement("div");
    text.className = "cover-sheet-text";
    text.textContent = story.title;
    fo.appendChild(text);
    svg.appendChild(fo);
  }

  // Ein Cover samt Schnittmarken als SVG; 1 Einheit = 1 mm.
  function buildCell(story, width, height) {
    var totalW = width + 2 * MARGIN;
    var totalH = height + 2 * MARGIN;
    var svg = svgEl("svg", {
      "class": "cover-sheet-cell",
      width: totalW + "mm",
      height: totalH + "mm",
      viewBox: "0 0 " + totalW + " " + totalH,
    });
    var label = svgEl("title", {});
    label.textContent = story.title;
    svg.appendChild(label);

    // Nur am Bildschirm sichtbarer Rahmen (per CSS im Druck ausgeblendet).
    svg.appendChild(svgEl("rect", {
      "class": "cover-sheet-frame", x: MARGIN, y: MARGIN, width: width, height: height,
      fill: "none", stroke: "#ccc", "stroke-width": 0.1,
    }));

    if (story.cover_url) {
      var image = svgEl("image", {
        x: MARGIN, y: MARGIN, width: width, height: height,
        preserveAspectRatio: "xMidYMid slice",
      });
      image.setAttribute("href", story.cover_url);
      svg.appendChild(image);
      loadImage(story.cover_url).then(function (ok) {
        if (ok) return;
        image.remove();
        titleBox(svg, story, width, height);
      });
    } else {
      titleBox(svg, story, width, height);
    }

    // Acht Striche in Verlängerung der Schnittkanten, außerhalb des Covers.
    var x0 = MARGIN, x1 = MARGIN + width, y0 = MARGIN, y1 = MARGIN + height;
    var near = MARK_GAP, far = MARGIN;
    var lines = [
      [x0 - far, y0, x0 - near, y0], [x0, y0 - far, x0, y0 - near],
      [x1 + near, y0, x1 + far, y0], [x1, y0 - far, x1, y0 - near],
      [x0 - far, y1, x0 - near, y1], [x0, y1 + near, x0, y1 + far],
      [x1 + near, y1, x1 + far, y1], [x1, y1 + near, x1, y1 + far],
    ];
    lines.forEach(function (l) {
      svg.appendChild(svgEl("line", {
        x1: l[0], y1: l[1], x2: l[2], y2: l[3], stroke: "#000", "stroke-width": MARK_WIDTH,
      }));
    });
    return svg;
  }

  function currentSize() {
    return {
      width: clamp(widthInput.value, 20, 120, DEFAULT_W),
      height: clamp(heightInput.value, 20, 120, DEFAULT_H),
      copies: Math.round(clamp(copiesInput.value, 1, 20, 1)),
    };
  }

  function render() {
    var size = currentSize();
    save(size.width, size.height);

    grid.textContent = "";
    var count = 0;
    checkboxes().forEach(function (box) {
      if (!box.checked) return;
      var story = byId[box.value];
      if (!story) return;
      for (var i = 0; i < size.copies; i++) {
        grid.appendChild(buildCell(story, size.width, size.height));
        count++;
      }
    });
    printButton.disabled = count === 0;
    if (count === 0) {
      var empty = document.createElement("p");
      empty.className = "hint";
      empty.textContent = "Keine Geschichte ausgewählt.";
      grid.appendChild(empty);
    }
  }

  // Nach dem Verlassen eines Feldes den tatsächlich verwendeten Wert
  // anzeigen (z. B. „5“ → „20“), damit Feld und Druck übereinstimmen.
  function normalizeFields() {
    var size = currentSize();
    widthInput.value = size.width;
    heightInput.value = size.height;
    copiesInput.value = size.copies;
    render();
  }

  function selectWhere(predicate) {
    checkboxes().forEach(function (box) { box.checked = predicate(box); });
    render();
  }

  load();
  [widthInput, heightInput, copiesInput].forEach(function (input) {
    input.addEventListener("input", render);
    input.addEventListener("change", normalizeFields);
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

  // Erst drucken, wenn alle Cover geladen sind (sonst bleiben Felder leer);
  // nach spätestens 10 s wird trotzdem gedruckt.
  printButton.addEventListener("click", function () {
    normalizeFields();
    var pending = Object.keys(imageState).map(function (url) { return imageState[url]; });
    var timeout = new Promise(function (resolve) { setTimeout(resolve, 10000); });
    printButton.disabled = true;
    Promise.race([Promise.all(pending), timeout]).then(function () {
      // Einen Frame warten, damit ersetzte Titel-Felder schon gezeichnet sind.
      requestAnimationFrame(function () {
        printButton.disabled = false;
        window.print();
      });
    });
  });

  // Vorauswahl per Link: /admin/druckbogen?ids=3,7
  var ids = new URLSearchParams(window.location.search).get("ids");
  if (ids) {
    var wanted = ids.split(",").map(function (v) { return v.trim(); });
    checkboxes().forEach(function (box) { box.checked = wanted.indexOf(box.value) !== -1; });
  }
  render();
})();
