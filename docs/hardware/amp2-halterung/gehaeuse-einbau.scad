// Einbauprüfung im OwlBox-Gehäuse. Braucht die aus OWLBOX.step exportierten teil0..5.stl und
// asm.scad (= aufbau-modell.scad in module asm(){...} verpackt) im selben Ordner.
use <asm.scad>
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
    color("#151515") translate([-52,-42,-72]) { translate([-13,-12,0]) cube([26,24,3]); translate([0,0,3]) cylinder(d=20,h=12,$fn=40); translate([0,0,15]) cylinder(d1=12,d2=6,h=12,$fn=30); }
    // Winkelstecker auf der Hohlbuchse oben am Amp2 (Buchse bei x=45, y=6.5, z=-36)
    color("#c0c4c8") translate([45,6.5,-36]) rotate([-90,0,0]) cylinder(d=5.5,h=6,$fn=20);
    color("#151515") translate([45,12.5,-36]) { rotate([-90,0,0]) cylinder(d=11,h=14,$fn=30); translate([0,9,0]) rotate([0,-90,0]) cylinder(d=11,h=20,$fn=30); }
    color("#151515") translate([25,21.5,-36]) rotate([0,-90,0]) cylinder(d=9,h=28,$fn=24);    // Stecker des Kabels
    color("#111") hull() { translate([-3,21.5,-36]) sphere(d=4); translate([-20,10,-45]) sphere(d=4); }
    color("#111") hull() { translate([-20,10,-45]) sphere(d=4); translate([-52,-42,-45]) sphere(d=4); }
}

// RC522 (60 x 39 mm) unter dem Quadrat im Deckel, in den Führungen bei x = +-20; Stiftleiste nach hinten
module rfid() {
    color("#1f4fa8") translate([-19.5,61.5,-30]) cube([39,1.6,60]);
    color("gold") for (i=[0:7]) translate([-8.9+i*2.54,52.5,-27.5]) cube([0.64,9,0.64]);
    color("#111") translate([-10.5,40,-29]) cube([21,12.5,3]);
}
module lsp() {
    color("#222") difference(){ translate([-34,-34,-4]) cube([68,68,4]); translate([0,0,-5]) cylinder(d=60,h=6,$fn=60); }
    color("#b27a5c") translate([0,0,-14]) cylinder(d1=30,d2=60,h=10,$fn=60);
    color("#333") translate([0,0,-44]) cylinder(d=56,h=30,$fn=60);
}
z_edge = -22;
module scene() {
    for(i=[0:5]) if(show[i]) color(cols[i], i<=2 ? alpha : 1) import(str("teil",i,".stl"));
    for (x=[-38,38]) translate([x,26,60]) lsp();
    display();
    power();
    rfid();
    multmatrix([[0,1,0,18],[0,0,1,-56.4],[1,0,0,-58],[0,0,0,1]]) asm();
}
rotate([90,0,0]) scene();
