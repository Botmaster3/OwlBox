// OwlBox – Halterung für den hochkant stehenden HiFiBerry Amp2
//
// Der Amp2 steckt über eine gewinkelte 2x20-Buchse auf dem Pi 5 und steht
// senkrecht neben der Pi-Längskante (Header-Seite). Diese Halterung trägt ihn
// an seinen 4 Befestigungslöchern, damit keine Last auf den Beinchen liegt.
//
// Aufbau: Bodenplatte (auf den Gehäuseboden geschraubt) + zwei senkrechte
// Stützen hinter dem Amp2 links und rechts neben seiner Buchsenleiste +
// Querstrebe oben. Der Amp2 liegt mit seiner Rückseite (Lötseite) flach an
// den Stützen an und wird von vorne mit M2,5-Schrauben festgeschraubt.
// Alle Löcher sind Langlöcher, damit sich Messtoleranzen ausgleichen lassen:
// Amp2 erst auf die Buchse stecken, dann Halterung anschieben, festschrauben.
//
// Koordinaten: X entlang der Pi-Kante (0 = Pi-Ende ohne USB/LAN),
//              Y von der Pi-Kante nach außen (0 = Pi-Platinenkante),
//              Z nach oben (0 = Gehäuseboden).
//
// Maße des Amp2 nach der HAT-Norm (65 x 56,5 mm, Löcher 58 x 49 mm, 3,5 mm vom
// Rand) – bitte am eigenen Board nachmessen.

/* [Am eigenen Aufbau messen] */
// Abstand Pi-Platinenkante -> Rückseite der Amp2-Platine, wenn der Amp2 steckt (mm)
amp_rueckseite_y = 9;
// Höhe der Mitte der unteren Amp2-Löcher über dem Gehäuseboden (mm)
loch_unten_z = 16;
// Abstand Pi-Ende (ohne USB) -> linke Kante des Amp2 (mm); 0 = bündig wie ein HAT
amp_versatz_x = 0;

/* [Amp2 (HAT-Norm)] */
amp_breite = 65;
amp_hoehe = 56.5;
loch_rand = 3.5;          // Lochmitte vom Rand
loch_abstand_x = 58;
loch_abstand_z = 49;
// Bereich der Buchsenleiste auf der Amp2-Rückseite (muss frei bleiben)
buchse_x_von = 7.5;
buchse_x_bis = 57.5;
buchse_tiefe = 10;        // wie weit die Buchse hinten heraussteht (frei halten)

/* [Halterung] */
stuetze_breite = 7;       // Breite der Stützen in X
stuetze_tiefe = 6;        // Dicke der Stützen in Y (hinter dem Amp2)
boden_dicke = 3;
boden_vorne = 34;         // wie weit die Bodenplatte vor dem Amp2 nach außen reicht
// Schrauben zum Boden so weit vorne, dass Kondensatoren/Klemmen des Amp2 nicht im Weg sind
boden_schraube_y = 27;
strebe_hoehe = 6;
schraube_amp = 2.2;       // Kernloch für M2,5 selbstschneidend (2,2) – oder 3,6 für Einschmelzmutter
langloch = 2;             // Spiel der Langlöcher nach oben/unten (+-)
schraube_boden = 3.4;     // M3 zum Gehäuseboden
langloch_boden = 3;       // Spiel der Boden-Langlöcher nach innen/außen (+-)

$fn = 40;

stuetze_y0 = amp_rueckseite_y - stuetze_tiefe;
loch_x = [amp_versatz_x + loch_rand, amp_versatz_x + loch_rand + loch_abstand_x];
loch_z = [loch_unten_z, loch_unten_z + loch_abstand_z];
amp_oben_z = loch_unten_z - loch_rand + amp_hoehe;
versteifung_h = max(boden_dicke + 1, loch_unten_z - loch_rand - 1.5);

module langloch_y(d, spiel, laenge) {
    // Langloch entlang Z, durchgehend in Y
    hull() for (dz = [-spiel, spiel])
        translate([0, -1, dz]) rotate([-90, 0, 0]) cylinder(d = d, h = laenge + 2);
}

module langloch_z(d, spiel, hoehe) {
    // Langloch entlang Y, durchgehend in Z
    hull() for (dy = [-spiel, spiel])
        translate([0, dy, -1]) cylinder(d = d, h = hoehe + 2);
}

module halterung() {
    difference() {
        union() {
            // zwei Stützen
            for (x = loch_x)
                translate([x - stuetze_breite / 2, stuetze_y0, 0])
                    cube([stuetze_breite, stuetze_tiefe, amp_oben_z]);
            // Querstrebe oben (über der Buchse, hinter dem Amp2)
            translate([loch_x[0] - stuetze_breite / 2, stuetze_y0, amp_oben_z - strebe_hoehe])
                cube([loch_abstand_x + stuetze_breite, stuetze_tiefe, strebe_hoehe]);
            // Bodenplatte
            translate([loch_x[0] - stuetze_breite / 2, stuetze_y0, 0])
                cube([loch_abstand_x + stuetze_breite, stuetze_tiefe + boden_vorne, boden_dicke]);
            // Versteifungen zwischen Stütze und Bodenplatte
            // (bleiben unter der Unterkante des Amp2)
            for (x = loch_x)
                translate([x - 1.5, amp_rueckseite_y, 0])
                    rotate([90, 0, 90]) linear_extrude(3)
                        polygon([[0, 0], [16, 0], [0, versteifung_h]]);
        }
        // Amp2-Schraublöcher (Langloch nach oben/unten)
        for (x = loch_x, z = loch_z)
            translate([x, stuetze_y0, z]) langloch_y(schraube_amp, langloch, stuetze_tiefe);
        // Freiraum für die Buchsenleiste des Amp2 und die Beinchen
        translate([amp_versatz_x + buchse_x_von, -1, -1])
            cube([buchse_x_bis - buchse_x_von, amp_rueckseite_y + 2, loch_unten_z + 8]);
        // Löcher zum Gehäuseboden (Langloch nach innen/außen)
        for (x = [amp_versatz_x + amp_breite / 2 - 18, amp_versatz_x + amp_breite / 2 + 18])
            translate([x, amp_rueckseite_y + boden_schraube_y, 0])
                langloch_z(schraube_boden, langloch_boden, boden_dicke);
    }
}

halterung();

// Zur Kontrolle: Amp2-Platine (transparent), nur in der Vorschau sichtbar
%translate([amp_versatz_x, amp_rueckseite_y, loch_unten_z - loch_rand])
    cube([amp_breite, 1.6, amp_hoehe]);
// Pi-Kante (transparent)
%translate([0, -56, loch_unten_z - 14]) cube([85, 56, 1.6]);
