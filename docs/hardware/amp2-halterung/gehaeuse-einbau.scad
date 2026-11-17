// Einbauprüfung im OwlBox-Gehäuse. Braucht die aus OWLBOX.step exportierten teil0,2..5.stl,
// rueckwand3mf.stl (Rückwand aus owlbox_bambustudio2.3mf) und asm2.scad (= aufbau-modell.scad in module asm(){...}) im selben Ordner.
use <asm2.scad>
use <schlitten.scad>
include <kabel.scad>
// Rückwand aus owlbox_bambustudio2.3mf, so montiert, dass die Buchse oben sitzt
module rueckwand() multmatrix([[1,0,0,0],[0,-1,0,0],[0,0,-1,-66],[0,0,0,1]]) import("rueckwand3mf.stl");
cols=["#c9b48a","#3a6ea5","#d94f3d","#8fbf6a","#8fbf6a","#e0b84a"];
show=[1,1,1,1,1,1]; alpha=0.35;

// Waveshare 5-DSI-TOUCH-A hochkant im Seitenkanal rechts: 129 (Y) x 72,8 (Z) x 7,8 (X), Rückseite bei x=77,
// auf der Rückseite Befestigungsdome/Stecker bis 5 mm nach innen (x 72..77)
module display() {
    color("#111") translate([77,-64.5,-36.4]) cube([7.8,129,72.8]);
    color("#2d6cdf",0.35) translate([72,-46.5,-30.5]) cube([5,93,61]);      // Bereich der Dome (93 x 61)
    color("#e8e8e8") translate([72,-12,-24]) cube([5,30,9]);                 // Power- und DSI-Stecker
}

// Einbaubuchse hinten (Loch D22 bei x=-52, y=-42) + 20-cm-Kabel + Winkelstecker am Amp2
module power() {
    // Einbaubuchse in der Rückwand (3MF, um 180° gedreht): Loch D22 oben links von vorn (x=-52,4, y=42,4)
    color("#151515") translate([-52.4,42.4,-72]) { translate([-13,-12,0]) cube([26,24,3]); translate([0,0,3]) cylinder(d=20,h=12,$fn=40); translate([0,0,15]) cylinder(d1=12,d2=6,h=12,$fn=30); }
    // Winkelstecker auf der Hohlbuchse oben am Amp2 (Buchse bei x=45, y=6.5, z=-31.5)
    translate([0,8.5,4.5]) {
    color("#c0c4c8") translate([45,6.5,-36]) rotate([-90,0,0]) cylinder(d=5.5,h=6,$fn=20);
    color("#151515") translate([45,12.5,-36]) { rotate([-90,0,0]) cylinder(d=11,h=14,$fn=30); translate([0,9,0]) rotate([0,-90,0]) cylinder(d=11,h=20,$fn=30); }
    color("#151515") translate([25,21.5,-36]) rotate([0,-90,0]) cylinder(d=9,h=28,$fn=24);
    }
}

// RC522 (60 x 39 mm) unter dem Quadrat im Deckel, in den Führungen bei x = +-20; Stiftleiste nach hinten
module rfid() {
    color("#1f4fa8") translate([-19.5,61.5,-30]) cube([39,1.6,60]);
    color("gold") for (i=[0:7]) translate([-8.9+i*2.54,52.5,-27.5]) cube([0.64,9,0.64]);
    color("#111") translate([-10.5,40,-29]) cube([21,12.5,3]);
}

// KY-040 hinter dem mittleren Loch (Achse D7 bei x=0, y=-38). Platine senkrecht (32 mm entlang Y,
// 19 mm entlang X), Befestigungslöcher an der Längsseite bei x=+7,8 (y=-45 / -31), Stiftleiste oben, Stifte nach oben
module ky040() {
    color("#151515") translate([-9.7,-54,47.4]) cube([19,32,1.6]);
    color("#2aa198") translate([-6,-44,49]) cube([12,12,2]);
    color("#c0c4c8") translate([-6,-44,51]) cube([12,12,4.5]);
    color("#c0c4c8") translate([0,-38,55.5]) cylinder(d=7,h=4.5,$fn=24);
    color("#c0c4c8") translate([0,-38,60]) cylinder(d=6,h=16,$fn=24);
    color("gold") for (i=[-2:2]) translate([i*2.54-0.32,-22,49.4]) cube([0.64,8,0.64]);
    color("#111") translate([-6.5,-14,47.6]) cube([13,14,4]);
}

// Cherry-MX-Taster hinter den äußeren Löchern (D24 bei x=+-37, y=-38): Körper 14 x 14 x 14, Stößel 4 mm nach vorn
module mx() {
    color("#e8e8e8") translate([-7,-7,44]) cube([14,14,11]);
    color("#cfd8dc",0.8) translate([-6,-6,55]) cube([12,12,3]);
    color("#3aa0d8") translate([-3,-2,58]) cube([6,4,4]);
    color("gold") for (p=[[-3.8,2.5],[2.5,5]]) translate([p[0],p[1]-7,40.7]) cube([0.8,0.8,3.3]);
}

// Schlitten (Vorschlag): 3 mm Platte auf den Schienenlippen (y -59..-56), Füße in beiden T-Nuten
module sled() {
    color("#e07b39",0.9) translate([-40,-59,-60]) cube([80,3,90]);
    color("#e07b39",0.9) for (x=[-28.7,28.3]) translate([x-2.8,-64.5,-60]) cube([5.6,5.5,90]);
}
module lsp() {
    color("#222") difference(){ translate([-34,-34,-4]) cube([68,68,4]); translate([0,0,-5]) cylinder(d=60,h=6,$fn=60); }
    color("#b27a5c") translate([0,0,-14]) cylinder(d1=30,d2=60,h=10,$fn=60);
    color("#333") translate([0,0,-44]) cylinder(d=56,h=30,$fn=60);
}
z_edge = -22;
module scene() {
    for(i=[0:5]) if(show[i]) color(cols[i], i<=2 ? alpha : 1) { if (i==1) rueckwand(); else import(str("teil",i,".stl")); }
    for (x=[-37,37]) translate([x,25,70.5]) lsp();   // in der Tasche der Frontplatte, an den Augenring geschraubt
    display();
    power();
    rfid();
    ky040();
    kabelwege();
    translate([0,0,4.5]) { color("#e07b39") schlitten(); color("#3f6fb0") stuetze(); color("#c9c9c9") huelsen_einbau(); }
    color("#2fa84f") abstandshalter_alle();
    for (x=[-37,37]) translate([x,-38,0]) mx();
    translate([0,0,4.5]) multmatrix([[0,1,0,18],[0,0,1,-38.9],[1,0,0,-58],[0,0,0,1]]) asm();
}
rotate([90,0,0]) scene();
