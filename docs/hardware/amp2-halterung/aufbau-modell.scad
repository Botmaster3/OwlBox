// OwlBox – Anschauungsmodell (maßstäblich, soweit die Maße bekannt sind)
// Pi 5 + GeeekPi Low-Profile Plus Kühler + Nano-HAT-Hacker-Winkeladapter + Amp2 hochkant
//
// Koordinaten (mm): X entlang der Pi-Längskante (0 = Ende ohne USB/LAN),
// Y quer (0 = Pi-Kante auf der GPIO-Seite, Pi liegt bei Y < 0, Amp2 bei Y > 0),
// Z hoch (0 = Oberseite Pi-Platine).
//
// Quellen der Maße: Pi 5 / HAT-Norm (Platine 85x56, Löcher 58x49, Header-Mitte
// 3,5 mm vom Rand); Kühler laut Herstellerfoto (Lüfter 50x50x11, Lamellen
// 54x50x20, Gesamthöhe 49 -> Lamellen-Unterkante ca. 16 mm über der Platine);
// Stecker nach Norm (Raster 2,54, Buchse 8,5 hoch, Stifte 6 mm).
// Geschätzt: Lage des Kühlers in X/Y, Bauteile auf dem Amp2.

show_amp = true;          // Amp2 + Halterung + Stecker zeigen
show_cooler = true;
cut_x = -1;               // >= 0: nur eine 1 mm dünne Scheibe bei dieser X-Position zeigen (Schnitt)

$fn = 28;
p = 2.54;
hx = 8.37;                // X von Pin 1/2 (Mitte)
row_even = -2.23;         // Y der Reihe mit Pin 2,4,6 … (am Rand)
row_odd = -4.77;          // Y der Reihe mit Pin 1,3,5 …
fin_bottom = 26;          // Unterkante Lamellen über der Pi-Platine (Gesamthöhe Kühler über der Alu-Platte 60 mm laut GeeekPi)

module P(c) {
    if (cut_x >= 0) intersection() { color(c) children(); color(c) translate([cut_x - 0.5, -300, -300]) cube([1, 600, 600]); }
    else color(c) children();
}
module box(o, s) translate(o) cube(s);

// ---------- Pi 5 ----------
P("#1d1d1f") box([-1, -57, -8.6], [87, 58, 7]);                       // Alu-Unterteil (GeeekPi)
P("#1f7a3e") box([0, -56, -1.6], [85, 56, 1.6]);                      // Platine
P("#c8ccd0") box([65, -54, 0], [21, 17, 13.5]);                       // LAN
P("#c8ccd0") for (y = [-35, -17]) box([69, y, 0], [18, 14.5, 16]);    // USB
P("#2b6bd6") for (y = [-35, -17]) box([86.5, y + 2, 2], [0.5, 10, 12]);
P("#b8892f") for (x = [3.5, 61.5], y = [-3.5, -52.5]) translate([x, y, 0]) cylinder(d = 5, h = 8);   // Messing-Abstandshalter
P("#222") box([hx - 1.27, -6.04, 0], [20 * p, 5.08, 2.5]);            // Header-Sockel
P("gold") for (i = [0:19], y = [row_even, row_odd]) box([hx + i * p - 0.32, y - 0.32, 0], [0.64, 0.64, 8.5]);
P("#eee") box([60, -12, 0], [6, 4, 4]);                               // Lüfterstecker

// ---------- Kühler ----------
if (show_cooler) {
    P("#b87333") box([20, -38, 0], [17, 17, 3.5]);                    // Kupferblock auf der CPU
    P("#b87333") for (i = [0:3]) translate([22 + i * 4.3, -29.5, 3.5]) cylinder(d = 4, h = fin_bottom + 8);  // Heatpipes
    P("#d6d9dc") box([4, -51, fin_bottom], [54, 50, 20]);             // Lamellenpaket
    P("#9aa0a6") for (i = [0:26]) box([4 + i * 2, -51, fin_bottom], [0.3, 50, 20]);
    P("#26282b") box([6, -51, fin_bottom + 20], [50, 50, 11]);        // Lüfter
    P("#3a3d41") translate([31, -26, fin_bottom + 31]) cylinder(d = 22, h = 0.5);
    // Drahtklammern links und rechts, von der Lüfteroberseite bis unter die Lamellen
    P("#c0c4c8") for (x = [3, 59], y = [-47, -5]) {
        box([x, y, fin_bottom - 1], [1, 1, 33]);
        box([x, y, fin_bottom + 31], [ (x < 10 ? 4 : -3), 1, 1]);
        box([x, y, fin_bottom - 1], [ (x < 10 ? 3 : -2), 1, 1]);
    }
}

// ---------- Adapter: gerade Buchse + Pimoroni Nano HAT Hacker + gewinkelte Stiftleiste ----------
// Nano HAT Hacker (PIM300): 65 x 19 x 0,8 mm, zwei 2x20-Lochfelder 12,7 mm auseinander,
// Löcher M2,5 bei x = 3,5 / 61,5. Inneres Lochfeld über dem Pi-Header, äußeres über die Pi-Kante hinaus.
nhh_z = 11;                                   // Unterseite (liegt auf der geraden Buchse)
nhh_y0 = -3.5 - 3.15;                         // Innenkante
outer_c = -3.5 + 12.7;                        // Mitte des äußeren Lochfelds (Y)
o_in = outer_c - p / 2;                       // äußeres Feld: innere Reihe
o_out = outer_c + p / 2;                      // äußeres Feld: äußere Reihe
P("#141414") box([hx - 1.27 - 0.1, -6.1, 2.5], [20 * p + 0.2, 5.2, 8.5]);    // gerade 2x20-Buchse auf dem Header
P("gold") for (i = [0:19], y = [row_even, row_odd]) box([hx + i * p - 0.32, y - 0.32, nhh_z], [0.64, 0.64, 2.2]);  // Beinchen der Buchse (oben)
P("#101010") difference() {
    box([0, nhh_y0, nhh_z], [65, 19, 0.8]);
    for (x = [3.5, 61.5], y = [nhh_y0 + 2.6, nhh_y0 + 15.2]) translate([x, y, nhh_z - 1]) cylinder(d = 2.7, h = 3);
}
P("#d9b44a") for (i = [0:19], y = [row_even, row_odd, o_in, o_out]) translate([hx + i * p, y, nhh_z + 0.8]) cylinder(d = 1.6, h = 0.05, $fn = 12);
P("#eeeeee") for (i = [0:19]) box([hx + i * p - 0.05 + p / 2, nhh_y0 + 6.2, nhh_z + 0.8], [0.1, 6.5, 0.05]);
// gewinkelte Stiftleiste von UNTEN im äußeren Feld (Variante „Pin 2 -> innere Reihe“, siehe Hinweis)
ra_body_y = o_out + 0.4;
P("#141414") box([hx - 1.27, ra_body_y, nhh_z - 5.08], [20 * p, 2.5, 5.08]);
z_hi = nhh_z - 1.27; z_lo = nhh_z - 1.27 - p;
P("gold") for (i = [0:19]) {
    box([hx + i * p - 0.32, o_out - 0.32, z_hi - 0.32], [0.64, 0.64, nhh_z + 0.8 + 1.2 - z_hi + 0.32]);   // Beinchen obere Reihe
    box([hx + i * p - 0.32, o_in - 0.32, z_lo - 0.32], [0.64, 0.64, nhh_z + 0.8 + 1.2 - z_lo + 0.32]);    // Beinchen untere Reihe
    box([hx + i * p - 0.32, o_out - 0.32, z_hi - 0.32], [0.64, ra_body_y + 2.5 + 6 - o_out, 0.64]);        // Steckstift oben
    box([hx + i * p - 0.32, o_in - 0.32, z_lo - 0.32], [0.64, ra_body_y + 2.5 + 6 - o_in, 0.64]);          // Steckstift unten
}
pin_tip_y = ra_body_y + 2.5 + 6;
hdr_z = (z_hi + z_lo) / 2;                     // Mitte der beiden Stiftreihen

// ---------- Amp2 hochkant ----------
// Echtes 3D-Modell aus dem HiFiBerry-STEP (hifiberry-amp2-1.0.1.step, als STL exportiert):
// Platine 65 x 56 x 1,4 mm, Buchse 2x20 unten 7,15 mm tief, höchstes Bauteil (Klemmen) 14 mm.
amp_y = pin_tip_y - 6 + 7.15;         // Rückseite der Amp2-Platine (Stifte ca. 6 mm in seiner Buchse)
amp_z0 = hdr_z - 3.51;                // Unterkante (Header-Mitte 3,51 mm vom Rand, laut STEP)
amp_h = 56;
if (show_amp) {
    // STEP-Koordinaten -> Welt: x' = x - 99.82, y' = amp_y + z, z' = amp_z0 - 100.2 - y
    P("#1d1f22") multmatrix([[1, 0, 0, -99.82], [0, 0, 1, amp_y], [0, -1, 0, amp_z0 - 100.2], [0, 0, 0, 1]])
        import("hifiberry-amp2.stl");
    P("gold") for (i = [0:19], r = [0, 1]) box([hx + i * p - 0.32, amp_y + 1.4, hdr_z - p / 2 + r * p - 0.32], [0.64, 6.5, 0.64]);  // durchgehende Stifte vorne (laut Foto)
    // DuPont-2x20-Stecker auf den Stiften
    P("#0e0e0e") box([hx - 1.4, amp_y + 2.0, hdr_z - 2.8], [20 * p + 0.3, 14, 5.6]);
    wc = ["#d63a2f", "#2a2a2a", "#ee8a1c", "#e8c31a", "#2f9a4c", "#2f6fd1", "#8a4fc4", "#f4f4f0", "#8d9290", "#2a2a2a", "#e8c31a", "#2f9a4c"];
    for (k = [0:11]) P(wc[k]) hull() {
        translate([hx + 2 + k * 4, amp_y + 16.2, hdr_z]) sphere(d = 1.3, $fn = 10);
        translate([hx + 2 + k * 4, amp_y + 22, hdr_z - 4]) sphere(d = 1.3, $fn = 10);
    }
    for (k = [0:11]) P(wc[k]) hull() {
        translate([hx + 2 + k * 4, amp_y + 22, hdr_z - 4]) sphere(d = 1.3, $fn = 10);
        translate([20 + k * 1.8, amp_y + 34, -7]) sphere(d = 1.3, $fn = 10);
    }
    // Halterung
    P("#3f6fb0") {
        for (x = [0, 59.5]) box([x, amp_y - 6, -8.6], [5.5, 6, amp_z0 + amp_h + 8.6]);
        box([0, amp_y - 6, amp_z0 + amp_h - 6], [65, 6, 6]);
        box([0, amp_y - 6, -8.6], [65, 42, 3]);
    }
}
