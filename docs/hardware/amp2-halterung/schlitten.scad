// OwlBox – Schlitten für die Bodenschienen + Stütze für den hochkant stehenden Amp2
//
// Koordinaten wie im Gehäuse-STEP (OWLBOX.step): X quer (+X = Display-Seite rechts),
// Y hoch (Boden innen bei -65,2), Z Tiefe (+Z = vorne/Augen, Rückplatte innen bei -60).
//
// Teil 1 „schlitten“: offener Rahmen, der mit zwei T-Füßen in den Bodennuten läuft (Nut-Mitten
//   x = -28,7 / +28,3; Schlitz 6 mm, Kopfraum 11,6 mm): zwei Längsholme über den Nuten und drei
//   Querstege. Die Alu-Platte des GeeekPi-Kühlers mit dem Pi 5 (Pi längs, GPIO-Kante nach rechts)
//   sitzt auf vier Distanzhülsen (Teil 4) über den Querstegen, darunter bleibt Luft. Verschraubung
//   von unten mit Zylinderkopfschrauben M2,5 (Kopf versenkt) durch Steg, Hülse und Alu-Platte in die
//   Messing-Abstandshalter des Kühlers.
// Teil 2 „stuetze“: zwei Pfosten + Querstrebe, an denen der Amp2 (65 x 56) mit 4 x M2,5
//   festgeschraubt wird (normale Schrauben schneiden ihr Gewinde selbst, wahlweise Einschmelzmuttern), Fußflansch mit 2 x M3 auf den Schlitten (Einschmelzmuttern im Schlitten).
//
// Ausgabe: openscad -D 'teil="schlitten"' -o schlitten.stl schlitten.scad
//          openscad -D 'teil="stuetze"'   -o amp2-stuetze.stl schlitten.scad
//          openscad -D 'teil="abstandshalter"' -o abstandshalter.stl schlitten.scad
//          openscad -D 'teil="huelsen"'        -o distanzhuelsen.stl schlitten.scad
//          teil="alles" zeigt alles in Einbaulage.
//
// Teil 3 „abstandshalter“: je Nut ein Stück hinter und eins vor dem Schlitten (4 Stück),
//   gleiches T-Profil wie die Füße. Sie füllen die Nut zwischen Rückplatte, Schlitten und
//   Frontplatte, damit der Schlitten in Längsrichtung fest sitzt. Mit abstand_hinten wird die
//   Lage eingestellt; die Länge vorne ergibt sich daraus.

teil = "alles";          // "schlitten" | "stuetze" | "alles"

/* [Gehäuse / Schienen] */
nut_x = [-28.7, 28.3];   // Mitten der Bodennuten
lippe_y = -59.2;         // Oberkante der Nut-Lippen
lippe_unten_y = -61.0;   // Unterkante der Lippen
hals_b = 5.6;            // Fußbreite im Schlitz (Schlitz 6,0)
kopf_b = 10.8;           // Fußkopf unter den Lippen (Kopfraum 11,6)
kopf_h = 1.4;
rueck_z = -60;           // Rückplatte innen (hinteres Ende der Nuten)
front_z = 60;            // Frontplatte innen (vorderes Ende der Nuten)

/* [Schlitten] */
platte_d = 5.5;          // Stärke von Holmen und Querstegen (Platz für den versenkten Zylinderkopf)
platte_x = [-41, 44];
platte_z = [-59.5, 29];
spiel = 0.2;

/* [Lage des Schlittens / Abstandshalter] */
// Abstand Rückplatte -> Hinterkante Schlitten. Die Platte unten ist für 0,5 mm gezeichnet;
// größere Werte schieben Schlitten, Pi und Amp2 nach vorne (5 mm: alles geprüft, frei).
abstand_hinten = 5;
spiel_laenge = 0.3;      // Luft in Längsrichtung je Abstandshalter
halter_b = 12;           // Breite der Deckplatte des Abstandshalters (liegt auf den Lippen)

/* [Rahmen und Luft unter dem Kühlkörper] */
luft = 6;                // Höhe der Distanzhülsen = Luft zwischen Rahmen und Alu-Kühlkörper
steg_b = 10;             // Breite der Querstege
holm_b = 10;             // Breite des linken Längsholms
holm_rechts = [22, 39];  // rechter Holm (breiter, trägt den Fuß der Amp2-Stütze)
huelse_d = 7;            // Außendurchmesser der Distanzhülsen
schraube_alt = 10;       // Länge der GeeekPi-Schrauben unter der Alu-Platte (am eigenen Kit messen)

/* [Pi 5 (längs), wie in der Einbauprüfung] */
// Pi-Löcher im Gehäuse: X = 18 - (3,5 | 52,5), Z = -58 + (3,5 | 61,5)
pi_loch_x = [14.5, -34.5];
pi_loch_z = [-54.5, 3.5];
schraube_pi = 2.8;       // Durchgang M2,5
senk_d = 5.2;            // Senkkopf M2,5 (nicht mehr benutzt)
zk_d = 5.0;              // Senkung für Zylinderkopf M2,5 (ISO 4762: Kopf 4,5 x 2,5)
zk_h = 2.8;              // Tiefe der Senkung von unten

/* [Amp2-Stütze] */
amp_rueck_x = 38.5;      // Rückseite der Amp2-Platine
amp_loch_z = [-54.5, 3.5];
amp_loch_y = [-38.9, 10.1];
amp_oben_y = 13.5;
pfosten_d = 6;           // Dicke in X (hinter dem Amp2)
pfosten_b = 6;           // Breite in Z
langloch = 1.5;          // Spiel der Amp2-Löcher nach oben/unten (nur ohne Einschmelzmuttern)
befestigung = "schneiden"; // Amp2 an der Stütze: "schneiden" = normale M2,5-Schrauben schneiden ihr
                           // Gewinde selbst ins Kernloch, "einschmelz" = Einschmelzmuttern M2,5,
                           // "langloch" = Langlöcher ±1,5 mm für selbstschneidende Schrauben
kern_schneiden = 2.2;    // Kernloch für M2,5 zum Selbstschneiden (PETG 2,2 / PLA 2,1)
einschmelz = befestigung == "einschmelz";
insert_d = 3.6;          // Bohrung für die Einschmelzmutter M2,5 (Herstellerangabe beachten, meist 3,5–4,0)
insert_l = 4;            // Länge der Einschmelzmutter
auge_d = 8;              // Verstärkung um die Mutter
amp_hoehe_korr = 0;      // Korrektur der Lochhöhe nach der Anprobe (+ = höher)
kern_m25 = 2.2;          // M2,5 selbstschneidend
flansch_x0 = 24;         // Flansch reicht von hier bis zur Amp2-Rückseite
flansch_d = 4;
m3_insert = 4.0;         // Bohrung für Einschmelzmutter M3 (Durchmesser je nach Mutter)
m3_durch = 3.4;
stuetze_schrauben_z = [-38, -14];   // M3 in den rechten Fuß (x = Nut-Mitte)

$fn = 36;
oben_y = lippe_y + platte_d;   // Oberkante Schlitten = Unterkante Alu-Platte
verschub = abstand_hinten - (platte_z[0] - rueck_z);   // Verschiebung gegenüber der Zeichnung
laenge_hinten = abstand_hinten - spiel_laenge;
laenge_vorne = front_z - (platte_z[1] + verschub) - spiel_laenge;
hub = luft + platte_d - 3;                             // Pi und Amp2 sitzen so viel höher als ursprünglich gezeichnet
amp_oben = amp_oben_y + hub;
amp_loecher_y = [for (y = amp_loch_y) y + hub + amp_hoehe_korr];
echo(str("Schrauben Alu-Platte: M2,5 Zylinderkopf ca. ", schraube_alt + platte_d - zk_h + luft, " mm (Originalschraube ", schraube_alt, " mm), Pi/Amp2 ", hub, " mm höher als ursprünglich"));
echo(str("Abstandshalter hinten ", laenge_hinten, " mm, vorne ", laenge_vorne, " mm (je 2 Stück)"));

module fuss(x, z0 = platte_z[0], z1 = platte_z[1]) {
    // T-Fuß: Hals im Schlitz, Kopf unter den Lippen mit 45°-Schräge (druckbar ohne Stützen,
    // Spiel nach oben ca. 0,7 mm), Unterseite folgt der schrägen Nut
    translate([0, 0, z0]) linear_extrude(z1 - z0) polygon([
        [x - hals_b / 2, lippe_y + 0.01], [x + hals_b / 2, lippe_y + 0.01],
        [x + hals_b / 2, -61.0], [x + 4.6, -62.8], [x + 4.6, -63.4], [x + 3.0, -64.6],
        [x - 3.0, -64.6], [x - 4.6, -63.4], [x - 4.6, -62.8], [x - hals_b / 2, -61.0]]);
}

module schlitten() {
    L = platte_z[1] - platte_z[0];
    holm_l = nut_x[0] - holm_b / 2;
    difference() {
        union() {
            // Längsholme über den Nuten
            translate([holm_l, lippe_y, platte_z[0]]) cube([holm_b, platte_d, L]);
            translate([holm_rechts[0], lippe_y, platte_z[0]]) cube([holm_rechts[1] - holm_rechts[0], platte_d, L]);
            for (x = nut_x) fuss(x);
            // Querstege unter den Pi-Löchern und vorne
            for (z = pi_loch_z) translate([platte_x[0], lippe_y, z - steg_b / 2]) cube([holm_rechts[1] - platte_x[0], platte_d, steg_b]);
            translate([holm_l, lippe_y, platte_z[1] - steg_b]) cube([holm_rechts[1] - holm_l, platte_d, steg_b]);
            // Augen um die Pi-Löcher
            for (x = pi_loch_x, z = pi_loch_z) translate([x, lippe_y, z]) rotate([-90, 0, 0]) cylinder(d = huelse_d + 3, h = platte_d);
        }
        // Pi-Löcher mit Senkung von unten
        for (x = pi_loch_x, z = pi_loch_z) translate([x, -66, z]) rotate([-90, 0, 0]) cylinder(d = schraube_pi, h = 20);
        // Senkung von unten für den Zylinderkopf (Kopf liegt ganz im Rahmen, schleift nicht auf den Schienen)
        for (x = pi_loch_x, z = pi_loch_z) translate([x, lippe_y - 0.01, z]) rotate([-90, 0, 0]) cylinder(d = zk_d, h = zk_h);
        // Einschmelzmuttern M3 von oben in den rechten Fuß (für die Amp2-Stütze)
        for (z = stuetze_schrauben_z) translate([nut_x[1], oben_y - 6, z]) rotate([-90, 0, 0]) cylinder(d = m3_insert, h = 10);
        translate([-6, oben_y - 0.6, platte_z[1] - steg_b / 2]) rotate([-90, 0, 0]) linear_extrude(1) text("vorne", size = 5, halign = "center", valign = "center");
    }
}

// Distanzhülse zwischen Rahmen und Alu-Platte
module huelse() difference() { cylinder(d = huelse_d, h = luft); translate([0, 0, -1]) cylinder(d = schraube_pi + 0.2, h = luft + 2); }
module huelsen_einbau() for (x = pi_loch_x, z = pi_loch_z) translate([x, oben_y, z]) rotate([-90, 0, 0]) huelse();

module stuetze() {
    difference() {
        union() {
            for (z = amp_loch_z) translate([amp_rueck_x - pfosten_d, oben_y, z - pfosten_b / 2]) cube([pfosten_d, amp_oben - oben_y, pfosten_b]);
            translate([amp_rueck_x - pfosten_d, amp_oben - 6, amp_loch_z[0] - pfosten_b / 2]) cube([pfosten_d, 6, amp_loch_z[1] - amp_loch_z[0] + pfosten_b]);
            // Fußflansch hinter dem Amp2 (bündig mit dessen Rückseite), liegt auf dem Schlitten
            translate([flansch_x0, oben_y, amp_loch_z[0] - pfosten_b / 2]) cube([amp_rueck_x - flansch_x0, flansch_d, amp_loch_z[1] - amp_loch_z[0] + pfosten_b]);
            // Augen um die Einschmelzmuttern
            if (befestigung != "langloch") for (z = amp_loch_z, y = amp_loecher_y)
                translate([amp_rueck_x - pfosten_d, y, z]) rotate([0, 90, 0]) cylinder(d = auge_d, h = pfosten_d);
            for (z = amp_loch_z) hull() {
                translate([amp_rueck_x - pfosten_d, oben_y, z - 2]) cube([pfosten_d, 14, 4]);
                translate([flansch_x0, oben_y, z - 2]) cube([0.5, flansch_d, 4]);
            }
        }
        if (einschmelz) for (z = amp_loch_z, y = amp_loecher_y) translate([amp_rueck_x + 0.01, y, z]) rotate([0, -90, 0]) {
            cylinder(d = insert_d, h = insert_l + 0.6);              // Einschmelzmutter von der Amp2-Seite
            cylinder(d = 2.7, h = pfosten_d + 1);                    // Durchgang für überstehende Schraube
            cylinder(d1 = insert_d + 0.8, d2 = insert_d, h = 0.4);   // Fase zum Ansetzen
        }
        else if (befestigung == "schneiden") for (z = amp_loch_z, y = amp_loecher_y) translate([amp_rueck_x + 0.01, y, z]) rotate([0, -90, 0]) {
            cylinder(d = kern_schneiden, h = pfosten_d + 1);         // Kernloch, die Schraube schneidet ihr Gewinde
            cylinder(d1 = 3.2, d2 = kern_schneiden, h = 0.5);        // kleine Fase zum Ansetzen
        }
        else for (z = amp_loch_z, y = amp_loecher_y) hull() for (dy = [-langloch, langloch])
            translate([amp_rueck_x + 1, y + dy, z]) rotate([0, -90, 0]) cylinder(d = kern_m25, h = pfosten_d + 2);
        for (z = stuetze_schrauben_z) translate([nut_x[1], oben_y - 1, z]) rotate([-90, 0, 0]) {
            cylinder(d = m3_durch, h = flansch_d + 2);
            translate([0, 0, flansch_d + 1]) cylinder(d = 6, h = 20);   // Platz für den Schraubenkopf
        }
    }
}

// Abstandshalter zwischen z0 und z1 in der Nut bei x: T-Fuß + Deckplatte in Schlittenhöhe
module abstandshalter(x, z0, z1) {
    fuss(x, z0, z1);
    translate([x - halter_b / 2, lippe_y, z0]) cube([halter_b, platte_d, z1 - z0]);
}

module abstandshalter_alle() {
    for (x = nut_x) {
        abstandshalter(x, rueck_z + spiel_laenge / 2, rueck_z + spiel_laenge / 2 + laenge_hinten);
        abstandshalter(x, front_z - spiel_laenge / 2 - laenge_vorne, front_z - spiel_laenge / 2);
    }
}

// Druckausrichtung: Schlitten mit der Oberseite aufs Bett (Füße nach oben),
// Stütze mit der Amp2-Anlagefläche aufs Bett.
if (teil == "schlitten") multmatrix([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, oben_y], [0, 0, 0, 1]]) schlitten();
else if (teil == "stuetze") multmatrix([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, amp_rueck_x], [0, 0, 0, 1]]) stuetze();
else if (teil == "huelsen") { for (i = [0:3]) translate([i * (huelse_d + 4), 0, 0]) huelse(); }
else if (teil == "abstandshalter") {
    // alle 4 mit der Deckplatte aufs Bett, nebeneinander
    for (i = [0:1], j = [0:1]) translate([i * 16, j * (laenge_vorne + 4), 0])
        multmatrix([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, oben_y], [0, 0, 0, 1]])
            translate([-nut_x[0], 0, -(j == 0 ? rueck_z : front_z - laenge_vorne)])
                abstandshalter(nut_x[0], j == 0 ? rueck_z : front_z - laenge_vorne, j == 0 ? rueck_z + laenge_hinten : front_z);
}
else {
    translate([0, 0, verschub]) { color("#e07b39") schlitten(); color("#3f6fb0") stuetze(); color("#c9c9c9") huelsen_einbau(); }
    color("#5aa469") abstandshalter_alle();
}
