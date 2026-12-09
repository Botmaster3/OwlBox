// OwlBox – Anschauungsmodell (maßstäblich, soweit die Maße bekannt sind)
// Pi 5 + GeeekPi Low-Profile Plus Kühler + Nano-HAT-Hacker-Winkeladapter + Amp2 hochkant
//
// Koordinaten (mm): X entlang der Pi-Längskante (0 = Ende ohne USB/LAN),
// Y quer (0 = Pi-Kante auf der GPIO-Seite, Pi liegt bei Y < 0, Amp2 bei Y > 0),
// Z hoch (0 = Oberseite Pi-Platine).
//
// Quellen der Maße: Pi 5 / HAT-Norm (Platine 85x56, Löcher 58x49, Header-Mitte
// 3,5 mm vom Rand); Kühler laut Herstellerfoto (Lüfter 50x50x11, Lamellen
// 54x50x23,5, 49 mm ab Unterseite Kupferblock laut Herstellerzeichnung -> Lamellen-Unterkante ca. 16 mm über der Platine);
// Stecker nach Norm (Raster 2,54, Buchse 8,5 hoch, Stifte 6 mm).
// Geschätzt: Lage des Kühlers in X/Y, Bauteile auf dem Amp2.

show_amp = true;          // Amp2 + Halterung + Stecker zeigen
show_cooler = true;
cut_x = -1;               // >= 0: nur eine 1 mm dünne Scheibe bei dieser X-Position zeigen (Schnitt)
nur = "";                 // nur Teile dieser Farbe ausgeben (für den Export je Farbe, z. B. für Bilder)

$fn = 28;
p = 2.54;
hx = 8.37;                // X von Pin 1/2 (Mitte)
row_even = -2.23;         // Y der Reihe mit Pin 2,4,6 … (am Rand)
row_odd = -4.77;          // Y der Reihe mit Pin 1,3,5 …
fin_bottom = 16;          // Unterkante Lamellen über der Pi-Platine (Herstellerzeichnung: 49 mm ab Kühlerboden, gesamt 60 mm ab Alu-Platte)

module P(c) {
    if (nur != "" && nur != c) { }
    else if (cut_x >= 0) intersection() { color(c) children(); color(c) translate([cut_x - 0.5, -300, -300]) cube([1, 600, 600]); }
    else color(c) children();
}
module box(o, s) translate(o) cube(s);

// ---------- Pi 5 ----------
P("#1d1d1f") box([-1, -57, -8.6], [87, 58, 7]);                       // Alu-Unterteil (GeeekPi)
P("#1f7a3e") box([0, -56, -1.6], [85, 56, 1.6]);                      // Platine
P("#c8ccd0") box([65, -54, 0], [21, 17, 13.5]);                       // LAN
P("#c8ccd0") for (y = [-35, -17]) box([69, y, 0], [18, 14.5, 16]);    // USB
P("#2b6bd6") for (y = [-35, -17]) box([86.5, y + 2, 2], [0.5, 10, 12]);
// ---------- GeeekPi-Kit: Befestigung (Lieferumfang laut Herstellerbild) ----------
// Wärmeleitpad für die Platine (42 x 53 x 2) zwischen Alu-Unterteil und Pi
P("#9cc6ee") box([8, -54.5, -1.65], [53, 42, 0.05]);
// 2 Wärmeleitpads auf SoC (17 x 17 x 1,5) und RAM (15 x 12 x 2)
P("#f2a7c3") box([20, -38, 1], [17, 17, 1.5]);
P("#f2a7c3") box([21, -21, 1], [15, 12, 2]);
// 4 gedruckte Abstandshalter Ø 6 / 2,8 x 7 (statt der GeeekPi-Kupfersäulen), M2,5 von unten durch
P("#ece3c8") for (x = [3.5, 61.5], y = [-3.5, -52.5]) translate([x, y, 0]) difference() {
    cylinder(d = 6, h = 7, $fn = 32);
    translate([0, 0, -1]) cylinder(d = 2.8, h = 9, $fn = 16);
}
// Stahlbügel A (GPIO-Seite, gekröpft um die Stiftleiste) und B (gegenüber), 0,7 mm
buegel_d = 0.7;
P("#a9adb1") difference() {
    union() {
        // A: Laschen an den Säulen, dazwischen nach innen versetzt (Stiftleiste frei)
        for (x = [3.5, 61.5]) translate([x, -3.5, 7]) cylinder(d = 6, h = buegel_d, $fn = 24);
        hull() { translate([0.5, -6.5, 7]) cube([6, 3, buegel_d]); translate([0.5, -14, 7]) cube([6, 3, buegel_d]); }
        translate([0.5, -14, 7]) cube([64, 5, buegel_d]);
        hull() { translate([58.5, -6.5, 7]) cube([6, 3, buegel_d]); translate([58.5, -14, 7]) cube([6, 3, buegel_d]); }
        // B: gerade an der Gegenseite
        translate([0.5, -55.5, 7]) cube([64, 6, buegel_d]);
    }
    for (x = [3.5, 61.5], y = [-3.5, -52.5]) translate([x, y, 6]) cylinder(d = 2.7, h = 3, $fn = 16);
    for (y = [-11.5, -52.5]) translate([32.5, y, 6]) cylinder(d = 2.7, h = 3, $fn = 16);
}
// 2 Hülsen 5,8 / 2,7 x 3,3 zwischen Bügel A und Nano HAT Hacker
P("#e6e6e6") for (x = [3.5, 61.5]) translate([x, -3.5, 7 + buegel_d]) difference() { cylinder(d = 5.8, h = 3.3, $fn = 24); translate([0, 0, -1]) cylinder(d = 2.7, h = 6, $fn = 16); }
// GPIO-Seite: flache Sechskantmuttern M2,5 (DIN 934, SW 5, 2 hoch) auf dem Nano HAT Hacker,
// Gegenseite: Rändelmuttern M2,5 x 6 aus dem Kit auf Bügel B
P("#7d8288") for (x = [3.5, 61.5]) translate([x, -3.5, 11.8]) cylinder(d = 5.77, h = 2, $fn = 6);
P("#c9a227") for (x = [3.5, 61.5]) translate([x, -52.5, 7 + buegel_d]) cylinder(d = 4.6, h = 6, $fn = 20);
// Schäfte der durchgehenden Pi-Schrauben (Köpfe unten im Schlitten): GPIO-Seite M2,5 x 35, Gegenseite M2,5 x 30
P("#5a5f66") for (x = [3.5, 61.5]) {
    translate([x, -3.5, -8.6]) cylinder(d = 2.4, h = 25.8, $fn = 16);
    translate([x, -52.5, -8.6]) cylinder(d = 2.4, h = 20.8, $fn = 16);
}
// 2 Schrauben M2,5 x 6 in den Mittellöchern der Bügel (Kreuzschlitz)
P("#8a8f94") for (y = [-11.5, -52.5]) translate([32.5, y, 7 + buegel_d]) cylinder(d = 4.5, h = 1.7, $fn = 20);
P("#222") box([hx - 1.27, -6.04, 0], [20 * p, 5.08, 2.5]);            // Header-Sockel
P("gold") for (i = [0:19], y = [row_even, row_odd]) box([hx + i * p - 0.32, y - 0.32, 0], [0.64, 0.64, 8.5]);
P("#eee") box([60, -12, 0], [6, 4, 4]);                               // Lüfterstecker

// ---------- Kühler: GeeekPi Low-Profile Plus (nach Herstellerzeichnung) ----------
// Kupferblock auf dem SoC (Wärmeleitpad 1,5 mm), 4 Heatpipes laufen im Block Richtung GPIO-freies Ende,
// biegen als U nach oben und laufen durch das Lamellenpaket zurück bis zu den Kappen über den USB-Buchsen.
// Höhen: Block ca. 9,7, Luft ca. 3,8, Lamellen ca. 23,5, Lüfter 11 -> 49 mm ab Unterseite Block.
// Lamellen 50 (entlang des Pi) x 54 (quer), Lüfter 50 x 50 obenauf. Gesamt ca. 60 mm ab Unterseite Alu-Platte.
if (show_cooler) {
    kb_z = 2.5;                                                        // Unterseite Kupferblock (SoC + Pad)
    P("#b87333") box([17, -42, kb_z], [23, 25, 9.7]);                  // Kupferblock
    P("#b87333") for (y = [-39, -32.5, -26, -19.5]) {
        translate([4, y, kb_z + 5]) rotate([0, 90, 0]) cylinder(d = 5, h = 36);          // untere Läufe im Block
        translate([7, y, kb_z + 5]) rotate([0, 0, 0]) cylinder(d = 5, h = 19.5);         // U-Bogen nach oben
        translate([4, y, fin_bottom + 11.5]) rotate([0, 90, 0]) cylinder(d = 5, h = 59); // obere Läufe durch die Lamellen
        translate([62.5, y, fin_bottom + 11.5]) rotate([0, 90, 0]) cylinder(d = 6.5, h = 3); // Kappen
    }
    P("#d6d9dc") box([10, -55, fin_bottom], [50, 54, 23.5]);          // Lamellenpaket
    P("#9aa0a6") for (i = [0:24]) box([10 + i * 2, -55.2, fin_bottom], [0.3, 54.4, 23.5]);
    P("#26282b") box([10, -53, fin_bottom + 23.5], [50, 50, 11]);    // Lüfter 50 x 50 x 11
    P("#3a3d41") translate([35, -28, fin_bottom + 34.5]) cylinder(d = 22, h = 0.5);
    // Drahtklammern an den Längsseiten, vom Lüfter bis unter die Lamellen
    P("#c0c4c8") for (x = [15, 55], y = [-55.8, -0.2]) {
        box([x, y - 0.5, fin_bottom - 1], [1, 1, 36]);
        box([x, (y < -20 ? y - 0.5 : y - 3.5), fin_bottom + 34.5], [1, 4, 1]);
        box([x, (y < -20 ? y - 0.5 : y - 2.5), fin_bottom - 1], [1, 3, 1]);
    }
}

// ---------- Adapter: gerade Buchse + Pimoroni Nano HAT Hacker + Winkel-Wannenstecker WSC40 ----------
// Nano HAT Hacker (PIM300): 65 x 19 x 0,8 mm, zwei 2x20-Lochfelder 12,7 mm auseinander,
// Löcher M2,5 bei x = 3,5 / 61,5. Inneres Lochfeld über dem Pi-Header, äußeres über die Pi-Kante hinaus.
nhh_z = 11;                                   // Unterseite (liegt auf der geraden Buchse)
nhh_y0 = -3.5 - 3.15;                         // Innenkante
outer_c = -3.5 + 12.7;                        // Mitte des äußeren Lochfelds (Y)
o_in = outer_c - p / 2;                       // äußeres Feld: innere Reihe = UNGERADE Pins (NHH verbindet 1:1, um 12,7 mm verschoben)
o_out = outer_c + p / 2;                      // äußeres Feld: äußere Reihe = GERADE Pins (Pi-Randreihe -2,23 + 12,7)
P("#141414") box([hx - 1.27 - 0.1, -6.1, 2.5], [20 * p + 0.2, 5.2, 8.5]);    // gerade 2x20-Buchse auf dem Header
P("gold") for (i = [0:19], y = [row_even, row_odd]) box([hx + i * p - 0.32, y - 0.32, nhh_z], [0.64, 0.64, 2.2]);  // Beinchen der Buchse (oben)
P("#101010") difference() {
    box([0, nhh_y0, nhh_z], [65, 19, 0.8]);
    for (x = [3.5, 61.5], y = [-3.5, -3.5 + 12.7]) translate([x, y, nhh_z - 1]) cylinder(d = 2.7, h = 3);   // Löcher auf der Säulenachse
}
P("#d9b44a") for (i = [0:19], y = [row_even, row_odd, o_in, o_out]) translate([hx + i * p, y, nhh_z + 0.8]) cylinder(d = 1.6, h = 0.05, $fn = 12);
P("#eeeeee") for (i = [0:19]) box([hx + i * p - 0.05 + p / 2, nhh_y0 + 6.2, nhh_z + 0.8], [0.1, 6.5, 0.05]);
// gewinkelter Wannenstecker 40-pol. (WSC40, RM 2,54, IDC-Pfostenstecker 90°) im äußeren Feld.
// wanne_oben = true: OBEN auf den Nano HAT Hacker gelötet (so eingebaut: von unten kamen die Reihen
// gespiegelt am Amp2 an). Die Reihe weiter weg von der Steckseite (o_in) liegt im Winkel oben.
// Maße eines üblichen 40-pol. Winkel-Wannensteckers (ANNAHME, am Teil nachmessen):
wanne_oben = true;
nhh_d = 0.8;
wanne_l = 20 * p + 10.16;      // Länge 60,96
wanne_h = 8.9;                 // Höhe der Wanne (senkrecht zum Nano HAT Hacker)
wanne_t = 9.0;                 // Tiefe von der Rückwand bis zur Steckseite
wanne_innen_t = 6.5;           // Tiefe des Hohlraums (Steckweg)
wanne_wand = 1.0;              // Wandstärke
wanne_rueck_y = o_out + 1.0;   // Rückwand hinter den Lötbeinchen
wanne_front_y = wanne_rueck_y + wanne_t;
wanne_boden_y = wanne_front_y - wanne_innen_t;
wanne_z0 = wanne_oben ? nhh_z + nhh_d : nhh_z - wanne_h;   // Unterkante der Wanne
hdr_z = wanne_z0 + wanne_h / 2;   // Mitte der beiden Stiftreihen
z_hi = hdr_z + p / 2; z_lo = hdr_z - p / 2;
z_out = wanne_oben ? z_lo : z_hi;  // Höhe der Stiftreihe aus dem Loch o_out
z_in = wanne_oben ? z_hi : z_lo;   // Höhe der Stiftreihe aus dem Loch o_in
wanne_x0 = hx + 9.5 * p - wanne_l / 2;
P("#9a9a96") difference() {
    box([wanne_x0, wanne_rueck_y, wanne_z0], [wanne_l, wanne_t, wanne_h]);
    box([wanne_x0 + wanne_wand + 1.5, wanne_boden_y, wanne_z0 + wanne_wand], [wanne_l - 2 * (wanne_wand + 1.5), wanne_innen_t + 0.1, wanne_h - 2 * wanne_wand]);
    box([hx + 9.5 * p - 2.25, wanne_front_y - 1.2, (wanne_oben ? wanne_z0 + wanne_h - wanne_wand : wanne_z0) - 0.1], [4.5, 1.3, wanne_wand + 0.2]);   // Kodiernut
}
// Beinchen: senkrecht durch den Nano HAT Hacker (1,2 mm Überstand auf der Gegenseite), dann waagrecht in die Wanne
function bein(z) = wanne_oben ? [nhh_z - 1.2, z + 0.32] : [z - 0.32, nhh_z + nhh_d + 1.2];
P("gold") for (i = [0:19]) {
    box([hx + i * p - 0.32, o_out - 0.32, bein(z_out)[0]], [0.64, 0.64, bein(z_out)[1] - bein(z_out)[0]]);
    box([hx + i * p - 0.32, o_in - 0.32, bein(z_in)[0]], [0.64, 0.64, bein(z_in)[1] - bein(z_in)[0]]);
    box([hx + i * p - 0.32, o_out - 0.32, z_out - 0.32], [0.64, wanne_front_y - 0.5 - o_out, 0.64]);
    box([hx + i * p - 0.32, o_in - 0.32, z_in - 0.32], [0.64, wanne_front_y - 0.5 - o_in, 0.64]);
}
pin_tip_y = wanne_front_y - 0.5;

// ---------- Amp2 hochkant ----------
// Echtes 3D-Modell aus dem HiFiBerry-STEP (hifiberry-amp2-1.0.1.step, als STL exportiert):
// Platine 65 x 56 (im STEP 1,4 mm, real 1,58 mm), Buchse 2x20 unten 7,15 mm hoch, Klemmen 14 mm.
// Die Buchse des Amp2 steckt bis zum Boden in der Wanne, die Wanne hält den Amp2 unten.
amp_d = 1.58;                         // Platinendicke Amp2 (gemessen)
amp_luft = 2;                         // 2. Anprobe 09.12.2026: Amp2 sitzt real 2 mm weiter außen als mit den
                                      // angenommenen Wannenmaßen berechnet (Stütze hatte 2 mm Luft)
amp_y = wanne_boden_y + 7.15 + amp_luft;   // Rückseite der Amp2-Platine
amp_z0 = hdr_z - 3.51;                // Unterkante (Header-Mitte 3,51 mm vom Rand, laut STEP)
amp_h = 56;
if (show_amp) {
    // STEP-Koordinaten -> Welt: x' = x - 99.82, y' = amp_y + z, z' = amp_z0 - 100.2 - y
    P("#1d1f22") multmatrix([[1, 0, 0, -99.82], [0, 0, 1, amp_y], [0, -1, 0, amp_z0 - 100.2], [0, 0, 0, 1]])
        import("hifiberry-amp2.stl");
    P("gold") for (i = [0:19], r = [0, 1]) box([hx + i * p - 0.32, amp_y + amp_d, hdr_z - p / 2 + r * p - 0.32], [0.64, 6.5, 0.64]);  // durchgehende Stifte vorne (laut Foto)
    // DuPont-2x20-Stecker auf den Stiften
    P("#0e0e0e") box([hx - 1.4, amp_y + amp_d + 0.6, hdr_z - 2.8], [20 * p + 0.3, 14, 5.6]);
    // Die Adern am Stecker zeichnet adern.py einzeln, jede an ihrem Pin (Belegung laut Lötplan).
}

echo(str("Wanne: Rückwand y ", wanne_rueck_y, ", Steckseite y ", wanne_front_y, ", Stiftmitte z ", hdr_z, ", Amp2-Rückseite y ", amp_y, ", Unterkante Amp2 z ", amp_z0));
