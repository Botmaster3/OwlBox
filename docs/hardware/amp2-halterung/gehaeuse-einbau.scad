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
    multmatrix([[0,1,0,6],[0,0,1,-56.4],[1,0,0,-58],[0,0,0,1]]) asm();
}
rotate([90,0,0]) scene();
