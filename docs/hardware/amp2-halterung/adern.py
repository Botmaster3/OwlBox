# Aufruf: python adern.py <ausgabe.json> <ordner mit den Bauteil-STLs aus exp.scad>
# Erzeugt einzelne Adern (Mittellinien) für die 3D-Ansicht und misst die Abstände.
# Koordinaten wie im Gehäusemodell: X quer (+ = Display-Seite), Y hoch, Z nach vorne.
import json, math, sys, glob, os
import numpy as np

OUT = sys.argv[1]           # Ausgabe-JSON
STL = sys.argv[2]           # Ordner mit den Bauteil-STLs (für die Abstandsmessung)

COL = {"rot": "#d63a2f", "schwarz": "#2a2a2a", "orange": "#ee8a1c", "gelb": "#e8c31a",
       "grün": "#2f9a4c", "blau": "#2f6fd1", "violett": "#8a4fc4", "weiß": "#f4f4f0",
       "grau": "#8d9290"}
D_SIG, D_PWR, D_LSP = 1.3, 1.5, 2.2

# ---- Stecker 2x20 am Amp2: Pin n -> Austrittspunkt der Ader (Ader verlässt den Stecker nach +X)
H = 9.7   # Wannenstecker oben auf dem Nano HAT Hacker: Stecker und Amp2 stehen 8,9 + 0,8 mm höher

def pin(n):
    i = (n - 1) // 2
    z = -45.13 + 2.54 * i
    # Amp2 hochkant, GPIO-Kante unten: die GERADE Reihe liegt wie auf jedem HAT am Platinenrand, also UNTEN,
    # die ungerade Reihe oben (geprüft von pinnible-peter; vorher waren die Reihen hier vertauscht).
    y = (-31.08 if n % 2 else -33.62) + H
    return np.array([34.28 + 2.0, y, z])   # +2: Amp2 sitzt laut 2. Anprobe 2 mm weiter außen (amp_luft)

def V(*p): return np.array(p, float)

def frames(c):
    """Normalen/Binormalen entlang einer Mittellinie (parallel transportiert)."""
    t = []
    for k in range(len(c)):
        a = c[max(k - 1, 0)]; b = c[min(k + 1, len(c) - 1)]
        d = b - a; t.append(d / np.linalg.norm(d))
    ref = np.array([0, 1, 0.0]) if abs(t[0][1]) < 0.9 else np.array([1, 0, 0.0])
    n = np.cross(t[0], ref); n /= np.linalg.norm(n)
    N = [n]
    for k in range(1, len(c)):
        n = N[-1] - np.dot(N[-1], t[k]) * t[k]
        if np.linalg.norm(n) < 1e-6:
            n = np.cross(t[k], ref)
        n /= np.linalg.norm(n); N.append(n)
    B = [np.cross(t[k], N[k]) for k in range(len(c))]
    return N, B

def offsets(n, d):
    cols = math.ceil(n / 2)
    return [((k // 2 - (cols - 1) / 2) * d, ((k % 2) - 0.5) * d if n > 1 else 0) for k in range(n)]

def smooth(p, it=3):
    p = [np.array(x, float) for x in p]
    for _ in range(it):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1]); p = q
    return p

def bundle(center, wires, d, start_out=8.0, end_in=None):
    """wires: Liste von (start, end, ...); Ader: Start -> raus aus dem Stecker -> Bündel -> Ende."""
    c = [V(*x) for x in center]
    N, B = frames(c)
    offs = offsets(len(wires), d)
    res = []
    for (s, e, approach), (a, b) in zip(wires, offs):
        pts = [s, s + V(start_out * 0.5, 0, 0), s + V(start_out, 0, 0)] if start_out else [s]
        pts += [c[k] + a * N[k] + b * B[k] for k in range(len(c))]
        if approach is not None: pts.append(approach)
        pts.append(e)
        res.append(smooth(pts))
    return res

wires = []   # {group, label, color, d, pts, pin}
def add(group, label, color, d, pts, pinno=None, kind="wire", width=None):
    w = {"group": group, "label": label, "color": COL.get(color, color), "colorName": color, "d": d,
         "pts": [[round(float(v), 2) for v in p] for p in pts], "kind": kind}
    if pinno: w["pin"] = pinno
    if width: w["width"] = width
    wires.append(w)

# ---- RC522: Stecker unten am Leser (Pins in einer Reihe, x = -8,58 + 2,54*idx, Unterkante y = 40, z = -27,5)
rc = [("SDA", 24, "weiß", 0), ("SCK", 23, "gelb", 1), ("MOSI", 19, "grün", 2), ("MISO", 21, "blau", 3),
      ("GND", 25, "schwarz", 5), ("RST", 37, "violett", 6), ("3.3V", 1, "orange", 7)]
center = [(46, -25 + H, -21), (49, -14, -20), (48, 24, -19), (24, 37, -19), (2, 36.5, -23)]
ws = [(pin(p), V(-8.58 + 2.54 * k, 40, -27.5), V(-8.58 + 2.54 * k, 37.5, -27.5)) for (_, p, _, k) in rc]
for (lab, p, col, k), pts in zip(rc, bundle(center, ws, D_SIG)):
    add("rfid", f"RC522 {lab}", col, D_SIG, pts, p)

# ---- Taster und KY-040 (gemeinsam nach vorne, dann aufgeteilt)
ky = [("CLK", 28, "gelb", -2), ("DT", 13, "grün", -1), ("SW", 15, "blau", 0), ("+", 17, "orange", 1), ("GND", 39, "schwarz", 2)]
tw = [("Weiter Signal", 29, "rot", V(33.2, -42.5, 40.2)), ("Weiter GND", 30, "schwarz", V(39.5, -40, 40.2))]
# Beide Taster-GND enden an Pin 30; im echten Kabelbaum über Spleiß S2 (siehe Lötplan), hier vereinfacht direkt.
tz = [("Zurück Signal", 31, "rot", V(-40.8, -42.5, 40.2)), ("Zurück GND", 30, "schwarz", V(-34.5, -40, 40.2))]
trunk = [(46, -38 + H, -12), (48, -45, -5), (47, -50, 4), (46, -50, 30), (40, -50, 37)]
c = [V(*x) for x in trunk]; N, B = frames(c)
order = [("tw", x) for x in tw] + [("ky", x) for x in ky] + [("tz", x) for x in tz]
offs = offsets(len(order), D_SIG)
def branch(pts_trunk, extra, end, approach):
    return smooth(pts_trunk + [V(*q) for q in extra] + ([approach] if approach is not None else []) + [end])
for (kind, item), (a, b) in zip(order, offs):
    p = item[1]
    st = [pin(p), pin(p) + V(4, 0, 0), pin(p) + V(8, 0, 0)] + [c[k] + a * N[k] + b * B[k] for k in range(len(c))]
    if kind == "tw":
        e = item[3]; pts = branch(st, [(37 + a * 0.6, -45, 38.5)], e, e - V(0, 0, 3))
        add("taster", f"Taster „Weiter“ {item[0].split()[1]}", item[2], D_SIG, pts, p)
    elif kind == "ky":
        k = item[3]; e = V(2.54 * k, 1, 49.6)
        pts = branch(st, [(14 + a, -50, 41), (13 + a, -30, 44), (12 + a * 0.8, -10, 45.5), (9 + a * 0.8, 4, 48)], e, V(2.54 * k, 3, 49.6))
        add("ky040", f"KY-040 {item[0]}", item[2], D_SIG, pts, p)
    else:
        e = item[3]; pts = branch(st, [(14 + a, -50, 41), (-20, -50 + b, 40 + a * 0.5), (-36, -46 + b, 38)], e, e - V(0, 0, 3))
        add("taster", f"Taster „Zurück“ {item[0].split()[1]}", item[2], D_SIG, pts, p)

# ---- Display-Strom (2-pol. Stecker an der Display-Rückseite)
dsp = [("5 V", 4, "rot", V(72, 12.7, -20)), ("GND", 20, "schwarz", V(72, 15.2, -20))]
for (lab, p, col, e), pts in zip(dsp, bundle([(46, -37 + H, -32), (56, -32, -29), (66, 6, -22)], [(pin(p), e, e - V(3, 0, 0)) for (_, p, _, e) in dsp], D_PWR)):
    add("display", f"Display {lab}", col, D_PWR, pts, p)

# ---- Lautsprecher: Schraubklemmen oben am Amp2 (Eingang oben, y 22), Lautsprecher-Anschlüsse unten am Korb
def lsp(side, poles, path, x0):
    for (pol, col, z), dx in zip(poles, (-3.5, 3.5)):
        s = V(27.78, 20.09 + H, z)
        e = V(x0 + dx, -6, 57.5)
        pts = smooth([s, s + V(0, 5, 0)] + [V(*q) + V(0, 0, (z - poles[0][2]) * 0.0) for q in path] + [e - V(0, 0, 3), e])
        add("lautsprecher", f"Lautsprecher {side} {pol}", col, D_LSP, pts)
lsp("rechts", [("+", "rot", 1.5), ("−", "schwarz", -3.6)], [(36, 26 + H, 4), (44, 12 + H, 14), (41, -9, 24), (39.5, -9, 50)], 37)
lsp("links", [("+", "rot", -8.6), ("−", "schwarz", -13.7)], [(20, 29 + H, -9), (0, 28 + H, -6), (-20, 19, 12), (-30, -9, 24), (-35, -9, 50)], -37)
# Adern eines Lautsprecherpaars nebeneinander legen (kleiner Versatz in x)
for w in wires:
    if w["group"] == "lautsprecher" and w["label"].endswith("−"):
        w["pts"] = [[p[0] + (2.3 if 4 < i < len(w["pts"]) - 4 else 0), p[1], p[2]] for i, p in enumerate(w["pts"])]

# ---- Netzteil: runde 2-adrige Leitung von der Einbaubuchse zum Winkelstecker
add("netz", "Netzteil-Kabel (2-adrig, rund)", "schwarz", 4.5,
    smooth([V(52.4, -42.4, -45), V(58, -36, -44), V(62, -20, -42), V(63, 8, -38), V(57.8, 28.1 + H, -31.5), V(50.8, 28.1 + H, -31.5)]))

# ---- DSI-Flachbandkabel (22-pol., ca. 12 mm breit)
add("dsi", "DSI-Flachbandkabel", "#d9d0b8", 0.4,
    smooth([V(-53, -35.5, -3.5), V(-62, -30, -3.5), V(-63, -6, 14), V(-50, -4, 19), V(58, -4, 19), V(68, -2, -6), V(71.6, 0, -18)]),
    kind="ribbon", width=12)

# ---------------- Längen
for w in wires:
    p = np.array(w["pts"]); w["len"] = round(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) / 10, 1)

# ---------------- Abstände messen (Stichproben, Rasterhash)
import trimesh
NAMES = {"pi_9a9a96": "Wannenstecker", "mittelteil": "Gehäusewand", "frontplatte": "Frontplatte", "rueckwand": "Rückwand", "display": "Display",
         "lsp_magnet": "Lautsprecher-Magnet", "lsp_membran": "Lautsprecher-Korb", "lsp_rahmen": "Lautsprecher-Rahmen",
         "rfid_platine": "RC522", "rfid_stecker": "RC522-Stecker", "ky_platine": "KY-040", "ky_metall": "KY-040",
         "mx_koerper": "Taster", "schlitten": "Schlitten", "stuetze": "Amp2-Stütze", "huelsen": "Distanzhülsen",
         "netzbuchse": "Netzteilbuchse", "winkelstecker": "Winkelstecker", "pi_1d1f22": "Amp2",
         "pi_d6d9dc": "Kühlrippen", "pi_26282b": "Lüfter", "pi_b87333": "Heatpipes", "pi_c8ccd0": "USB/LAN",
         "pi_1d1d1f": "Alu-Platte", "pi_1f7a3e": "Pi-Platine", "pi_0e0e0e": "DuPont-Stecker", "pi_141414": "Buchse auf dem Pi",
         "pi_101010": "Nano HAT Hacker"}
cell = 4.0
grid = {}
for n, label in NAMES.items():
    f = os.path.join(STL, n + ".stl")
    if not os.path.exists(f): continue
    m = trimesh.load(f, force="mesh")
    pts, _ = trimesh.sample.sample_surface(m, max(4000, int(m.area / 4)))
    pts = np.vstack([pts, m.vertices])
    for q in pts:
        grid.setdefault(tuple((q // cell).astype(int)), []).append((q, label))
def nearest(p, r=12):
    best = (1e9, None); k = (p // cell).astype(int); s = int(math.ceil(r / cell))
    for dx in range(-s, s + 1):
        for dy in range(-s, s + 1):
            for dz in range(-s, s + 1):
                for q, lab in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                    d = float(np.linalg.norm(q - p))
                    if d < best[0]: best = (d, lab)
    return best
def resample(pts, step=1.0):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a); b = np.array(b); n = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * t / n for t in range(n)]
    out.append(np.array(pts[-1])); return out
groups = {}
for w in wires:
    pts = resample(w["pts"]); L = len(pts)
    best = (1e9, None, None)
    for i, p in enumerate(pts):
        if i < 10 or i > L - 10: continue     # Anschlussenden ausnehmen
        d, lab = nearest(p)
        d -= (w["d"] / 2 if w["kind"] == "wire" else 0.2)
        if d < best[0]: best = (d, lab, p)
    w["clear"] = None if best[1] is None else {"mm": round(best[0], 1), "to": best[1], "at": [round(float(v), 1) for v in best[2]]}
    g = groups.setdefault(w["group"], best)
    if best[0] < g[0]: groups[w["group"]] = best
# Bündel gegeneinander
def gpts(g):
    return [(p, w["d"] / 2) for w in wires if w["group"] == g for p in resample(w["pts"])[25:-8]]
pairs = []
G = sorted({w["group"] for w in wires})
for i, a in enumerate(G):
    pa = gpts(a)
    for b in G[i + 1:]:
        pb = gpts(b)
        A = np.array([p for p, _ in pa]); Bp = np.array([p for p, _ in pb])
        dmin = 1e9
        for k in range(0, len(A), 400):
            dd = np.linalg.norm(A[k:k + 400, None, :] - Bp[None, :, :], axis=2).min()
            dmin = min(dmin, dd)
        pairs.append({"a": a, "b": b, "mm": round(float(dmin) - 1.5, 1)})
summary = {g: {"mm": round(v[0], 1), "to": v[1]} for g, v in groups.items()}
json.dump({"wires": wires, "summary": summary, "pairs": sorted(pairs, key=lambda x: x["mm"])[:8]}, open(OUT, "w"))
for g, v in summary.items(): print(f"{g:14s} engste Stelle {v['mm']:5.1f} mm zu {v['to']}")
print("Bündel untereinander:", [(p["a"], p["b"], p["mm"]) for p in sorted(pairs, key=lambda x: x["mm"])[:6]])
for w in wires: print(f"  {w['label']:32s} {w['len']:5.1f} cm  frei {w['clear']['mm'] if w['clear'] else '-'} mm zu {w['clear']['to'] if w['clear'] else ''}")
