// OwlBox – Klammer für 4 × DuPont 1×10 als Ersatz für ein 2×20-Gehäuse (Stecker X1 vorn am Amp2)
//
// Anordnung von der Kabelseite gesehen: zwei Reihen (ungerade / gerade) × zwei Hälften
// (Pins 1–20 und 21–40). Die vier Gehäuse stecken dicht nebeneinander in einer offenen Hülse
// und werden so beim Aufstecken zusammengehalten. Die Hülse ist kürzer als die Gehäuse,
// damit man sie greifen und die Crimpkontakte sehen kann. Das Raster selbst geben die Stifte
// am Amp2 vor; die Hülse hält die Leisten nur zusammen (quer 0,3 mm Spiel, längs je nach Gehäuselänge).
//
// Gehäusemaße DuPont 1×10 (übliche Ware, am eigenen Teil nachmessen!):
//   Breite/Tiefe je 2,54 mm Raster (Gehäuse ca. 2,5 mm), Länge ca. 25,4 mm, Höhe ca. 14 mm.
// Leisten: A = ungerade 1–19, B = gerade 2–20, C = ungerade 21–39, D = gerade 22–40 (Buchstaben
// außen auf der Klammer). Kein Kleber nötig: der Rand unten hält den Block beim Abziehen zusammen.
// Druck: aufrecht mit dem Rand nach unten (wie gezeichnet), keine Stützen, PETG/PLA, 0,2 mm Schicht.
// Passt es zu streng oder zu locker: spiel ändern (+0,1 = lockerer) und neu drucken.

raster = 2.54;
gehaeuse_b = 2.5;        // Breite eines 1×10-Gehäuses (quer)
gehaeuse_l = 25.4;       // Länge eines 1×10-Gehäuses (10 Pins)
spiel = 0.15;            // Spiel je Seite
wand = 1.6;              // Wandstärke der Hülse (Gravuren 0,4 tief, bleibt 1,2 mm)
hoehe = 9;               // Höhe der Hülse (Gehäuse ca. 14 mm, ragen also heraus)
stoss = 0.0;             // Fuge zwischen den beiden Hälften (Gehäuse stoßen stumpf aneinander)
rand = 0.5;              // Auflagerand unten (Amp2-Seite) an allen vier Seiten: die Leisten werden von oben
                         // eingeschoben und liegen darauf; beim Abziehen nimmt die Klammer alle vier mit
rand_h = 0.6;            // Dicke des Rands (so viel weniger tief greifen die Kontakte auf die Stifte)

innen_x = 2 * gehaeuse_l + stoss + 2 * spiel;      // 20 Pins lang
innen_y = raster + gehaeuse_b + 2 * spiel;           // 2 Reihen (Mitte zu Mitte 2,54)
aussen_x = innen_x + 2 * wand;
aussen_y = innen_y + 2 * wand;

module klammer() {
    difference() {
        cube([aussen_x, aussen_y, hoehe]);
        translate([wand, wand, rand_h]) cube([innen_x, innen_y, hoehe]);
        translate([wand + rand, wand + rand, -1]) cube([innen_x - 2 * rand, innen_y - 2 * rand, rand_h + 2]);
        // Pin-1-Markierung: abgeschrägte Ecke (fühlbar) und eine „1“ außen auf der Längsseite
        // Fase nur in der oberen Hälfte: so sind auch oben (Kabelseite) und unten (Amp2-Seite) zu unterscheiden
        translate([0, 0, hoehe / 2]) linear_extrude(hoehe)
            polygon([[aussen_x + 0.01, aussen_y - 1.6], [aussen_x + 0.01, aussen_y + 0.01], [aussen_x - 1.6, aussen_y + 0.01]]);
        translate([aussen_x - 5, aussen_y + 0.01, hoehe / 2]) rotate([90, 0, 0]) mirror([1, 0, 0])
            linear_extrude(0.4) text("1", size = 5, halign = "center", valign = "center");
        // Leisten-Buchstaben: A = ungerade 1–19 (Seite mit der „1“, Hälfte an der Pin-1-Ecke),
        // C = ungerade 21–39 (gleiche Seite, andere Hälfte), B = gerade 2–20 und D = gerade 22–40
        // auf der gegenüberliegenden Seite.
        for (t = [["A", aussen_x - 14], ["C", wand + innen_x / 4]])
            translate([t[1], aussen_y + 0.01, hoehe / 2]) rotate([90, 0, 0]) mirror([1, 0, 0])
                linear_extrude(0.4) text(t[0], size = 5, halign = "center", valign = "center");
        for (t = [["B", aussen_x - 14], ["D", wand + innen_x / 4]])
            translate([t[1], 0.4, hoehe / 2]) rotate([90, 0, 0])
                linear_extrude(0.41) text(t[0], size = 5, halign = "center", valign = "center");
        // Mittelmarke zwischen Pin 20 und 21
        translate([wand + innen_x / 2 - 0.3, aussen_y - 0.4, -1]) cube([0.6, 1, hoehe + 2]);
    }
}

klammer();
echo(str("DuPont-Klammer: innen ", innen_x, " × ", innen_y, " mm, außen ", aussen_x, " × ", aussen_y, " × ", hoehe, " mm"));
