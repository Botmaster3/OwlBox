# Schlitten-Rahmen, Amp2-Stütze und Abstandshalter (aktuell)

Pi 5 (mit GeeekPi-Kühler und Alu-Platte), Nano HAT Hacker und der hochkant stehende Amp2
sitzen als eine Einheit auf einem **Schlitten**, der in den beiden T-Nuten am Gehäuseboden
läuft und von hinten eingeschoben wird (Rückplatte vorher abnehmen). Der Schlitten ist ein
offener **Rahmen** (zwei Längsholme über den Nuten, drei Querstege, 5,5 mm stark). Die Alu-Platte des Kühlers
liegt nicht auf, sondern sitzt auf vier **Distanzhülsen** 6 mm über dem Rahmen, darunter ist Luft.

![Schlitten und Stütze](schlitten-vorschau.png)

| Datei | Inhalt |
|---|---|
| `schlitten.scad` | Konstruktion aller Teile (Maße oben in der Datei) |
| `schlitten.stl` | Teil 1: Rahmen, druckfertig ausgerichtet (Oberseite aufs Bett) |
| `amp2-stuetze.stl` | Teil 2, druckfertig ausgerichtet (Amp2-Anlagefläche aufs Bett) |
| `distanzhuelsen.stl` | Teil 4: 4 Distanzhülsen Ø 7 × 6 mm zwischen Rahmen und Alu-Platte |
| `abstandshalter.stl` | Teil 3: 4 Abstandshalter für die Nuten (2 × hinten 4,7 mm, 2 × vorne 26,2 mm), Deckplatte aufs Bett |

**Material/Druck:** PETG oder ASA, 4 Wände, 30–40 % Füllung, keine Stützen nötig.

**Schrauben/Teile:**
- 4 × **M2,5 Zylinderkopf** (ISO 4762 / DIN 912), ca. **9 mm länger als die GeeekPi-Schrauben**
  unter der Alu-Platte (bei 10-mm-Originalschrauben also M2,5 × 20, M2,5 × 18 geht auch) – von unten
  durch Rahmen, Distanzhülse und Alu-Platte in die Messing-Abstandshalter des Kühlers. Der Kopf
  sitzt in einer 2,8 mm tiefen Senkung (Ø 5 mm) ganz im Rahmen und schleift nicht auf den Schienen.
  Die Länge der Originalschrauben am eigenen Kit messen (`schraube_alt` in der `.scad`, die passende
  Länge steht im Konsolenfenster).
- 2 × Einschmelzmutter M3 in den rechten Fuß des Schlittens (von oben), 2 × M3 × 8 für die Stütze.
- 4 × M2,5 × 6 Zylinderkopf (normale Maschinenschrauben) für den Amp2. Die Pfosten haben
  Kernlöcher (2,2 mm), die Schrauben schneiden ihr Gewinde beim ersten Eindrehen selbst – langsam
  eindrehen, nicht überdrehen. **Vorher anprobieren:** Amp2 auf die Winkelleiste stecken und prüfen,
  ob seine Löcher über den Bohrungen stehen; weicht die Höhe ab, `amp_hoehe_korr` in der `.scad`
  anpassen (+ = höher) und die Stütze neu drucken. Alternativen über `befestigung`:
  `"einschmelz"` (Einschmelzmuttern M2,5, Bohrung 3,6 mm, dann M2,5 × 5) oder `"langloch"`
  (Langlöcher ±1,5 mm für selbstschneidende Schrauben).

**Passung der Füße:** Hals 5,6 mm im 6-mm-Schlitz, Kopf unter den Lippen mit 45°-Schräge.
Klemmt es, `hals_b` / Kopfmaße in der `.scad` um 0,1–0,2 mm verkleinern.

**Lage in Längsrichtung – Abstandshalter:** Die Nuten sind innen 120 mm lang (Rückplatte bis
Frontplatte), der Schlitten 88,5 mm. Je Nut sitzt ein Abstandshalter hinter und einer vor dem
Schlitten, beide mit demselben T-Profil wie die Füße und einer 3-mm-Deckplatte in Schlittenhöhe.
So steht der Schlitten fest, ohne Schrauben im Gehäuse. Eingestellt ist ein Abstand von 5 mm
zur Rückplatte; damit ist überall Luft (USB/LAN des Pi bis zum KY-040 ca. 14 mm, bis zu den
Tastern ca. 8 mm, Amp2 bis zu den Lautsprecher-Magneten ca. 15 mm). Für eine andere Lage
`abstand_hinten` in der `.scad` ändern; die Länge der vorderen Halter rechnet sich mit (Ausgabe
im Konsolenfenster), dann `abstandshalter.stl` neu exportieren.

Einbaureihenfolge von hinten: zuerst die beiden langen Halter bis an die Frontplatte schieben,
dann den Schlitten mit Pi und Amp2, dann die beiden kurzen Halter, zuletzt die Rückplatte
anschrauben. Die Rückplatte hält alles zusammen.

![Abstandshalter in der Nut](schlitten-abstandshalter.png)

**Einbaulage (aus der Einbauprüfung `gehaeuse-einbau.scad`):** Pi längs, GPIO-Kante nach
rechts (Display-Seite), USB/LAN nach vorne; Amp2 hochkant hinten rechts, Bauteilseite zum
Display. Netzteil über die Einbaubuchse in der Rückwand und den Winkelstecker auf der
Hohlbuchse des Amp2. Die Rückwand (aus `owlbox_bambustudio2.3mf`) wird so angeschraubt, dass
die Buchse **oben** sitzt (von hinten gesehen rechts oben). Unten säße sie direkt hinter dem
DuPont-Stecker am Amp2.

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
