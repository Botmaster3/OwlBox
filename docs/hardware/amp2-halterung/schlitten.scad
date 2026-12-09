// OwlBox – Schlitten für die Bodenschienen + Stütze für den hochkant stehenden Amp2
//
// Koordinaten wie im Gehäuse-STEP (OWLBOX.step): X quer (+X = Display-Seite rechts),
// Y hoch (Boden innen bei -65,2), Z Tiefe (+Z = vorne/Augen, Rückplatte innen bei -60).
//
// Teil 1 „schlitten“: offener Rahmen, der mit zwei T-Füßen in den Bodennuten läuft (Nut-Mitten
//   x = -28,7 / +28,3; Schlitz 6 mm, Kopfraum 11,6 mm): zwei Längsholme über den Nuten und drei
//   Querstege. Holme und Füße laufen über die ganze Nut von der Rückwand bis zur Frontplatte
//   (die früheren Abstandshalter sind angeformt), so steht der Schlitten ohne Zusatzteile fest. Die Alu-Platte des GeeekPi-Kühlers mit dem Pi 5 (Pi längs, GPIO-Kante nach rechts)
//   sitzt auf vier Distanzhülsen (Teil 4) über den Querstegen, darunter bleibt Luft. Verschraubung
//   von unten mit Zylinderkopfschrauben M2,5 (Kopf versenkt) ganz durch: Steg, Hülse, Alu-Platte, Pi,
//   gedruckter Abstandshalter (Teil 5, statt der Kupfersäulen), Stahlbügel und auf der GPIO-Seite
//   Hülse + Nano HAT Hacker; oben je eine Mutter.
// Teil 2 „stuetze“: zwei Pfosten + Querstrebe, an denen der Amp2 (65 x 56) mit 4 x M2,5
//   festgeschraubt wird (normale Schrauben schneiden ihr Gewinde selbst, wahlweise Einschmelzmuttern), Fuß mit 2 x M3 von unten durch die Querstege des Rahmens verschraubt (Gewinde selbstschneidend im Fuß).
//
// Ausgabe: openscad -D 'teil="schlitten"' -o schlitten.stl schlitten.scad
//          openscad -D 'teil="stuetze"'   -o amp2-stuetze.stl schlitten.scad
//          openscad -D 'teil="huelsen"'        -o distanzhuelsen.stl schlitten.scad
//          openscad -D 'teil="nhh_huelsen"'    -o nhh-huelsen.stl schlitten.scad
//          openscad -D 'teil="pi_abstand"'     -o pi-abstandshalter.stl schlitten.scad
//          teil="alles" zeigt alles in Einbaulage.
//
// Mit abstand_hinten wird die Lage des Pi in Längsrichtung eingestellt; Holme und Füße reichen
//   immer über die ganze Nut (früher getrennte Abstandshalter, jetzt angeformt).

teil = "alles";          // "schlitten" | "stuetze" | "huelsen" | "nhh_huelsen" | "pi_abstand" | "alles"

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
pi_versatz = -21;        // Pi und Amp2 nach links, weg vom Display (Platz für den 40-pol. Stecker,
                         // Einbaubuchse wieder unten rechts von vorn / unten links von hinten)
platte_x = [-41 + pi_versatz, 44];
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
holm_rechts = [23.3, 33.3]; // rechter Holm über der rechten Nut
huelse_d = 7;            // Außendurchmesser der Distanzhülsen
alu_d = 7;               // Dicke der GeeekPi-Alu-Platte (Armor-Unterteil)
pcb_d = 1.6;             // Pi-Platine
abstand_h = 7;           // gedruckte Abstandshalter auf dem Pi (= Höhe der Kupfersäulen)
abstand_d = 6;           // Außendurchmesser (Pi-Sperrfläche um die Löcher: Ø 6)
buegel_d = 0.7;          // Stahlbügel A/B des Kühlers
nhh_stapel = 3.3 + 0.8;  // GPIO-Seite: Hülse + Nano HAT Hacker

/* [Pi 5 (längs), wie in der Einbauprüfung] */
// Pi-Löcher im Gehäuse: X = 18 - (3,5 | 52,5), Z = -58 + (3,5 | 61,5)
pi_loch_x = [14.5 + pi_versatz, -34.5 + pi_versatz];
pi_loch_z = [-54.5, 3.5];
schraube_pi = 2.8;       // Durchgang M2,5
senk_d = 5.2;            // Senkkopf M2,5 (nicht mehr benutzt)
zk_d = 5.0;              // Senkung für Zylinderkopf M2,5 (ISO 4762: Kopf 4,5 x 2,5)
zk_h = 2.8;              // Tiefe der Senkung von unten

/* [Amp2-Stütze] */
amp_rueck_x = 39.12 + pi_versatz;  // Rückseite der Amp2-Platine (Buchse steckt bis zum Boden der Wanne)
amp_loch_z = [-54.5, 3.5];
wanne_oben = true;       // Wannenstecker oben auf dem Nano HAT Hacker (so eingebaut), false = von unten
wanne_hub = wanne_oben ? 8.9 + 0.8 : 0;   // so viel höher steht der Amp2 dann (Wannenhöhe + Platine NHH)
amp_loch_y = [-40.81 + wanne_hub, 8.14 + wanne_hub];   // untere / obere Löcher
amp_oben_y = 11.59 + wanne_hub;
pfosten_d = 6;           // Dicke in X (hinter dem Amp2)
wanne_z = [-55.98, 4.98];   // Wannenstecker 40-pol. in Längsrichtung (60,96 lang, ohne Verschub)
pfosten_z = [wanne_z[0] - 3.5, wanne_z[1] + 3.5];   // Pfostenmitten neben der Wanne
pfosten_breite = 5;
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
flansch_x0 = 24 + pi_versatz;      // Flansch reicht von hier bis zur Amp2-Rückseite
flansch_d = 6;           // Fuß der Stütze (Gewinde der M3-Schrauben von unten)
m3_insert = 4.0;         // Bohrung für Einschmelzmutter M3 (nur bei stuetze_befestigung = "einschmelz")
stuetze_befestigung = "schneiden"; // "schneiden": M3 schneidet sein Gewinde selbst im Fuß der Stütze,
                                    // "einschmelz": Einschmelzmuttern M3 von unten in den Fuß
m3_kern = 2.5;           // Kernloch M3 zum Selbstschneiden
m3_kopf_d = 6.2;         // Senkung für Zylinderkopf M3 (Kopf 5,5 x 3) von unten im Quersteg
m3_kopf_h = 3.2;
m3_durch = 3.4;
stuetze_versatz = -2.5;  // M3-Löcher aus der Fußmitte Richtung Pi verschoben (Wunsch nach der Anprobe)
stuetze_x = (flansch_x0 + amp_rueck_x) / 2 + stuetze_versatz; // M3-Schrauben von unten durch die Querstege in den Fuß der Stütze
// 2. Anprobe (09.12.2026): Stütze 2 mm weiter Richtung Display. Der gedruckte Schlitten bleibt,
// seine M3-Löcher (stuetze_x) ändern sich nicht. In der Stütze liegen die M3-Löcher damit 2 mm
// weiter Richtung Pi; der Fuß bleibt auf der Pi-Seite bei flansch_x0, wird also 2 mm länger
// (sonst nur 1,8 mm Wand neben dem Loch).
stuetze_korr = 2;
amp_anlage_x = amp_rueck_x + stuetze_korr;   // Anlagefläche der Stütze am Amp2
stuetze_schrauben_z = [-54.5, 3.5]; // = Lage der Querstege

$fn = 36;
oben_y = lippe_y + platte_d;   // Oberkante Schlitten = Unterkante Alu-Platte
verschub = abstand_hinten - (platte_z[0] - rueck_z);   // Verschiebung gegenüber der Zeichnung
laenge_hinten = abstand_hinten - spiel_laenge;
laenge_vorne = front_z - (platte_z[1] + verschub) - spiel_laenge;
hub = luft + platte_d - 3;                             // Pi und Amp2 sitzen so viel höher als ursprünglich gezeichnet
amp_oben = amp_oben_y + hub;
amp_loecher_y = [for (y = amp_loch_y) y + hub + amp_hoehe_korr];
klemm_b = platte_d - zk_h + luft + alu_d + pcb_d + abstand_h + buegel_d;   // Gegenseite bis Oberkante Bügel B
klemm_a = klemm_b + nhh_stapel;                                          // GPIO-Seite bis Oberkante Nano HAT Hacker
echo(str("Pi-Schrauben M2,5 Zylinderkopf von unten: GPIO-Seite Klemmlänge ", klemm_a, " mm -> M2,5 x 35 + Mutter, Gegenseite ", klemm_b, " mm -> M2,5 x 30 + Rändelmutter; Pi/Amp2 ", hub, " mm höher als ursprünglich"));
echo(str("Amp2-Stütze: M3-Löcher ", stuetze_x - flansch_x0, " mm von der Pi-Seite des Fußes, Fuß ", amp_anlage_x - flansch_x0, " mm breit; 2 x M3 x 8 Zylinderkopf von unten (", platte_d - m3_kopf_h, " mm Steg + ", flansch_d - 1, " mm Gewinde im Fuß)"));
echo(str("Schlitten mit angeformten Abstandshaltern: ", front_z - rueck_z - 2 * spiel_laenge, " mm lang"));

module fuss(x, z0 = platte_z[0], z1 = platte_z[1]) {
    // T-Fuß: Hals im Schlitz, Kopf unter den Lippen mit 45°-Schräge (druckbar ohne Stützen,
    // Spiel nach oben ca. 0,7 mm), Unterseite folgt der schrägen Nut
    translate([0, 0, z0]) linear_extrude(z1 - z0) polygon([
        [x - hals_b / 2, lippe_y + 0.01], [x + hals_b / 2, lippe_y + 0.01],
        [x + hals_b / 2, -61.0], [x + 4.6, -62.8], [x + 4.6, -63.4], [x + 3.0, -64.6],
        [x - 3.0, -64.6], [x - 4.6, -63.4], [x - 4.6, -62.8], [x - hals_b / 2, -61.0]]);
}

module schlitten() {
    // Holme und Füße laufen über die ganze Nut (Abstandshalter angeformt): Rückwand bis Frontplatte
    zh0 = rueck_z + spiel_laenge - verschub;
    zh1 = front_z - spiel_laenge - verschub;
    holm_l = nut_x[0] - holm_b / 2;
    difference() {
        union() {
            // Längsholme über den Nuten, volle Nutlänge
            translate([holm_l, lippe_y, zh0]) cube([holm_b, platte_d, zh1 - zh0]);
            translate([holm_rechts[0], lippe_y, zh0]) cube([holm_rechts[1] - holm_rechts[0], platte_d, zh1 - zh0]);
            for (x = nut_x) fuss(x, zh0, zh1);
            // Querstege unter den Pi-Löchern und vorne
            for (z = pi_loch_z) translate([platte_x[0], lippe_y, z - steg_b / 2]) cube([holm_rechts[1] - platte_x[0], platte_d, steg_b]);
            translate([holm_l, lippe_y, platte_z[1] - steg_b]) cube([holm_rechts[1] - holm_l, platte_d, steg_b]);
            // Augen um die Pi-Löcher
            for (x = pi_loch_x, z = pi_loch_z) translate([x, lippe_y, z]) rotate([-90, 0, 0]) cylinder(d = huelse_d + 3, h = platte_d);
        }
        // Pi-Löcher
        for (x = pi_loch_x, z = pi_loch_z) translate([x, -66, z]) rotate([-90, 0, 0]) cylinder(d = schraube_pi, h = 20);
        // Senkung von unten für den Zylinderkopf (Kopf liegt ganz im Rahmen, schleift nicht auf den Schienen)
        for (x = pi_loch_x, z = pi_loch_z) translate([x, lippe_y - 0.01, z]) rotate([-90, 0, 0]) cylinder(d = zk_d, h = zk_h);
        // Amp2-Stütze: M3 von unten durch den Quersteg, Kopf versenkt
        for (z = stuetze_schrauben_z) translate([stuetze_x, lippe_y - 1, z]) rotate([-90, 0, 0]) {
            cylinder(d = m3_durch, h = platte_d + 2);
            translate([0, 0, 1 - 0.01]) cylinder(d = m3_kopf_d, h = m3_kopf_h);
        }
        translate([-6, oben_y - 0.6, platte_z[1] - steg_b / 2]) rotate([-90, 0, 0]) linear_extrude(1) text("vorne", size = 5, halign = "center", valign = "center");
    }
}

// Distanzhülse zwischen Rahmen und Alu-Platte
module huelse() difference() { cylinder(d = huelse_d, h = luft); translate([0, 0, -1]) cylinder(d = schraube_pi + 0.2, h = luft + 2); }
module huelsen_einbau() for (x = pi_loch_x, z = pi_loch_z) translate([x, oben_y, z]) rotate([-90, 0, 0]) huelse();

module stuetze() {
    // Pfosten stehen links und rechts NEBEN dem Wannenstecker; verschraubt werden nur die oberen
    // Amp2-Löcher, unten hält die Wanne den Amp2 (die unteren Löcher liegen genau vor der Wanne).
    y_oben = amp_loecher_y[1];
    difference() {
        union() {
            for (z = pfosten_z) translate([amp_anlage_x - pfosten_d, oben_y, z - pfosten_breite / 2]) cube([pfosten_d, amp_oben - oben_y, pfosten_breite]);
            // Querriegel oben, hinter den oberen Amp2-Löchern
            translate([amp_anlage_x - pfosten_d, amp_oben - 7, pfosten_z[0] - pfosten_breite / 2]) cube([pfosten_d, 7, pfosten_z[1] - pfosten_z[0] + pfosten_breite]);
            for (z = amp_loch_z) translate([amp_anlage_x - pfosten_d, y_oben, z]) rotate([0, 90, 0]) cylinder(d = auge_d, h = pfosten_d);
            // Fuß auf den Querstegen
            translate([flansch_x0, oben_y, pfosten_z[0] - pfosten_breite / 2]) cube([amp_anlage_x - flansch_x0, flansch_d, pfosten_z[1] - pfosten_z[0] + pfosten_breite]);
            for (z = pfosten_z) hull() {
                translate([amp_anlage_x - pfosten_d, oben_y, z - 2]) cube([pfosten_d, 14, 4]);
                translate([flansch_x0, oben_y, z - 2]) cube([0.5, flansch_d, 4]);
            }
        }
        for (z = amp_loch_z) translate([amp_anlage_x + 0.01, y_oben, z]) rotate([0, -90, 0]) {
            if (einschmelz) { cylinder(d = insert_d, h = insert_l + 0.6); cylinder(d = 2.7, h = pfosten_d + 1); }
            else { cylinder(d = kern_schneiden, h = pfosten_d + 1); cylinder(d1 = 3.2, d2 = kern_schneiden, h = 0.5); }
        }
        for (z = stuetze_schrauben_z) translate([stuetze_x, oben_y - 0.01, z]) rotate([-90, 0, 0])
            cylinder(d = stuetze_befestigung == "einschmelz" ? m3_insert : m3_kern, h = flansch_d - 1);
        // Tasche im Querriegel für die Bauteile auf der Amp2-Rückseite (laut STEP bis 2,7 mm hoch)
        translate([amp_anlage_x - 3.4, amp_oben - 8, -39]) cube([3.5, 3.5 + 8 - (amp_oben - y_oben) - 1.4, 39]);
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
else if (teil == "stuetze") multmatrix([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, amp_anlage_x], [0, 0, 0, 1]]) stuetze();
else if (teil == "nhh_huelsen") {
    // 2 Hülsen zwischen Stahlbügel A des GeeekPi-Kühlers und Nano HAT Hacker (innen 2,7, außen 5,8, 3,3 lang)
    for (i = [0:1]) translate([i * 9, 0, 0]) difference() { cylinder(d = 5.8, h = 3.3, $fn = 48); translate([0, 0, -1]) cylinder(d = 2.7, h = 6, $fn = 32); }
}
else if (teil == "pi_abstand") {
    // 4 Abstandshalter zwischen Pi-Platine und Stahlbügeln (ersetzen die Kupfersäulen)
    for (i = [0:3]) translate([i * (abstand_d + 4), 0, 0]) difference() { cylinder(d = abstand_d, h = abstand_h, $fn = 48); translate([0, 0, -1]) cylinder(d = schraube_pi, h = abstand_h + 2, $fn = 32); }
}
else if (teil == "huelsen") { for (i = [0:3]) translate([i * (huelse_d + 4), 0, 0]) huelse(); }
else {
    translate([0, 0, verschub]) { color("#e07b39") schlitten(); color("#3f6fb0") stuetze(); color("#c9c9c9") huelsen_einbau(); }
}
