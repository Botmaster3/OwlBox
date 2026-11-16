// Anschauungsmodell (nicht maßhaltig): Pi 5 + Kühler + Winkeladapter + Amp2 hochkant
// X entlang Pi-Kante, Y nach außen (0 = Pi-Kante), Z nach oben (0 = Pi-Platine oben)
$fn = 24;
pitch = 2.54;
hx0 = 7.1;               // erster Header-Pin in X

module pins_row(n, len, dir) { for (i = [0:n-1]) translate([hx0 + i*pitch, 0, 0]) rotate(dir) cube([0.64, 0.64, len], center=false); }

// Gehäuseboden
color("#cfd3d6") translate([-10, -66, -9]) cube([110, 120, 2]);
// Pi-Abstandshalter
color("#b08d3c") for (x=[3.5,61.5], y=[-3.5,-52.5]) translate([x,y,-7]) cylinder(d=5, h=5.4);
// Pi 5 Platine
color("#1f7a3e") translate([0,-56,-1.6]) cube([85,56,1.6]);
// USB/LAN-Block
color("#c9ccd0") translate([70,-53,0]) cube([17,50,15]);
// Pi-Header-Sockel + Stifte
color("#202020") translate([hx0-1.27,-6.04,0]) cube([20*pitch,5.08,2.5]);
color("gold") for (i=[0:19], r=[0,1]) translate([hx0+i*pitch-0.32,-3.5-1.27+r*pitch-0.32,0]) cube([0.64,0.64,8.5]);

// Kühler (GeeekPi, vereinfacht)
color("#d9dcdf") translate([20,-50,8]) cube([42,42,16]);
color("#303030") translate([22,-48,24]) cube([38,38,10]);
color("#b06a2c") for (i=[0:3]) translate([18,-44+i*9,14]) rotate([0,90,0]) cylinder(d=4,h=4);

// --- Adapter: gerade Buchse auf dem Pi, Lochraster, gewinkelte Stiftleiste ---
color("#151515") translate([hx0-1.27,-6.04,2.5]) cube([20*pitch,5.08,8.5]);      // gerade 2x20-Buchse
color("#c7a165") translate([2,-8,11]) cube([60,12.5,1.6]);                       // Lochraster
color("#151515") translate([hx0-1.27,1.0,12.6]) cube([20*pitch,2.5,5.08]);       // gewinkelte Stiftleiste (Körper)
color("gold") for (i=[0:19], r=[0,1]) translate([hx0+i*pitch-0.32,3.5,12.6+1.27+r*pitch-0.32]) cube([0.64,6,0.64]);

// --- Amp2 hochkant ---
ampY = 13.0;          // Rückseite Amp-Platine
ampZ0 = 15.1 - 3.5;   // Unterkante
color("#151515") translate([hx0-1.27,ampY-8.5,12.6]) cube([20*pitch,8.5,5.08]); // Buchse auf der Rückseite
color("#1a1a1a") translate([0,ampY,ampZ0]) cube([65,1.6,56.5]);                 // Platine
// Bauteile vorne
color("#2d2d2d") for (p=[[18,38],[26,38],[50,24],[57,24]]) translate([p[0],ampY+1.6,ampZ0+p[1]]) rotate([-90,0,0]) cylinder(d=6.3,h=11);
color("#3a3a3a") for (p=[[22,26],[34,26]]) translate([p[0],ampY+1.6,ampZ0+p[1]]) cube([9,6,9]);
color("#262626") translate([6,ampY+1.6,ampZ0+46]) cube([30,10,10]);              // Klemmleiste (Lautsprecher/Strom)
color("#444") translate([38,ampY+1.6,ampZ0+46]) cube([10,12,9]);                 // Hohlbuchse
// durchgehende Stifte vorne
color("gold") for (i=[0:19], r=[0,1]) translate([hx0+i*pitch-0.32,ampY+1.6,12.6+1.27+r*pitch-0.32]) cube([0.64,7,0.64]);
// DuPont-2x20-Gehäuse mit Adern
color("#101010") translate([hx0-1.27,ampY+3,12.6]) cube([20*pitch,14,5.08]);
wcol = ["#d63a2f","#2a2a2a","#ee8a1c","#e8c31a","#2f9a4c","#2f6fd1","#8a4fc4","#f4f4f0","#8d9290"];
for (k=[0:8]) color(wcol[k]) hull() {
    translate([10+k*5, ampY+17, 14.5]) sphere(d=1.4);
    translate([10+k*5, ampY+24, 8]) sphere(d=1.4);
}
for (k=[0:8]) color(wcol[k]) hull() {
    translate([10+k*5, ampY+24, 8]) sphere(d=1.4);
    translate([30+k*1.6, ampY+40, -6]) sphere(d=1.4);
}

// --- Halterung (blau) ---
color("#3f6fb0") {
    for (x=[3.5,61.5]) translate([x-3.5,ampY-6,-7]) cube([7,6,ampZ0+56.5+7]);
    translate([0,ampY-6,ampZ0+56.5-6]) cube([65,6,6]);
    translate([0,ampY-6,-7]) cube([65,40,3]);
}
