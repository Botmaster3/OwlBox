# Variante B: Pi 5 (2 GB) + DAC PCM5102A + Verstärker TPA3116D2

**Stand: Entwurf, noch nicht an echter Hardware gebaut.** Ersetzt den HiFiBerry Amp2. Display
(Waveshare 5" DSI), RFID-Leser RC522, Drehencoder und die zwei Taster bleiben unverändert.

## Warum

| | bisher | Variante B |
|---|---|---|
| Rechner | Pi 5, 4 GB (ca. 125–150 €) | Pi 5, 2 GB (ca. 82 €), gleicher Prozessor |
| Ton | HiFiBerry Amp2, bis 2 × 30 W (ca. 50–65 €) | PCM5102A (ca. 8 €) + TPA3116D2 2 × 50 W (ca. 4–7 €) |
| Pi-Versorgung | vom Amp2 über GPIO-Pin 2/4 | eigener Spannungswandler, **per USB-C** |
| Kosten Rechner + Ton | ca. 175–215 € | ca. 100–105 € (+ Wandler, Kleinteile) |

Sicherer als bisher: Der Pi bekommt seine 5 V über USB-C, nicht mehr über die GPIO-Leiste. Der DAC
hängt nur an drei Audio-Signalen und seiner Versorgung. Kein Bauteil speist mehr von außen 5 V in
die Leiste – genau das hat beim Amp2 mit vertauschten Reihen einen Pi zerstört.

## Teileliste

| Teil | Anzahl | ca. Preis | Hinweis |
|---|---|---|---|
| Raspberry Pi 5, 2 GB | 1 | 82 € | GeeekPi-Kühler, Alu-Unterteil, Schlitten wie bisher |
| I2S-DAC-Modul PCM5102A (z. B. „GY-PCM5102“, lila) | 1 | 8 € | mit Lötbrücken H1L–H4L auf der Rückseite |
| Verstärkerplatine TPA3116D2, **2.0 Stereo, 2 × 50 W**, 12–24 V | 1 | 4–7 € | ohne Bluetooth, mit Lautstärke-Poti |
| Spannungswandler 12/24 V → 5 V, **5 A**, mit USB-C-Ausgang | 1 | 5 € | Ausgang vor dem Anschluss messen (Prüfung, Schritt 1) |
| Netzteil **12 V, 4 A** (Hohlstecker 5,5/2,1) | 1 | 10–15 € | oder vorhandenes Amp2-Netzteil, siehe „Spannung“ |
| Pfostenbuchse 2 × 20 (IDC) mit Kodiernase + 40-pol. Flachbandkabel | 1 | 3 € | steckt verpolungssicher in der Wanne |
| Kabel 3,5 mm Klinke auf 3 Adern (oder abgeschirmte Litze) | 1 | 2 € | DAC → Verstärker |
| Y-Verteiler bzw. Klemme für 12 V | 1 | 2 € | Netzbuchse → Verstärker + Wandler |

Bleibt: Nano HAT Hacker mit WSC40 **oben** (so eingebaut und gemessen, 1:1), Rückwand mit
Einbaubuchse, Lautsprecher, Kabel zu RC522/Encoder/Tastern/Display.

## Stromversorgung

```
Netzteil 12 V ──► Einbaubuchse Rückwand ──┬──► TPA3116D2 (VCC/GND) ──► Lautsprecher L/R
                                          └──► Wandler 12→5 V ──USB-C──► Pi 5
                                                                          ├─ Pin 4  (5 V) ──► Display
                                                                          └─ Pin 2  (5 V) ──► DAC VCC
```

- **Nie zusätzlich ein USB-C-Netzteil am Pi.** Der Pi hat genau eine Quelle: den Wandler.
- **Spannung:** 12 V passen am besten zu den Lautsprechern (4 Ω, 8–15 W): der TPA3116 bringt bei 12 V
  ca. 2 × 15 W Spitze. Ein vorhandenes 18–24-V-Netzteil geht auch (Eingangsbereich von Verstärker
  und Wandler auf dem Typenschild prüfen), dann aber `max_volume` begrenzen, sonst können die
  Lautsprecher überlastet werden.
- **Strombedarf (geschätzt):** Pi 5 + Display bis ca. 15 W, Verstärker bei Kinderlautstärke ca.
  10 W im Mittel → bei 12 V ca. 2,5–3 A. Ein 4-A-Netzteil hat Reserve.
- Der Pi 5 bekommt am Wandler keine USB-PD-Aushandlung und meldet „USB-Strom auf 600 mA begrenzt“.
  Für die OwlBox egal (keine USB-Geräte). Nur wenn der Wandler sicher 5 A liefert:
  `usb_max_current_enable=1` in `/boot/firmware/config.txt`.

## Verdrahtung

Alle Pin-Nummern sind **physische** Pin-Nummern der 40-pol. Leiste (BCM in Klammern). Die Leiste
geht über Nano HAT Hacker und WSC40 1:1 nach außen. Pin 1 der Pfostenbuchse **nicht nach dem
Dreieck** bestimmen, sondern messen (Prüfung, Schritt 0).

**Pi → DAC PCM5102A**

| Pi-Pin | Signal | DAC-Pin |
|---|---|---|
| 2 | 5 V | VIN / VCC |
| 6 | GND | GND |
| 12 (GPIO18) | I2S-Bittakt | BCK |
| 35 (GPIO19) | I2S-Wortakt | LCK (LRCK) |
| 40 (GPIO21) | I2S-Daten vom Pi | DIN |
| – | – | SCK → **GND** (Modul erzeugt den Takt selbst) |

Lötbrücken/Pins am DAC: FLT = L, DEMP = L, **XSMT = H** (sonst stumm), FMT = L (I2S). Viele Module
haben das ab Werk so; vor dem Einbau prüfen.

**DAC → Verstärker:** LOUT → L-IN, ROUT → R-IN, AGND → GND-IN, kurz und abgeschirmt. Lautstärke-Poti
am Verstärker zunächst auf etwa ein Drittel.

**Verstärker → Lautsprecher:** L+/L− und R+/R− wie bisher, Polarität an beiden gleich. Bei
TPA3116-Brückenendstufen **nie einen Lautsprecher-Minus auf GND legen.**

**Bedienteile, Display** – Belegung unverändert (Lötplan): RC522 (1, 19, 21, 23, 24, 25, 37),
Lautstärke-Encoder (28, 13, 15, 17, 39), Helligkeits-Encoder (16, 32, 11, 34), Taster (29, 31, GND 30),
Display 5 V Pin 4 / GND Pin 20.

**Freie bzw. frei gewordene Pins:** 3/5 (I2C, kein Verstärker mehr daran), 7 (GPIO4), 38 (GPIO20).
Die offenen Punkte zu GPIO17 und GPIO1 aus dem Amp2-Aufbau entfallen, weil kein Amp2 mehr an der
Leiste hängt.

## Pflicht vor dem ersten Einschalten

**Pi dabei nicht eingesteckt** (USB-C ab), bis Schritt 4.

0. **Pin 1 bestimmen.** Pfostenbuchse mit Flachbandkabel in die Wanne stecken. Mit dem
   Durchgangsprüfer die Ader suchen, die mit Pi-Pin 1 verbunden ist (Buchse unten am Nano HAT Hacker,
   Ende weg von USB/LAN, Reihe zur Pi-Mitte, wie im Amp2-Abschnitt beschrieben). Diese Ader markieren.
1. **Wandler einstellen und messen.** Netzteil an, Wandler ohne Pi: am USB-C-Ausgang (USB-C-Messadapter)
   5,0–5,3 V. Bei einstellbaren Wandlern vorher genau einstellen. Netzteil ab.
2. **DAC-Verdrahtung ohne Strom.** Von der Buchse unten (Pi-Seite) zum DAC: 2→VIN, 6→GND, 12→BCK,
   35→LCK, 40→DIN piepen. VIN darf mit keinem Signal-Pin des DAC piepen, Pin 1 (3,3 V) mit nichts am
   DAC verbunden sein.
3. **Bedienteile ohne Strom,** Ader für Ader wie in der Amp2-Anleitung (Schritt 4 dort): RC522-3,3-V-Ader
   nur mit Pin 1, nie mit Pin 2/4.
4. **Erster Start:** Lautsprecher dran, Poti auf ein Drittel, Netzteil an. Grüne LED am Pi blinkt, Bild
   kommt. Dann an der Leiste messen: Pin 2/4 ≈ 5 V, Pin 1/17 ≈ 3,3 V. `vcgencmd get_throttled` zeigt `0x0`.

## Software-Anpassungen (noch nicht umgesetzt)

- `/boot/firmware/config.txt`: `dtoverlay=hifiberry-dac` statt `hifiberry-dacplus-std`
  (PCM5102A ohne I2C-Steuerung).
- `/etc/asound.conf`: Der PCM5102A hat keinen Hardware-Lautstärkeregler. Das Gerät `owlbox` bekommt
  eine `softvol`-Stufe (Regler „SoftMaster“) vor dem bestehenden dmix.
- `config/config.yaml`: `audio.mixer_control: "SoftMaster"`, `audio.mixer_card: "sndrpihifiberry"`,
  `max_volume` passend zur Netzteilspannung.
- `scripts/install.sh`, Stufe SOUND: Auswahl „Variante B“ für Overlay und softvol.

## Noch offen

- Halterung: Statt der Amp2-Stütze ein Träger für Verstärkerplatine, DAC und Wandler auf dem
  Schlitten. Wird konstruiert, sobald die gekauften Module vorliegen (Maße und Lochabstände
  schwanken je nach Anbieter).
- Mögliches Brummen über gemeinsame Masse (Wandler und Verstärker am selben Netzteil). Falls nötig:
  Masse sternförmig führen oder Entstörfilter am Verstärkereingang.
- Knacken beim Ein-/Ausschalten: Manche TPA3116-Platinen haben einen Mute-/Standby-Pin, den ein freier
  GPIO (z. B. Pin 7) beim Start verzögert freigeben kann.
