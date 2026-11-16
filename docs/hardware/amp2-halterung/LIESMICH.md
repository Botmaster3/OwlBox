# Halterung für den hochkant stehenden Amp2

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
