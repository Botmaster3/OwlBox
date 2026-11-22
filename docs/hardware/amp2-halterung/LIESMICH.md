# Schlitten-Rahmen und Amp2-Stütze (aktuell)

Pi 5 (mit GeeekPi-Kühler und Alu-Platte), Nano HAT Hacker und der hochkant stehende Amp2
sitzen als eine Einheit auf einem **Schlitten**, der in den beiden T-Nuten am Gehäuseboden
läuft und von hinten eingeschoben wird (Rückplatte vorher abnehmen). Der Schlitten ist ein
offener **Rahmen** (zwei Längsholme über den Nuten, drei Querstege, 5,5 mm stark). Holme und Füße
reichen über die ganze Nut von der Rückwand bis zur Frontplatte (119,4 mm), die früheren
Abstandshalter sind angeformt – ein Bauteil, der Schlitten steht ohne Zusatzteile fest.
Pi und Amp2 sitzen 21 mm links der ursprünglichen Lage, weg vom Display: vor dem 40-pol.
DuPont-Stecker am Amp2 sind so ca. 28 mm Platz bis zur Display-Rückseite, und die Netzteilbuchse
kann wieder **unten** in der Rückwand sitzen (von hinten gesehen links). Die Alu-Platte des Kühlers
liegt nicht auf, sondern sitzt auf vier **Distanzhülsen** 6 mm über dem Rahmen, darunter ist Luft.

![Schlitten und Stütze](schlitten-vorschau.png)

| Datei | Inhalt |
|---|---|
| `schlitten.scad` | Konstruktion aller Teile (Maße oben in der Datei) |
| `schlitten.stl` | Teil 1: Rahmen, druckfertig ausgerichtet (Oberseite aufs Bett) |
| `amp2-stuetze.stl` | Teil 2, druckfertig ausgerichtet (Amp2-Anlagefläche aufs Bett) |
| `nhh-huelsen.stl` | 2 Hülsen Ø 5,8 / 2,7 × 3,3 mm zwischen Stahlbügel A des GeeekPi-Kühlers und dem Nano HAT Hacker |
| `distanzhuelsen.stl` | Teil 4: 4 Distanzhülsen Ø 7 × 6 mm zwischen Rahmen und Alu-Platte |
| `pi-abstandshalter.stl` | Teil 5: 4 Abstandshalter Ø 6 / 2,8 × 7 mm auf dem Pi, ersetzen die Kupfersäulen des GeeekPi-Kits |

**Material/Druck:** PETG oder ASA, 4 Wände, 30–40 % Füllung, keine Stützen nötig.

**Schrauben/Teile:**
- **Pi: von unten ganz durchgeschraubt.** Die Kupfersäulen des GeeekPi-Kits entfallen, an ihrer Stelle
  sitzen 4 gedruckte Abstandshalter (Teil 5, 7 mm hoch wie die Säulen). Jede Schraube geht von unten durch
  Rahmen, Distanzhülse, Alu-Platte, Pi, Abstandshalter und Stahlbügel, der Kopf sitzt in einer 2,8 mm
  tiefen Senkung (Ø 5 mm) ganz im Rahmen.
  - **GPIO-Seite:** 2 × **M2,5 × 35 Zylinderkopf** (ISO 4762 / DIN 912), zusätzlich durch Hülse und
    Nano HAT Hacker, oben eine **flache Sechskantmutter M2,5** (DIN 934, 2 mm). Klemmlänge 29,1 mm, es
    bleiben ca. 4 mm Überstand; am USB-Ende ist darüber nur 0,3 mm Luft zu den Kühlrippen, also nicht länger.
  - **Gegenseite:** 2 × **M2,5 × 30 Zylinderkopf**, oben auf Stahlbügel B die Rändelmuttern aus dem Kit
    (Klemmlänge 25 mm, knapp 5 mm Gewinde in der Rändelmutter).
  - Die Muttern nur handfest anziehen, die gedruckten Abstandshalter tragen, quetschen aber nicht beliebig.
- 2 × **M3 × 8 Zylinderkopf** für die Amp2-Stütze: von unten durch die beiden Querstege (Kopf in einer
  3,2 mm tiefen Senkung versenkt, wie beim Pi) in den 6 mm starken Fuß der Stütze. Der Fuß hat 2,5-mm-
  Kernlöcher, die Schrauben schneiden ihr Gewinde selbst. Mit `stuetze_befestigung = "einschmelz"`
  gibt es stattdessen Bohrungen für Einschmelzmuttern M3 im Fuß. Die beiden M3-Löcher sitzen 2,5 mm
  aus der Fußmitte Richtung Pi (`stuetze_versatz`); Rahmen und Stütze aus einem älteren Druck passen
  deshalb nicht zusammen, beide neu drucken.
- **Wannenstecker WSC40** (40-pol., 90°, RM 2,54) **oben** auf dem Nano HAT Hacker (Seite weg vom Pi),
  im äußeren Lochfeld, Steckseite nach außen zum Amp2, gelötet auf der Unterseite. **Nicht von unten
  einlöten:** Der Nano HAT Hacker verbindet seine beiden Lochfelder 1:1, von unten eingelötet kommen die
  beiden Stiftreihen am Amp2 vertauscht an (Amp2-Pin 2 mit 5 V landet auf Pi-Pin 1 = 3,3 V). Genau das
  hat einen Pi 5 zerstört. Kodiernut und Dreieck auf der Wanne taugen nicht zur Orientierung, nur die
  Messung unten. Die 2×20-Buchse des Amp2 steckt bis zum Boden in der Wanne, mittig (sie hat in der Wanne
  seitlich Spiel, Spalte 1 auf Spalte 1). Maße der Wanne im Modell angenommen (8,9 hoch, 9,0 tief,
  Steckweg 6,5), bitte nachmessen. Durch die Lage oben steht der Amp2 9,7 mm höher als früher
  gezeichnet (`wanne_oben = true` in `schlitten.scad`), Stütze und Adern sind darauf ausgelegt.
  Die unteren Amp2-Löcher liegen vor der Wanne und bleiben frei.
- 2 × M2,5 × 6 Zylinderkopf (normale Maschinenschrauben) für den Amp2, nur in die **oberen** Löcher. Die Pfosten stehen neben der
  Wanne, der Querriegel oben hat Kernlöcher (2,2 mm), die Schrauben schneiden ihr Gewinde beim ersten Eindrehen selbst – langsam
  eindrehen, nicht überdrehen. **Vorher anprobieren:** Amp2 in den Wannenstecker stecken und prüfen,
  ob seine Löcher über den Bohrungen stehen; weicht die Höhe ab, `amp_hoehe_korr` in der `.scad`
  anpassen (+ = höher) und die Stütze neu drucken. Alternativen über `befestigung`:
  `"einschmelz"` (Einschmelzmuttern M2,5, Bohrung 3,6 mm, dann M2,5 × 5) oder `"langloch"`
  (Langlöcher ±1,5 mm für selbstschneidende Schrauben).

**Passung der Füße:** Hals 5,6 mm im 6-mm-Schlitz, Kopf unter den Lippen mit 45°-Schräge.
Klemmt es, `hals_b` / Kopfmaße in der `.scad` um 0,1–0,2 mm verkleinern.

**Lage in Längsrichtung:** Die Nuten sind innen 120 mm lang (Rückwand bis Frontplatte). Holme und
Füße des Schlittens laufen über diese ganze Länge (je 0,3 mm Luft), die Querstege mit dem Pi sitzen
5 mm vor der Rückwand. Für eine andere Lage `abstand_hinten` in der `.scad` ändern.

## Pflicht vor dem ersten Einschalten

Jedes Mal, wenn Wannenstecker, Nano HAT Hacker, Amp2 oder DuPont-Stecker neu gelötet oder gesteckt
wurden. **Der Pi ist dabei nicht eingesteckt.** Der Amp2 versorgt den Pi über Pin 2/4 – ein vertauschter
Kontakt legt 5 V auf Pins, die nur 3,3 V vertragen.

1. **Durchgang ohne Strom.** Nano HAT Hacker mit gerader Buchse, Wannenstecker und eingestecktem Amp2,
   ohne Pi, ohne Netzteil, DuPont-Stecker ab. Von der Buchse unten am Nano HAT Hacker (Pi-Seite) zu den
   durchgehenden Stiften vorn am Amp2 messen:
   - muss piepen: 1→1, 2→2, 3→3, 6→6, 12→12, 35→35, 39→39, 40→40
   - darf nicht piepen: 1→2, 2→1, 3→4 (Reihen vertauscht), 1→3, 40→38 (Spalte versetzt), 2→40 (gedreht)
   - an der Buchse (Pi-Seite) darf nicht piepen: 1–2, 1–3, 2–6, 1–6, 5–6, 2–11, 2–17
     (2–4 piept, beides 5 V; 1–17 piept, beides 3,3 V). Lötstellen mit der Lupe auf Zinnbrücken prüfen.
2. **Spannung ohne Pi.** Netzteil an die Hohlbuchse des Amp2, Pi weiterhin nicht eingesteckt, schwarze
   Messspitze an Pin 6 der Buchse (Pi-Seite): Pin 2 und 4 etwa 5,0–5,2 V, an keinem anderen Pin 5 V,
   alle Signal-Pins unter 3,6 V. Dann Netzteil ab.
3. **DuPont-Stecker** (mit Adern) erst danach aufstecken und Schritt 2 wiederholen. Von der Display-Seite
   auf den Stecker am Amp2 gesehen: ungerade Pins oben, gerade unten, Pin 1/2 rechts (zur Rückwand).
   Die 3,3-V-Ader des RC522 muss 0 V zeigen (ohne Pi gibt es keine 3,3 V), die Display-5-V-Ader 5 V.
4. **Nie gleichzeitig** USB-C am Pi und Netzteil am Amp2.

Erst danach den Pi aufstecken und einschalten.

Einbau: Schlitten mit Pi und Amp2 von hinten bis an die Frontplatte schieben, dann die Rückwand
anschrauben. Die Rückwand hält den Schlitten.

![Schlitten in der Nut](schlitten-abstandshalter.png)

**Einbaulage (aus der Einbauprüfung `gehaeuse-einbau.scad`):** Pi längs, GPIO-Kante nach
rechts (Display-Seite), 21 mm nach links versetzt, USB/LAN nach vorne; Amp2 hochkant hinten rechts, Bauteilseite zum
Display. Netzteil über die Einbaubuchse in der Rückwand und den Winkelstecker auf der
Hohlbuchse des Amp2. Die Rückwand (aus `owlbox_bambustudio2.3mf`) sitzt mit der Buchse **unten**
(von hinten gesehen links, von vorn rechts unten); das Kabel läuft rechts neben dem Amp2 hoch zum
Winkelstecker, dessen Abgang zur Display-Seite zeigt.

---

# Ältere Variante: freistehende Halterung (überholt)

Der HiFiBerry Amp2 steckt über eine gewinkelte 2×20-Buchse auf dem Pi 5 und
steht senkrecht neben der Header-Kante des Pi. Diese Halterung trägt ihn an
seinen vier Befestigungslöchern. Die Buchse und ihre Beinchen stellen nur den
Kontakt her und tragen nichts.

![Vorschau: links von vorne, rechts von hinten](vorschau.png)

Grau und durchsichtig sind nur zur Orientierung eingezeichnet: die
Amp2-Platine und die Pi-Platine.

## Dateien

| Datei | Inhalt |
|---|---|
| `amp2_halterung.scad` | Konstruktion für OpenSCAD, alle Maße oben in der Datei |
| `amp2_halterung.stl` | Druckdatei mit den Standardmaßen |

## Vor dem Drucken nachmessen

Die drei Werte unter „Am eigenen Aufbau messen“ hängen von deinem Gehäuse und
der gewinkelten Buchse ab. Stecke den Amp2 dafür auf und stütze ihn kurz mit
der Hand:

1. `amp_rueckseite_y`: Abstand von der Pi-Platinenkante zur Rückseite der
   Amp2-Platine (Standard 9 mm)
2. `loch_unten_z`: Höhe der Mitte der unteren Amp2-Löcher über dem
   Gehäuseboden (Standard 16 mm)
3. `amp_versatz_x`: um wie viel der Amp2 seitlich gegenüber dem Pi versetzt
   ist (Standard 0, also bündig)

Werte in der `.scad`-Datei eintragen und neu exportieren:

    openscad -o amp2_halterung.stl amp2_halterung.scad

Kleine Messfehler sind kein Problem. Alle Löcher sind Langlöcher: ±2 mm
in der Höhe beim Amp2, ±3 mm nach innen und außen bei der Bodenplatte.

## Drucken

- PETG oder ASA. PLA kann neben dem warmen Pi und Verstärker weich werden.
- Auf der Rückseite liegend drucken, also mit der flachen Seite der Stützen,
  die zum Pi zeigt, auf dem Druckbett. So laufen die Schichten entlang der
  Stützen, und sie brechen nicht an den Schichtgrenzen.
- 4 Wände, 30–40 % Füllung, Stützmaterial nicht nötig.

## Zusammenbau

1. Gewinkelte Buchse auf den Pi stecken (Pi aus!). Mit dem Multimeter prüfen,
   welche Beinchen zu Pi-Pin 1, 2 und 6 gehören.
2. Amp2 auf die Beinchen stecken, sein Pin 1 auf das Beinchen von Pi-Pin 1.
   Die Bauteilseite zeigt nach außen.
3. Halterung von hinten anschieben, sodass die Stützen an der Rückseite des
   Amp2 anliegen.
4. Amp2 mit 4 × M2,5-Schrauben von vorne an den Stützen festschrauben.
   Die Löcher sind für selbstschneidende Schrauben ausgelegt (2,2 mm Kernloch).
   Für Einschmelzmuttern `schraube_amp = 3.6` setzen.
5. Bodenplatte mit 2 × M3 am Gehäuseboden festschrauben.
6. Vor dem ersten Einschalten noch einmal Pin 2 (5 V) und Pin 6 (GND) vom
   Pi bis zum Amp2 durchmessen.

## Maße des Amp2

Nach der HAT-Norm: Platine 65 × 56,5 mm, Löcher 58 × 49 mm, jeweils 3,5 mm
vom Rand. Das HiFiBerry-Datenblatt nennt keine Maße. Bitte am eigenen Board
nachmessen und bei Abweichung `loch_abstand_x`/`loch_abstand_z` anpassen.
