# Hardware-Aufbau

**Für genau die unten stehende Standardhardware macht `scripts/install.sh`
inzwischen die meisten Software-Schritte auf dieser Seite automatisch** (HiFiBerry-
Overlay in `config.txt`, Kiosk-Autostart ohne Desktop-Umgebung, ein paar
Boot-Zeit-Trimms). Soundkarte und Mixer trägt es **nicht** in `config.yaml` ein:
`stage.sh` zeigt Karte/Mixer an, `config.yaml` ggf. von Hand anpassen. Einfach zweimal mit einem
Neustart dazwischen laufen lassen, siehe README. Diese Seite bleibt trotzdem
die vollständige Referenz: für abweichende Hardware, zum Nachvollziehen, was
das Skript eigentlich tut, oder falls ein automatischer Schritt einmal
fehlschlägt und von Hand nachgeholt werden muss.

Zielhardware:

- **Raspberry Pi 5 (4GB)** mit aktiver Kühlung (siehe eigener Abschnitt
  unten). Ersetzt das früher hier dokumentierte Pi 3B+ - dessen vollständig
  verifiziertes Setup ist noch in der Git-Historie dieser Datei zu finden,
  falls je wieder gebraucht. Noch **nicht an echter Hardware verifiziert**.
- HiFiBerry Amp2 (I2S-Verstärker-HAT, TAS5756M-Chip) - sitzt wegen des
  Kühlkörpers **nicht mehr direkt gestapelt** auf dem Pi, sondern steht
  hochkant neben ihm: Pi 5 → gerade 2×20-Buchse → Pimoroni Nano HAT Hacker →
  Winkel-Wannenstecker WSC40 **oben** auf dem Nano HAT Hacker → Amp2. Alle 40
  Pins gehen 1:1 durch. Der Amp2 wird über seine Hohlbuchse (18 V, bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V)
  versorgt und **speist den Pi** über Pin 2/4 - nie gleichzeitig USB-C am Pi.
  Maßgebliche Bauanleitung und **Pflicht-Prüfung vor dem ersten Einschalten**:
  [`docs/hardware/amp2-halterung/LIESMICH.md`](hardware/amp2-halterung/LIESMICH.md),
  Kurzfassung im Abschnitt „HiFiBerry Amp2" unten. Noch **nicht an echter
  Hardware verifiziert**.
- RC522 RFID-Modul (SPI, 13.56 MHz)
- **Waveshare 5" DSI Capacitive Touch Display** (Modell 5-DSI-TOUCH-A,
  720×1280, DSI-Flachbandkabel für Bild und Touch, optional 2 Jumperkabel
  für 5 V/GND laut Waveshare, kein SDA/SCL, siehe unten). Ersetzt das früher hier dokumentierte offizielle
  Raspberry-Pi-7"-Touch-Display (800×480) - dessen Anleitung ist noch in
  der Git-Historie dieser Datei zu finden, falls je wieder gebraucht. Noch
  **nicht an echter Hardware verifiziert**, siehe Anschluss-Abschnitt
  unten. Davor stand hier ein 3,5"-SPI-Display (tft35a/MHS-35-Klon), auch
  dessen Anleitung ist noch in der Historie zu finden.
- 2 Taster (vor/zurück)
- 1 Dreh-Encoder mit Druckschalter (Lautstärke / Pause)
- 1 weiterer Dreh-Encoder mit Druckschalter (Helligkeit, Taster schaltet den
  Nachtmodus, s.u.)

Alle Pin-Angaben sind BCM-Nummerierung und entsprechen den Defaults in
`config/config.example.yaml`. Wer andere Pins verdrahtet, passt einfach die
`gpio:`/`rfid:` Sektion in `config/config.yaml` an. Die physischen 40-Pin-
Header-Positionen sind über alle Pi-Modelle mit 40-Pin-Header hinweg identisch
(auch der Pi 5) - nur *welcher Linux-`gpiochip`* dahintersteckt, unterscheidet
sich, siehe „Raspberry Pi 5: was sich geändert hat" unten.

**Lötplan für den 40-Pin-Lötstecker**: `docs/loetplan/OwlBox-Loetplan.pdf`
(bzw. die `.html` daneben) zeigt pro Bauteil eine eigene Zeichnung mit Tabelle -
welcher Bauteil-Pin mit welcher Aderfarbe und welchem Querschnitt an welchen
physischen Pin kommt. Erzeugt von `scripts/loetplan/build_loetplan.py`.
Der Lötplan zeigt den aktuellen Aufbau: Stecker X1 ist das DuPont-Gehäuse 2×20 vorn auf den Stiften
des Amp2 (Pin-Nummern wie am Pi; der Amp2 hängt über Nano HAT Hacker und Wannenstecker OBEN 1:1 am Pi).
Vor dem ersten Strom die Pflicht-Prüfung in `docs/hardware/amp2-halterung/LIESMICH.md`.

**GPIO-Pinbelegung als Grafik**: `docs/owlbox-gpio-pinout.svg` zeigt den
kompletten 40-Pin-Header (physische Nummerierung wie auf der Pi-Platine) mit
Zielgerät pro Pin - aktuell für RC522 (Hardware-SPI0), direkte Verkabelung
per Jumperkabel wie in diesem Dokument beschrieben. Die Display-Zeilen dort
zeigen weiterhin nur die generische DSI-Display-Stromversorgung/-I2C-Adern
(5V/GND/SDA/SCL) - die exakte Overlay-/Auflösungs-Konfiguration für das
aktuelle Waveshare-Display steht ausschließlich hier im Text, nicht in der
Grafik. Die Grafik zeigt noch nicht den aktuellen Amp2-Anschluss (Nano HAT
Hacker + Wannenstecker, alle 40 Pins 1:1, Amp2 speist den Pi) - dafür bis
auf Weiteres den HiFiBerry-Abschnitt unten verwenden, die Grafik selbst ist
dafür noch nicht aktualisiert.

**Für den Aufbau mit eigener Adapter-Platine:** `docs/owlbox-wiring-diagram.svg`
(Gesamtaufbau), `docs/owlbox-adapter-layout.svg` (Platinenlayout-Vorschlag) und
`docs/hat-wiring.html` (kompletter Schaltplan, im Browser öffnen) zeigen eine
Bauvariante, die RC522, Taster und beide Encoder statt per direktem
Jumperkabel über eine eigene, separat verdrahtete Adapter-Platine anschließt
- aktuell für RC522 (Hardware-SPI0/CE0). **Der HiFiBerry Amp2 hängt nicht
an dieser Adapter-Platine**, sondern über Nano HAT Hacker und Wannenstecker
mit allen 40 Pins 1:1 am Pi (s.o. und Abschnitt „HiFiBerry Amp2" unten) -
die drei genannten Diagramme zeigen diesen Aufbau noch **nicht**. Das Display hängt weiterhin über sein
eigenes DSI-Kabel direkt am Pi, nicht an der Adapter-Platine - nur seine
optionalen Strom-Adern (5 V/GND, früher hier auch I2C – überholt) lassen sich mit über die
Adapter-Platine führen. Nur relevant, wer tatsächlich eine eigene Adapter-Platine bauen
will; für den normalen Aufbau (direkte Jumperkabel, kein eigenes Board)
sind `docs/owlbox-gpio-pinout.svg` und die Tabellen unten die maßgebliche
Referenz.

## Raspberry Pi 5: was sich geändert hat

**Dieser komplette Abschnitt ist noch nicht an echter Hardware
verifiziert** - die Software-Anpassungen unten sind vorbereitet, aber
dieses Projekt lief bis zur Umstellung auf einem Pi 3B+.

- **GPIO-Chip-Nummer:** Auf einem Pi 3B+/4 sitzen die 40-Pin-Header-GPIOs
  direkt auf dem SoC (`pinctrl-bcm2835`/`pinctrl-bcm2711`). Auf einem Pi 5
  hängen sie hinter dem RP1-Chip (`pinctrl-rp1`), dessen Nummer je nach Kernel
  wechselt: `gpiochip4`, `gpiochip0` oder – an echter Hardware mit Kernel 6.12
  gesehen – z. B. `gpiochip15` (vorhanden waren nur `gpiochip11` … `16`).
  `owlbox/gpio_chip.py` sucht den Chip deshalb über seinen **Namen**, nicht
  über eine feste Nummer, und stellt RFID-Leser (`lgpio_compat.py`) und
  gpiozero (Taster, Encoder, Hintergrundbeleuchtung) auf denselben Chip ein.
  Dafür ist gpiozero ≥ 2.0.1.post3 nötig (ältere Versionen ignorieren die
  Chip-Angabe). Prüfen am Pi: `gpiodetect` muss eine Zeile `[pinctrl-rp1]`
  zeigen.
- **`RPi.GPIO` → `rpi-lgpio`:** Die echte `RPi.GPIO`-Paket kennt den Pi 5
  gar nicht (sein Board-Erkennungscode ist älter als der Pi 5) - `import
  RPi.GPIO` bricht auf einem Pi 5 mit „This module can only be run on a
  Raspberry Pi!" ab, obwohl es genau darauf läuft. Weil die Drittanbieter-
  Bibliothek `mfrc522` beim Importieren unbedingt `import RPi.GPIO as GPIO`
  ausführt (bevor dieses Projekt die Chance hat, das auf `lgpio`
  umzuleiten, s.u.), würde allein das Importieren von `mfrc522` auf einem
  Pi 5 schon fehlschlagen. `requirements.txt` installiert seit dieser
  Erkenntnis `rpi-lgpio` statt der echten `RPi.GPIO` - ein Drop-in-Ersatz
  (selber Autor wie `gpiozero`), der sich unter demselben Importnamen
  installiert, aber intern auf `lgpio` statt auf einen direkten
  Kernel-Zugriff setzt, der auf dem Pi 5 gar nicht mehr existiert.
- **HiFiBerry-Overlay:** `dtoverlay=hifiberry-dacplus-std` statt
  `dtoverlay=hifiberry-dacplus` - siehe HiFiBerry-Abschnitt unten.
  `install.sh` wählt das automatisch anhand von `/proc/device-tree/model`.
- **Aktive Kühlung:** siehe eigener Absatz unten - läuft über den
  eingebauten 4-Pin-Lüfteranschluss, keine config.txt-/GPIO-Änderung nötig.
- **Stromversorgung:** In diesem Aufbau bekommt der Pi 5 **kein eigenes
  USB-C-Netzteil**. Das Netzteil (18 V, bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V) steckt an der Hohlbuchse des
  HiFiBerry Amp2; der Amp2 erzeugt daraus 5 V und **speist den Pi über Pin
  2/4** des 40-Pin-Headers mit. **Nie gleichzeitig USB-C am Pi und Netzteil
  am Amp2** - siehe Pflicht-Prüfung im Abschnitt „HiFiBerry Amp2" unten.
  Ohne USB-PD-Aushandlung begrenzt der Pi 5 seine USB-Anschlüsse auf 600 mA
  (Hinweis beim Booten) - für die OwlBox ohne USB-Geräte unkritisch,
  `usb_max_current_enable` daher **nicht** setzen. Ob
  die 5-V-Versorgung des Amp2 für Pi 5, Lüfter, Display und RC522 zusammen
  unter Last reicht, ist noch **nicht an echter Hardware verifiziert** -
  nach dem Zusammenbau `vcgencmd get_throttled` prüfen (sollte `0x0` zeigen,
  also keine Unterspannung).

### Aktive Kühlung

Verbaut: **GeeekPi Low-Profile Plus CPU Cooler** (Aluminium-Kühlkörper mit
Lüfter, für Pi 5 4GB/8GB/16GB). Steckt wie der offizielle Raspberry-Pi-
„Active Cooler" auf den eigenen **4-Pin-JST-Lüfteranschluss** des Pi 5
(rechts oben, zwischen 40-Pin-Header und den USB-2-Ports) - **kein GPIO-Pin,
keine config.txt-Zeile nötig**. Die Drehzahl regelt die Pi-5-Firmware selbst
temperaturabhängig (Stufen bei ca. 60°C/67,5°C/75°C), unabhängig vom
Betriebssystem. Damit ist die Kühlung für dieses Projekt reine Mechanik -
sie taucht in keiner der GPIO-Tabellen unten auf und braucht keine eigene
`config.yaml`-Einstellung.

**Nur falls stattdessen doch einmal ein anderer, GPIO-verdrahteter Lüfter
verbaut wird** (nicht der hier tatsächlich verbaute, nur zur Einordnung):
das bräuchte einen zusätzlichen freien BCM-Pin (siehe GPIO-Belegung unten,
welche noch frei sind) plus einen eigenen Fan-Overlay/eine eigene
Steuerlogik - für den GeeekPi-Kühler oben nicht relevant, der läuft komplett
über den festen 4-Pin-Anschluss.

## Anschluss: 5" Waveshare DSI Touch Display

**Dieser Abschnitt ist noch nicht an echter Hardware verifiziert** - anders
als der Rest dieser Datei. Das Display (Waveshare 5-DSI-TOUCH-A, 720×1280,
kapazitiver Touch, Aluminiumgehäuse) löst das bisherige offizielle
7"-Touch-Display (800×480) ab; dessen vollständig verifizierte Anleitung
bleibt in der Git-Historie dieser Datei erhalten, falls je wieder gebraucht.

Wie beim bisherigen Display sitzt es **nicht** auf dem 40-Pin-Header - Bild
und Touch laufen über das DSI-Flachbandkabel (eigener Steckplatz auf dem
Pi, neben den HDMI-Buchsen), keine Steckplatz-Kollision mit dem HiFiBerry,
der über Nano HAT Hacker und Wannenstecker am 40-Pin-Header hängt.
Der Pi 5 hat dafür zwei schmale 22-polige Buchsen (CAM/DISP 0 und 1): ein
Flachbandkabel 22-polig auf 15-polig nehmen und an **Buchse 1** stecken – das
Overlay aus `install.sh` nutzt Buchse 1 (für Buchse 0 bräuchte es `,dsi0`).

Strom für das Display: optional 5 V an Pin 4 und GND an Pin 20 - nur falls
das Waveshare-Handbuch das verlangt. **Kein SDA/SCL vom Display an Pin 3/5.**

| Display | Pi-Pin (physisch) | Zweck |
|---|---|---|
| 5V  | Pin 4 | Stromversorgung (optional, nur falls laut Waveshare nötig) |
| GND | Pin 20 | Masse (optional, zusammen mit 5V) |

**Bitte gegen das Waveshare-eigene Handbuch/Wiki prüfen, sobald das Display
da ist** - waveshare.com konnte von hier aus nicht direkt aufgerufen werden,
die Tabelle oben ist nicht produktspezifisch bestätigt. Ob der Touch ohne
SDA/SCL-Verbindung zum Pi funktioniert, ist ungeprüft und am Gerät zu klären.

**Overlay**: Laut [Waveshare-Wiki](https://www.waveshare.com/wiki/5-DSI-TOUCH-A)
(nicht direkt erreichbar, nur über Suchergebnisse geprüft - bitte
gegenlesen):

```
dtparam=i2c_arm=on
dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a
```

**Nicht** der bisherige `dtoverlay=vc4-kms-dsi-7inch` - das war spezifisch
für das alte offizielle Display, dieses Panel braucht einen eigenen,
produktspezifischen Overlay-Namen (auch **nicht** zu verwechseln mit dem
ähnlich klingenden `vc4-kms-dsi-waveshare-panel,5_0_inch` ohne `-v2`/`_a`,
den *andere* Waveshare-5"-DSI-Modelle verwenden - falsches Overlay dürfte
sich vermutlich genauso wie beim alten Display als komplett schwarzer
Bildschirm äußern). `install.sh` trägt das automatisch ein.

**Drehung/Rotation bewusst nicht konfiguriert.** Das Panel ist nativ
720×1280 (Hochformat) - anders als das bisherige, physisch auf dem Kopf
verbaute 800×480-Display wird die Ausrichtung hier über den physischen
Einbau gelöst, nicht per Software. Falls sich das nach dem Einbau doch
als nötig herausstellt: die Bild-Rotation gehört in `cmdline.txt` als
`video=DSI-1:<Modus>,rotate=<Grad>` (siehe Git-Historie dieser Datei für
das exakte Vorgehen beim alten Display) - **nicht** über `xrandr` oder
`display_lcd_rotate` versuchen, beide waren beim alten Display unter KMS
bestätigt wirkungslos (`xrandr --rotate` wird zwar anstandslos angenommen,
das Panel zeichnet aber nie tatsächlich neu). Bei einer 90°/270°-Drehung
zusätzlich beachten: anders als bei den bisherigen 180°, die Touch-Achsen
X/Y vertauschen - ob X11/libinput das wie beim alten Display automatisch
mitkorrigiert oder ob `invx`/`invy`/`swapxy` von Hand nötig sind, ist für
dieses Display noch nicht getestet.

**Erste tatsächliche Nutzung des Touch: Spiele-Menü.** Bisher blieb der
Touch-Controller dieses Displays komplett ungenutzt - die komplette
Kiosk-Oberfläche war reines Anzeige-Display, bedient wurde nur über
physische Taster/Encoder/RFID-Chips. Seit dem Spiele-Menü (Einstellungen
→ Spiel, aktiviert/deaktiviert per eigenem RFID-Funktions-Chip
"Spiele-Menü an/aus") ist das die **eine** Bildschirmansicht der Box, auf
der Touch tatsächlich etwas bewirkt (Menü-Kachel bzw. Karten/Felder
antippen) - überall sonst bleibt der Kiosk weiterhin reines Anzeige-Display.
Sechs Mini-Spiele hängen an diesem einen Menü: Memory, Simon Sagt,
Schiebe-Puzzle, Reaktion, Tier-Sound-Quiz und Sound-Memory (Details siehe
README.md) - jedes ein eigenes `owlbox/web/static/js/game-<name>.js`, vom
Menü-Orchestrator `game.js` per `window.OwlBoxGame<Name> = {start, stop}`
ein-/ausgeblendet. Die Client-seitige Logik braucht dafür keinerlei
zusätzlichen Treiber- oder Betriebssystem-Code: sobald der Touch-Controller
wie oben beschrieben per I2C angebunden ist, kommen Tipp-Ereignisse als
normale Browser-Klick-/Pointer-Events an, auf die jedes Mini-Spiel mit ganz
gewöhnlichen `addEventListener("click", ...)`-Handlern reagiert. **Noch
nicht an echter Hardware verifiziert** - dieses Projekt hatte bislang keine
Gelegenheit, Touch-Eingaben auf dem echten Waveshare-Display zu testen, ob
sich der Touch-Controller unter X11/Chromium tatsächlich so unauffällig
wie eine Maus meldet, wie hier angenommen.

**Zur Hintergrundbeleuchtung:** An echter Hardware bestätigt - dieses
Display bietet Helligkeitsregelung über eine interne Linux-Backlight-
Sysfs-Schnittstelle an (`/sys/class/backlight/<id>/brightness`, auf dem
geprüften Gerät als `/sys/class/backlight/11-0045/` zu finden; die
Zahl davor ist eine I2C-Bus/Adress-Kombination und kann je nach Board/
Kernel-Version abweichen). `max_brightness` war `255`, die Datei
`brightness` group-schreibbar für `video` - genau die Gruppe, die
`owlbox.service` über seine `SupplementaryGroups` ohnehin schon hat, keine
zusätzliche Berechtigung nötig. `owlbox/backlight.py` erkennt dieses
Sysfs-Gerät automatisch (`SysfsBacklight.detect()`) und nutzt es, sobald
vorhanden - **keine GPIO-Verkabelung nötig**, passend dazu, dass die
Anschluss-Tabelle oben für dieses Display ohnehin nur 4 Kabel
(5V/GND/SDA/SCL) kennt, keine separate Backlight-Leitung. Der alte
GPIO13-PWM-Transistor-Ansatz (`GpioBacklight`) bleibt als Fallback im Code,
greift aber nur noch, wenn kein Sysfs-Gerät gefunden wird - `config.yaml`s
`gpio.backlight_pin` ist für dieses Display damit praktisch irrelevant
(darf `13` oder `null` sein, beides funktioniert identisch, solange das
Sysfs-Gerät vorhanden ist). Software-seitig ist der zweite Encoder
vollständig angebunden (Drehen **und** sein Taster für den Nachtmodus,
s.u.) - der interne `brightness`-Wert ändert sich zuverlässig **und**
dimmt jetzt auch tatsächlich das Display sichtbar.

## GPIO-Belegung im Überblick

| Funktion                        | BCM Pin | Genutzt von         |
|----------------------------------|---------|---------------------|
| I2S BCLK                        | 18      | HiFiBerry           |
| I2S LRCLK                       | 19      | HiFiBerry           |
| I2S PCM_DIN (Eingang am Pi)     | 20      | HiFiBerry (vom Amp2 nicht genutzt, wird trotzdem verbunden) |
| I2S PCM_DOUT (Audiodaten zum Amp) | 21    | HiFiBerry           |
| I2C SDA                         | 2       | HiFiBerry (Amp-Steuerung). Display ohne SDA/SCL-Verbindung, s.o. |
| I2C SCL                         | 3       | HiFiBerry (Amp-Steuerung) |
| SPI0 SCLK/MOSI/MISO/CE0         | 11/10/9/8 | RC522 (Hardware-SPI, s.u.) |
| SPI0 CE1                        | 7       | **frei** (nicht genutzt - der RC522 braucht nur CE0) |
| GPIO4 (Pin 7)                   | 4       | frei lassen - laut Auto-Pi-Lot-Wiki Mute des Amp2 (**nicht bestätigt**) |
| UART (Pin 8 / 10)               | 14 / 15 | vorsorglich frei lassen - Firmware-Update des Amp2 (nicht belegt) |
| RC522 RST                       | 26      | RC522 (`rfid.reset_pin`) |
| Taster Weiter                   | 5       | Taster              |
| Taster Zurück                   | 6       | Taster              |
| Encoder CLK                     | 1       | Lautstärke-Encoder (17 ist inzwischen wieder belegt, s.u.) |
| Encoder DT                      | 27      | Lautstärke-Encoder  |
| Encoder SW                      | 22      | Lautstärke-Encoder  |
| 5V vom HiFiBerry zum Pi          | Pin 2 und 4 (physisch, nicht BCM) | Der Amp2 (Netzteil an seiner Hohlbuchse) **speist den Pi** - nie gleichzeitig USB-C am Pi, s.u. |
| GND                              | alle GND-Pins (physisch) | über Nano HAT Hacker + Wannenstecker 1:1 durchverbunden, s.u. |
| Display-Backlight               | -       | läuft über Sysfs, kein GPIO mehr - ob die Helligkeits-Änderung über den Encoder unten physisch etwas bewirkt, ist noch offen, s.u. |
| Helligkeits-Encoder CLK         | 23      | Helligkeits-Encoder |
| Helligkeits-Encoder DT          | 12      | Helligkeits-Encoder |
| Helligkeits-Encoder SW          | 17      | Helligkeits-Encoder - Nachtmodus-Umschalter (`gpio.brightness_encoder_switch`), s.u. **Offener Punkt (vermutlich unkritisch):** laut HiFiBerry betrifft der Reset auf GPIO17 den Beocreate-DSP, nicht den Amp2; am Gerät prüfen, s. Abschnitt „HiFiBerry Amp2" |

## HiFiBerry Amp2

Der HiFiBerry belegt die I2S-Pins (BCM 18/19/20/21) sowie I2C (BCM 2/3)
zur Verstärkersteuerung.

In `/boot/firmware/config.txt` (bzw. `/boot/config.txt` auf älteren Images):

```
dtparam=audio=off
dtoverlay=hifiberry-dacplus
```

**Auf dem Pi 5 stattdessen `dtoverlay=hifiberry-dacplus-std`** (noch nicht
an echter Hardware verifiziert, siehe „Raspberry Pi 5: was sich geändert
hat" oben) - `install.sh` wählt das automatisch anhand des erkannten
Boards, hier zur Referenz falls von Hand eingetragen wird.

**Wichtig, an echter Hardware bestätigt (Ursache eines tagelangen
"Wiedergabe knackt/fragmentiert trotz digital korrektem Signalweg"-Rätsels):**
Der `vc4-kms-v3d`-Grafiktreiber-Overlay registriert standardmäßig **zusätzlich
eine eigene HDMI-Audio-ALSA-Karte** (taucht in `aplay -l` als `card N:
vc4hdmi` auf), auch wenn HDMI-Audio in diesem Projekt nie genutzt wird
(Anzeige läuft über DSI, Ton ausschließlich über den HiFiBerry). Diese
HDMI-Audio-Registrierung kollidiert offenbar mit dem I2S-Pfad des HiFiBerry
(beide laufen letztlich über denselben VC4-I2S/Audio-Hardwareblock) - äußert
sich als digital sauber ankommende, aber physisch knacksende/fragmentierte
Wiedergabe, dazu wiederkehrende `pcm512x`-I2C-Fehler im Kernel-Log
(`snd_soc_component_update_bits ... -5`, `snd_soc_pcm_component_pm_
runtime_get ... -22`) - bei ansonsten unauffälligem Signalweg (korrekte
`hw_params`, korrekte Mixer-Werte, korrekte I2C-Adresse). Keins der
naheliegenden Gegenmittel (Auto Mute an/aus, Bluetooth deaktivieren,
Runtime-Power-Management-Sysfs-Override, selbst ein komplett frisches
SD-Karten-Image) behebt das, weil keins davon die eigentliche Ursache
anfasst. **Der Fix: `,noaudio` an den Overlay anhängen**, damit `vc4-kms-v3d`
sich aus der Audio-Seite dieses gemeinsam genutzten Hardwareblocks
komplett heraushält:

```
dtoverlay=vc4-kms-v3d,noaudio
```

`install.sh` trägt das automatisch so ein.

**Zweite Falle, an echter Hardware bestätigt: Der Fix wirkt nur, wenn er die
EINZIGE `dtoverlay=vc4-kms-v3d`-Zeile in der Datei ist.** Ein frisches
Raspberry Pi OS Bookworm-Image bringt in `/boot/firmware/config.txt` bereits
eine eigene, unkommentierte `dtoverlay=vc4-kms-v3d`-Zeile mit (ohne
`,noaudio`, meist unter einem `[all]`-Abschnitt weiter unten in der Datei).
Anders als bei `dtparam=`-Zeilen sind `dtoverlay=`-Zeilen **nicht**
Key/Value-Overrides, sondern jede einzelne wendet den Overlay als eigene,
unabhängige Aktion an. Stehen also zwei
`dtoverlay=vc4-kms-v3d`-Zeilen in der Datei - die mitgelieferte ohne
`,noaudio` und die von `install.sh` ergänzte mit `,noaudio` - registriert die
erste trotzdem ihre eigene `vc4hdmi`-ALSA-Karte, und das Knacksen bleibt
bestehen, obwohl die korrekte Zeile ebenfalls in der Datei steht. Kontrolle:
`grep -n dtoverlay=vc4-kms-v3d /boot/firmware/config.txt` sollte genau eine
Treffer-Zeile zeigen (die mit `,noaudio`) und `aplay -l` sollte keine
`vc4hdmi`-Karte mehr auflisten. `install.sh` passt seit dieser Erkenntnis die
vorbestehende `dtoverlay=vc4-kms-v3d`-Zeile automatisch direkt an Ort und
Stelle an (statt sie zu löschen und eine eigene Kopie ans Dateiende
anzuhängen - das hält den Diff in `config.txt` minimal und die restliche
Struktur der Datei unangetastet) - auf einer schon länger laufenden
Installation reicht dafür ein erneutes `sudo owlbox-install` plus Neustart. Wichtig: dafür wirklich
`owlbox-install` verwenden (ein stabiler Befehl, den das Skript bei seinem
ersten erfolgreichen Durchlauf selbst unter `/usr/local/bin` anlegt), nicht
`cd owlbox && sudo ./scripts/install.sh` - `cd owlbox` von innerhalb eines
bereits ausgecheckten Repos landet nicht im Repo-Root, sondern eine Ebene zu
tief im gleichnamigen Python-Paket-Unterordner, und `./scripts/install.sh`
meldet dann nur „command not found“, ohne dass irgendetwas vom Skript
tatsächlich läuft - an echter Hardware genau so aufgetreten.

**Dritte Falle, ebenfalls an echter Hardware bestätigt: `dtparam=audio=on`
muss aus demselben Grund verschwinden, nicht nur auskommentiert oder von
einem späteren `dtparam=audio=off` "überschrieben" werden.** Ein frisches
Bookworm-Image bringt standardmäßig eine eigene, unkommentierte
`dtparam=audio=on`-Zeile mit. Die naheliegende Annahme - `dtparam=`-Zeilen
seien Key/Value-Overrides, bei denen die letzte Zeile in der Datei gewinnt,
also würde `install.sh`s eigenes, weiter unten stehendes
`dtparam=audio=off` automatisch siegen - hat sich an echter Hardware **nicht
zuverlässig** bestätigt: die onboard „bcm2835 Headphones“-ALSA-Karte tauchte
trotz korrekt zuletzt stehendem `dtparam=audio=off` über mehrere Neustarts
hinweg immer wieder in `aplay -l` auf. `install.sh` kommentiert seit dieser
Erkenntnis die vorbestehende `dtparam=audio=on`-Zeile automatisch direkt an
Ort und Stelle aus (`#dtparam=audio=on`), statt sich auf Override-Semantik
zu verlassen - derselbe `sudo owlbox-install` plus Neustart wie oben behebt
beides in einem Rutsch.

**Vierte Falle, an echter Hardware bestätigt: jede Live-Overlay-Änderung ohne
anschließenden Neustart kann denselben Effekt haben, unabhängig von
`config.txt`.** `raspi-config nonint do_spi 0` (macht `install.sh` beim
`rfid`-Stage, um SPI0 für den RC522 zu aktivieren) wendet den Overlay sofort
zur Laufzeit an, nicht erst beim nächsten Boot. An echter Hardware
beobachtet: danach digital alles unauffällig (Mixer korrekt, `speaker-test`
läuft fehlerfrei durch, kein ALSA-Fehler), aber kein Ton am Lautsprecher -
bis einmal sauber `sudo reboot` gemacht wurde, danach zuverlässig wieder da.
Dasselbe Symptombild wie bei einem Absturz-Loop (schnell aufeinanderfolgende
`systemctl restart` mit je einem frischen `mpv`-Start): die Ursache ist
vermutlich, dass der VC4-I2S/Audio-Hardwareblock (s.o., derselbe, den auch
der HDMI-Audio-Konflikt betrifft) irgendeine Laufzeitänderung an einem
benachbarten Peripherie-Treiber nicht sauber verkraftet. `install.sh` stößt
seit dieser Erkenntnis nach dem `rfid`-Stage automatisch einen Neustart an
(genau wie bei `sound`/`display`, wenn `config.txt` sich ändert) - auch wenn
`config.txt` diesmal unverändert bleibt, weil `dtparam=spi=on` schon
vorher drinstand. `docs/staged-setup.md` beschreibt den Ablauf: `owlbox-install
rfid` ausführen, Neustart abwarten, denselben Befehl noch einmal ausführen,
erst danach `owlbox-stage rfid`.

**An echter Hardware bestätigt:** Der Amp2 hat einen TAS5756M-Chip - das ist
dieselbe PCM512x-Chipfamilie wie bei der DAC+ Pro, ein komplett anderer Chip
als der TAS5713 des älteren Amp/Amp+. `dtoverlay=hifiberry-amp` ist speziell
für den TAS5713 und funktioniert mit dem Amp2 **nicht**: der Kernel versucht
dann, den TAS5756M unter der TAS5713-I2C-Adresse anzusprechen, bekommt keine
Antwort (`ASoC: error at snd_soc_component_probe ...: -5`), und `aplay -l`
zeigt „no soundcards found“ - äußert sich am Gerät als Lautstärke, die sich
nie ändert (bleibt bei 0). Zum Nachprüfen, welcher Chip tatsächlich verbaut
ist: `i2cdetect -y 1`. Bei `0x4d` (TAS5756M/Amp2, `hifiberry-dacplus`) heißt
`UU`: Treiber aktiv (richtig); `4d`: der Chip antwortet, der Treiber ist nicht
geladen (Overlay prüfen); `--`: der Amp2 antwortet nicht. `0x1b` steht für den
TAS5713 vom Amp/Amp+ (`hifiberry-amp`). Nach einer Overlay-Änderung neu starten -
dabei verschiebt sich meist auch die von `aplay -l` gemeldete Kartennummer,
siehe unten.

Danach mit `aplay -l` die Kartennummer der HiFiBerry ermitteln (z.B. `card 2:
...`) und mit `amixer -c <Kartennummer> scontrols` den Mixer-Namen prüfen -
davon in `config.yaml` eintragen: `audio.mixer_control` (Amp/Amp2 nutzen
meist `Digital`, manche Boards `PCM` oder `Master`) **und `audio.mixer_card`**
(nur die Kartennummer, ohne `hw:`/`,0`). Beide müssen zur selben Karte passen.
`install.sh` trägt sie **nicht** ein: `stage.sh` (Stufe `sound`) zeigt Karte und
Mixer an, `config.yaml` ggf. von Hand anpassen. Wer das von Hand einträgt, vergisst
leicht `mixer_card`: bleibt die dann auf
ihrem Standardwert `"0"` stehen während die HiFiBerry tatsächlich auf einer
anderen Kartennummer läuft, zielt jede Lautstärkeabfrage/-änderung ins Leere -
äußert sich als "eingestellte Lautstärke wird nie gespeichert, zeigt immer 0".
`audio.alsa_device` selbst bleibt normalerweise unverändert auf `"owlbox"`
stehen (siehe unten) - das ist das dmix-Gerät aus `/etc/asound.conf`, nicht
die rohe Kartennummer. Läuft die HiFiBerry nicht auf Karte 0, muss stattdessen
das `slave.pcm "hw:0,0"` in `/etc/asound.conf` (Stage `sound` in `install.sh`,
Abschnitt „Kein Ton" in `docs/staged-setup.md`) auf die richtige Kartennummer
angepasst werden - `alsa_device` direkt auf eine rohe `"hw:<Kartennummer>,0"`
zu setzen funktioniert zwar auch, bringt dann aber den unten beschriebenen
mpv/aplay-Konflikt zurück (Hinweistöne würden nie mehr spielen).

### Lautsprecher anschließen

Der HiFiBerry Amp2 hat dafür **keine Stecker** (kein Cinch/Klinke), sondern
zwei 2-polige Federklemmen direkt auf der Platine (eine pro Kanal, jeweils
+/-). Angeschlossen wird ganz normales 2-adriges Lautsprecherkabel:

- Querschnitt **≥ 0,75 mm² (AWG 18)** reicht für 15 W / 4 Ω locker; bei
  längeren Kabelwegen (> 3-5 m) eher 1,0-1,5 mm² nehmen.
- Enden abisolieren (~10 mm); bei feindrähtiger Litze verzinnen oder
  Aderendhülsen verwenden, damit die Federklemme sauber greift.
- **Polarität an beiden Lautsprechern konsistent anschließen** (+ zu + und
  Minus zu Minus) - sonst laufen sie gegenphasig und Bass/Stereo-Ortung leiden.
- Am Lautsprecher selbst hängt der Anschluss vom jeweiligen Modell ab
  (blanker Draht, Flachsteckhülsen/Bananas oder Lötfahnen).

### Nicht mehr direkt aufgesteckt: Anschluss über Nano HAT Hacker und Wannenstecker

**Dieser Abschnitt ist noch nicht an echter Hardware verifiziert.** Wegen
des Kühlkörpers auf dem Pi 5 sitzt der Amp2 nicht mehr direkt gestapelt auf
dem Pi-eigenen 40-Pin-Header, sondern steht hochkant daneben. Der Amp2 ist
ein **HAT** und hat - anders als RC522/Taster/Encoder - keine einzelnen
Lötpads für BCLK/LRCLK/SDA/etc., sondern ausschließlich seinen kompletten
40-Pin-Header als Schnittstelle.

Der Aufbau, alle 40 Pins gehen 1:1 durch:

1. **Gerade 2×20-Buchse** auf dem Pi 5.
2. Darauf der **Pimoroni Nano HAT Hacker**, der seine beiden Lochfelder 1:1
   verbindet.
3. **Winkel-Wannenstecker WSC40** (40-pol., 90°) **oben** auf dem Nano HAT
   Hacker (Seite weg vom Pi), im äußeren Lochfeld, Steckseite nach außen zum
   Amp2. Der Stecker-Körper liegt oben, nur seine Beinchen werden auf der
   Pi-Seite verlötet.
4. Der **Amp2** steckt hochkant mit seiner 2×20-Buchse in der Wanne.

**Den Stecker-Körper nie unten (Pi-Seite) einsetzen.** So eingelötet kommen
die beiden Stiftreihen am Amp2 vertauscht an - Amp2-Pin 2 mit 5 V landet auf
Pi-Pin 1 (3,3 V). Genau das hat einen Pi 5 zerstört. Kodiernut und Dreieck
auf der Wanne taugen nicht zur Orientierung, nur die Messung.

Der frühere Weg über eine eigene Adapter-Platine bzw. Lochraster, von der
nur eine Teilmenge der Pins zum Pi weiterverdrahtet wird, ist **abgelöst**.
`docs/owlbox-adapter-wiring-pi5.svg` zeigt noch diesen alten Weg und ist für
den Amp2-Anschluss überholt.

Maßgeblich für Bau, Schrauben, Halterung und die Prüfung ist
[`docs/hardware/amp2-halterung/LIESMICH.md`](hardware/amp2-halterung/LIESMICH.md).

#### Pflicht vor dem ersten Einschalten (Kurzfassung)

Jedes Mal, wenn Wannenstecker, Nano HAT Hacker, Amp2 oder DuPont-Stecker neu
gelötet oder gesteckt wurden. **Der Pi bleibt bis einschließlich Schritt 5 abgezogen.** Die
vollständigen Messpunkte stehen in der LIESMICH, Abschnitt „Pflicht vor dem
ersten Einschalten" - diese Kurzfassung ersetzt sie nicht.

0. **Pin 1 markieren:** Nano HAT Hacker kurz ohne Strom auf den Pi stecken und
   die Ecke der Buchse über Pi-Pin 1 markieren (Ende weg von USB/LAN, Reihe zur
   Pi-Mitte). Nur nach dieser Markierung zählen.
1. **Lötbrücken** ohne Amp2: kein Kontakt der Buchse piept mit einem Nachbarn.
2. **Durchgang mit Amp2, ohne Strom:** 1→1, 3→3, 12→12, 35→35, 40→40 piepen;
   1→2, 2→1, 3→4 (Reihen vertauscht) und 1→3, 40→38 (Spalte versetzt) nicht.
3. **Netzteilkabel: Polarität:** Winkelstecker noch nicht am Amp2, rote Spitze
   in den Innenkontakt: etwa 18 V **ohne Minuszeichen**. Sonst nicht weitermachen.
4. **Spannung ohne Pi:** Netzteil an die Hohlbuchse des Amp2, gegen Pin 6:
   genau Pin 2 und 4 (Rückwand-Ende, Reihe zur Wanne) etwa 5 V, sonst nirgends
   5 V, alle übrigen höchstens 3,6 V. Werte an Pin 1 und 17 notieren. Netzteil ab.
5. **DuPont-Stecker:** zuerst Pin-1-Ecke an Gehäuse und Amp2 farbig markieren
   (X1 hat keine Kodierung, 180° verdreht kommen 5 V auf GPIO-Leitungen). Ohne Strom Ader für Ader durchmessen, dann mit
   Netzteil (Geräte ab): RC522-3,3-V-Ader und KY-040-„+“ nie über 3,6 V.
6. **Pi aufstecken, ohne Strom:** Muttern handfest, keine Stiftreihe steht frei;
   eine GND-Ader von X1 piept gegen das Blech einer USB-Buchse.
7. **Nie gleichzeitig** USB-C am Pi und Netzteil am Amp2.

Erst danach einschalten.

#### Belegte Signale

Elektrisch verbunden sind alle 40 Pins; der Amp2 nutzt davon diese
Signal-/Steuerleitungen:

| HiFiBerry Amp2 | Pi-Pin (BCM) | Zweck |
|---|---|---|
| BCLK | GPIO18 | I2S-Bit-Clock |
| LRCLK/WS | GPIO19 | I2S-Wortauswahl (links/rechts) |
| DATA | GPIO21 (PCM_DOUT) | I2S-Audiodaten vom Pi zum Verstärker - ohne diese Leitung kein Ton |
| - | GPIO20 (PCM_DIN) | I2S-Eingang am Pi (vom Amp2 für reine Wiedergabe ungenutzt) |
| SDA | GPIO2 | I2C-Datenleitung (Verstärkersteuerung, Lautstärke/Mute-Register) |
| SCL | GPIO3 | I2C-Taktleitung (Verstärkersteuerung) |

**Offener Punkt GPIO17 (vermutlich unkritisch):** Laut HiFiBerry betrifft der
Reset auf GPIO17 den Beocreate-DSP, nicht den Amp2. `config/config.example.yaml`
legt den Taster des Helligkeits-Encoders auf GPIO17
(`gpio.brightness_encoder_switch: 17`, auch der Standardwert in
`owlbox/config.py`). Weil alle 40 Pins zum Amp2 durchgehen, hängt dieser Pin
elektrisch auch am Amp2. **Am Gerät prüfen**; bis dahin bleibt der Taster auf
GPIO17.

**Offener Punkt GPIO1 (Pin 28):** Der Lautstärke-Encoder (CLK) liegt auf
BCM 1 = ID_SC, die Leitung des HAT-ID-EEPROMs, die die Firmware beim Booten
abfragt. Auch dieser Pin geht jetzt 1:1 zum Amp2. Ob der Amp2 ein ID-EEPROM
oder einen Pull-up darauf hat, ist nicht geprüft - ebenfalls **offen**.

#### Stromversorgung: der Amp2 speist den Pi

| Wo | Was |
|---|---|
| Hohlbuchse am Amp2 | Netzteil 18 V (bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V), hier 18 V / 3,33 A - die einzige Stromquelle der Box |
| Pin 2 und Pin 4 (physisch) | 5 V **vom Amp2 zum Pi** |
| GND-Pins | Masse, alle 1:1 durchverbunden |

Die Lautsprecher-Ausgangsleistung kommt aus dem Netzteil an der Hohlbuchse,
nicht aus der 5-V-Schiene des Pi. Über Pin 2/4 fließt in die andere Richtung
der Strom für Pi 5, Lüfter und alles, was am Pi hängt. Deshalb:

- **Nie gleichzeitig USB-C am Pi und Netzteil am Amp2** - auch nicht kurz zum
  Testen.
- Ein vertauschter Kontakt legt 5 V auf Pins, die nur 3,3 V vertragen -
  daher die Pflicht-Prüfung oben.
- Nach dem Zusammenbau prüfen: `vcgencmd get_throttled` sollte `0x0` zeigen
  (keine Unterspannung); bei Aussetzern oder Neustarts unter Last zuerst hier
  ansetzen. Ob die 5-V-Versorgung des Amp2 für den kompletten Aufbau reicht,
  ist noch **nicht an echter Hardware verifiziert**.

Die genaue Belastbarkeit der 5-V-Versorgung und das zulässige Netzteil
stehen im Datenblatt des Amp2 (HiFiBerry-eigene Seite) - vor dem
endgültigen Aufbau dort noch einmal gegenprüfen.

## AirPlay (optional, shairport-sync)

**Kein zusätzliches Kabel, kein zusätzlicher Chip** - AirPlay läuft komplett
über WLAN und dieselbe HiFiBerry-Ausgabe, die OwlBox ohnehin schon nutzt.
Ein optionales Software-Add-on: `sudo ./scripts/install.sh airplay`
installiert [shairport-sync](https://github.com/mikebrady/shairport-sync),
den etablierten Open-Source-AirPlay-Empfänger für Linux, als eigenen
systemd-Dienst - **bewusst nicht** Teil von `sudo ./scripts/install.sh`
(bzw. `all`) ohne Argument, da es kein Kernbestandteil der Box ist, sondern
ein optionales Extra für Eltern, die vom Handy/Mac aus eigene Musik über
denselben Lautsprecher abspielen wollen, ohne einen Chip aufzulegen.

**Zusammenspiel mit der eigentlichen Wiedergabe:** mpv (für Geschichten) und
shairport-sync (für AirPlay) würden sich sonst dasselbe ALSA-Gerät streitig
machen bzw. - schlimmer - beide gleichzeitig hörbar übereinanderlaufen.
Gelöst über automatisches Ducking statt gemeinsamer ALSA-Nutzung:
shairport-sync ruft über seine `sessioncontrol`-Hooks
(`run_this_before_play_begins`/`run_this_after_play_ends`, siehe
`/etc/shairport-sync.conf`, geschrieben vom Installer) zwei kleine Skripte
auf (`scripts/airplay-session-start.sh`/`-end.sh`, per `curl` gegen
`127.0.0.1:5000`), die wiederum `Engine.airplay_session_started()`/
`_ended()` antriggern:

- **Session-Start**: läuft gerade eine Geschichte, wird sie pausiert
  (Position wie gewohnt gespeichert) - lief nichts, passiert nichts.
- **Session-Ende**: nur falls der Start-Hook tatsächlich pausiert hat, wird
  die Geschichte wieder fortgesetzt. Eine Geschichte, die schon vorher aus
  einem anderen Grund pausiert war (z.B. Einschlaf-Timer), bleibt pausiert.

Auf dem Kiosk-Display erscheint währenddessen unten rechts ein kleines
„📡 AirPlay"-Abzeichen (`owlbox/web/static/js/player.js`, gespeist aus
`state.airplay.active`), damit auf einen Blick klar ist, warum eine
Geschichte gerade pausiert wirkt.

Die beiden `/api/airplay/session-start`/`-end`-Endpunkte (siehe
`owlbox/web/api.py`) sind bewusst **nicht** `@admin_required` - ein
headless laufendes Systemd-Skript kann keinen Login-Flow durchlaufen -
stattdessen auf lokale Aufrufe beschränkt (`request.remote_addr` gegen
`127.0.0.1`/`::1` geprüft, nicht spoofbar wie ein Header). Genau das ist
shairport-sync als lokal laufender Dienst auf demselben Pi immer.

**AirPlay-Version:** das Debian/Raspberry-Pi-OS-Paket unterstützt AirPlay 1
(von praktisch jeder AirPlay-Quell-App weiterhin akzeptiert, nur ohne
AirPlay 2s Mehrraum-/„Gerade läuft"-Zusatzfunktionen). AirPlay 2 bräuchte
einen Build aus dem Quellcode mit zusätzlichen Abhängigkeiten (`nqptp`,
`libplist`, `libsodium`, `libavahi-client`) - zu fehleranfällig, um das
blind ohne echte Hardware zum Gegenprüfen zu skripten; bei Bedarf siehe
shairport-sync-eigene Doku.

**Noch nicht an echter Hardware verifiziert** - wie der Rest dieser Datei
für die aktuelle Pi-5-Ausbaustufe: weder der `apt install shairport-sync`-
Ablauf noch das tatsächliche Ducking-Verhalten (Pause/Fortsetzen im
richtigen Moment, kein hörbares Überlappen) wurden bisher an einem echten
Gerät gegengeprüft, nur die OwlBox-eigene Seite (Engine-Methoden, API-
Endpunkte, Kiosk-Abzeichen) über die Testsuite bzw. den Simulationsmodus.

## Mehrraum-Wiedergabe (optional, Snapcast)

Mehrere OwlBoxen im selben Haus/WLAN können denselben Ton synchron
wiedergeben - eine Box ist die **Hauptbox**, alle anderen **Slave-Boxen**
geben nur deren Ton aus. Löst das über [Snapcast](https://github.com/badaix/snapcast),
dasselbe "auf ein bewährtes, dafür gebautes externes Tool setzen statt
selbst ein Sync-Protokoll erfinden" wie bei AirPlay/shairport-sync oben.

**Architektur:** Die Hauptbox schreibt ihren Ton statt direkt auf die
HiFiBerry-ALSA-Karte in eine benannte Pipe (`/tmp/owlbox-multiroom.fifo`,
siehe `owlbox/player.py`s `_audio_output_args` - nur wenn eine Rolle aktiv
ist, der Standard-Ein-Box-Betrieb bleibt komplett unverändert). `snapserver`
liest diese Pipe und verteilt den Ton synchron an alle verbundenen
`snapclient`-Instanzen. **Jede Box, die tatsächlich Ton macht - die
Hauptbox eingeschlossen** - läuft dabei selbst als `snapclient`
(`owlbox-snapclient.service`, siehe `systemd/owlbox-snapclient.service`):
die Hauptbox hört ihren eigenen weitergereichten Stream über `127.0.0.1`
genauso wie jede Slave-Box den echten Netzwerknamen der Hauptbox. Welchen
Host der eigene `snapclient` ansteuert, steht in einer einfachen Textdatei
(`/tmp/owlbox-multiroom-host.txt`), die die App selbst schreibt (kein
sudo nötig) - nur das (Neu-)Starten des systemd-Dienstes selbst braucht
die passwortlose sudo-Regel aus `scripts/install.sh`.

**Installation:**

```bash
sudo ./scripts/install.sh multiroom
```

Installiert `snapserver`+`snapclient`+`avahi-utils`, schreibt
`/etc/snapserver.conf` (Pipe-Quelle, `sampleformat=48000:16:2` - muss exakt
zu `player.py`s eigener `--audio-samplerate`/`--audio-channels`/
`--audio-format` passen, beide Seiten sind dieses Projekts eigener Code),
richtet `owlbox-snapclient.service` ein und legt die Pipe an - all das
bewusst **ohne** etwas zu aktivieren/starten, das hängt von der später
gewählten Rolle ab. Eine Ausnahme: `owlbox-mdns.service` (Selbstankündigung
im Netzwerk, siehe unten) läuft sofort, unabhängig von jeder Rolle - eine
Box muss auffindbar sein, bevor irgendeine Rolle überhaupt gewählt werden
kann.

**Automatische Erkennung (kein manuelles Verknüpfen):** Jede Box mit
installierter `multiroom`-Stufe meldet sich per mDNS im Netzwerk an
(`avahi-publish-service`, derselbe Avahi-Dienst, der schon `<hostname>.local`
bereitstellt - siehe `systemd/owlbox-mdns.service`) und durchsucht beim
Laden von Einstellungen > Netzwerk automatisch das Netzwerk nach anderen
OwlBoxen (`avahi-browse`, siehe `owlbox/multiroom.py`s `discover_peers`).
Gefundene Boxen erscheinen unter "Andere OwlBoxen im Netzwerk" von selbst -
nichts einzutragen, auf keiner der Boxen. Ein manuelles Eintragen per
Name+Hostname/IP bleibt als Rückfallebene bestehen (z.B. für ein WLAN mit
Client-Isolation, wo mDNS nicht durchkommt).

**Komplett deaktivierbar:** Die ganze Funktion ist standardmäßig aus
(auf jeder Box einzeln, wie jedes andere optionale Add-on in dieser App).
Solange "Mehrraum-Wiedergabe aktivieren" nicht angehakt ist, tut die Box
nichts dergleichen - keine mDNS-Netzwerksuche, kein Abfragen anderer Boxen,
kein Snapcast. Wer die Funktion nie nutzen möchte, muss nichts weiter tun.

**Einrichtung:**

1. Auf jeder beteiligten Box: `sudo ./scripts/install.sh multiroom`.
2. Auf jeder beteiligten Box: Einstellungen > Netzwerk > "Mehrraum-Wiedergabe
   aktivieren" anhaken, speichern.
3. Auf **genau der einen** Box, die den Ton vorgeben soll: zusätzlich "Diese
   Box ist die Hauptbox" aktivieren, speichern, `owlbox.service` neu starten.

Das war's - jede andere Box mit installierter `multiroom`-Stufe und
aktivierter Mehrraum-Wiedergabe erkennt automatisch (per periodischem
`/api/state`-Abruf bei jeder bekannten Box, `Engine._check_multiroom`, alle
15s), dass eine Hauptbox aktiv ist, und schaltet sich selbst als Slave-Box
dazu, ganz ohne eigenen Rollen-Schalter. Wird der Hauptbox-Schalter wieder
ausgeschaltet oder auf eine andere Box verschoben, folgen alle automatisch
dorthin bzw. fallen in den normalen Einzelbetrieb zurück. Wird die
Mehrraum-Wiedergabe selbst wieder deaktiviert, schaltet sich diese Box sofort
komplett ab (auch als Hauptbox, falls sie gerade eine war) und hört auf,
andere Boxen abzufragen.

**Hauptbox wechseln:** Einfach auf der neuen Box den Haken setzen - die
alte schaltet sich von selbst wieder aus, kein vorheriges manuelles
Deaktivieren nötig. Dahinter steckt kein Raten: jede Box merkt sich beim
Aktivieren einen Zeitstempel ("seit wann bin ich Hauptbox") und meldet ihn
über dasselbe `/api/state` mit. Beanspruchen zwei Boxen die Rolle
gleichzeitig, gewinnt schlicht die mit dem späteren Zeitstempel - die
ältere erkennt das bei ihrem eigenen nächsten Check (auch eine Hauptbox
fragt weiterhin regelmäßig bei ihren bekannten Boxen nach, gerade um genau
das zu bemerken), schaltet ihren eigenen Haken automatisch aus und wird
selbst zur Slave-Box der neuen Hauptbox. Jede Box kommt dabei unabhängig
zum exakt gleichen Ergebnis, ohne dass eine Box einer anderen einen Befehl
schickt.

Ein Klick auf "Öffnen" neben einem gefundenen Peer wechselt direkt in
dessen Verwaltungsoberfläche (`http://<host>:5000/admin`) - praktisch, um
mehrere Boxen zu verwalten, ohne sich jeden Hostnamen einzeln zu merken.
Der grüne/graue Punkt davor ist ein kurzer Erreichbarkeits-Check beim Laden
der Seite, kein Dauer-Polling; ein 🔊-Symbol markiert, welche Box gerade
die Hauptbox ist.

**Sicherheit:** Die automatische Rollenübernahme fragt ausschließlich beim
schon länger öffentlichen, unauthentifizierten `/api/state` jeder Box nach
(genau das, was auch das Kiosk-Display selbst abfragt) - keine neuen
Zugangsdaten, kein gemeinsames Geheimnis zwischen den Boxen, keine
Fernsteuerung einer Box durch eine andere. Jede Box wendet eine Rolle
ausschließlich auf sich selbst an.

**Lautstärke/Hinweistöne:** Die Hauptbox steuert Lautstärke weiterhin über
den echten Hardware-Mixer (`amixer`, siehe `player.py`s `AlsaMixer`) -
unverändert, unabhängig davon, ob mpv gerade in die Pipe oder direkt auf
die Karte schreibt. `owlbox-snapclient.service` läuft deshalb explizit mit
`--mixer none`, damit Snapcast keine eigene Lautstärkeregelung obendrauf
legt. Hinweistöne (`feedback.play_chime`) laufen weiterhin über `aplay`,
seit Kurzem aber wie mpv/`snapclient` selbst über das dmix-Gerät `owlbox`
(`/etc/asound.conf`, siehe „Kein Ton" in `docs/staged-setup.md` sowie
`audio.alsa_device` weiter oben) statt direkt über eine rohe `hw:X,Y`-Karte -
an echter Hardware bestätigt: ohne dmix hielt mpv (`--idle=yes`) die rohe
Karte durchgehend offen, wodurch `aplay` sie praktisch nie öffnen konnte und
Hinweistöne komplett ausblieben, nicht nur gelegentlich. Kollidiert trotz
dmix trotzdem mal etwas, wird der Chime übersprungen und als WARNING
geloggt (siehe `owlbox/feedback.py`), exakt dasselbe bekannte Verhalten wie
beim AirPlay-Ducking oben - keine neue Fehlerklasse.

**Noch nicht an echter Mehrgeräte-Hardware verifiziert** - deutlich mehr
noch als bei AirPlay: weder die `snapserver`/`snapclient`/`avahi-utils`-
Paketinstallation, noch die genauen Kommandozeilenflags in
`systemd/owlbox-snapclient.service`/`owlbox-mdns.service`, noch das
tatsächliche mDNS-Auffinden über `avahi-browse`s Ausgabeformat, noch (am
wichtigsten) die tatsächliche Sample-genaue Synchronisation über mehrere
echte Geräte hinweg wurden bisher getestet - nur die OwlBox-eigene Seite
(automatische Rollenübernahme, Peer-Erkennung, Audio-Routing-Logik in
`player.py`) über die Testsuite und den Simulationsmodus. Vor dem
Erstaufbau lohnt sich ein Blick in die Snapcast- und Avahi-eigene
Dokumentation, um die hier getroffenen Annahmen (Paketnamen,
`snapserver.conf`-Syntax, `snapclient`-Flags, `avahi-browse -p`-Format)
gegenzuprüfen.

## RC522 RFID-Leser (Hardware-SPI0)

Der RC522 hängt an SPI0, dem Hardware-SPI-Bus des Pi (`/dev/spidev0.0`,
CE0). Grund, warum das möglich ist: SPI1 liegt auf GPIO18-21, exakt den
Pins, die der HiFiBerry für I2S-Ton braucht - SPI0 ist mit dem aktuellen
DSI-Touch-Display aber frei (anders als beim frühren SPI-Display, dessen
Overlay beide Chip-Selects von SPI0 belegte). SPI selbst muss aktiviert
sein (macht `scripts/install.sh` via `raspi-config nonint do_spi 0`).

| RC522 Pin | Raspberry Pi | Config-Feld |
|-----------|--------------|-------------|
| VCC       | 3.3V (**nicht 5V!**) | - |
| GND       | GND          | - |
| RST       | GPIO26       | `rfid.reset_pin` |
| SDA (CS)  | GPIO8 (SPI0 CE0) | - |
| SCK       | GPIO11 (SPI0 SCLK) | - |
| MOSI      | GPIO10 (SPI0 MOSI) | - |
| MISO      | GPIO9 (SPI0 MISO)  | - |
| IRQ       | nicht verbunden | - |

Die `mfrc522`-Python-Bibliothek spricht den Bus direkt über `spidev` an,
kein Bit-Banging mehr nötig - siehe `owlbox/rfid/mfrc522_reader.py` für
Details. (Die frühere Software-SPI-Implementierung, `owlbox/rfid/soft_spi.py`,
bleibt im Repo bestehen - getestet, weiterverwendbar, aber seit dieser
Umstellung nicht mehr der Standardpfad.)

**UID-Länge:** `read_uid()` liest die volle UID: 4 Byte bei MIFARE Classic,
7 Byte bei NTAG213/215/216 und MIFARE Ultralight (Cascade Level 2 nach
ISO 14443-3). Ältere Versionen speicherten bei 7-Byte-Chips nur die
verkürzte Kennung `88` + 3 Byte. `owlbox/repository.py` (`migrate_legacy_uid`)
stellt Geschichten- und Funktions-Chips (samt Hörposition) beim ersten Auflegen
auf die volle UID um. Eltern-Chips bewusst nicht: Die verkürzte Kennung ist bei
NTAGs einer Charge nicht eindeutig, ein fremder Chip könnte sonst zum Login-Chip
werden - Eltern-Chips mit 7-Byte-UID unter RFID-Tags neu anlegen.

**Wichtig, an echter Hardware bestätigt:** Der RC522-Reset-Pin läuft über
`lgpio` (`owlbox/rfid/lgpio_compat.py`), **nicht** über `RPi.GPIO` - obwohl
die `mfrc522`-Bibliothek intern eigentlich fest auf `RPi.GPIO` setzt (wird
per `unittest.mock.patch` umgeleitet, nur für diesen einen Pin - die
SPI-Datenleitungen selbst laufen über den Kernel-`spidev`-Treiber, gar nicht
über GPIO). Grund: `gpiozero` (Taster/Encoder) braucht auf aktuellen
Kerneln zwingend `lgpio`, weil `RPi.GPIO`s eigene Kantenerkennung dort mit
„Failed to add edge detection" abbricht. `RPi.GPIO` zeigte in diesem
Prozess außerdem selbst für Pins, die sonst nichts anfasst, sofort „already
in use"-Warnungen - ein Zeichen, dass es auf diesem Kernel generell nicht
sauber läuft. Deshalb läuft die komplette GPIO-Ansteuerung dieses Projekts
konsistent über `lgpio`, nirgends mehr über `RPi.GPIO`.

**Auf dem Pi 5 kommt eine zweite, noch nicht an echter Hardware verifizierte
Ebene desselben Themas dazu:** die echte `RPi.GPIO`-Bibliothek unterstützt
den Pi 5 gar nicht - `import RPi.GPIO` bricht dort ab, bevor `mfrc522`
überhaupt fertig importiert ist, also bevor dieses Projekt die Chance hat,
irgendetwas umzuleiten. `requirements.txt` installiert deshalb `rpi-lgpio`
(ein Drop-in-Ersatz, installiert sich unter demselben `RPi.GPIO`-Namen,
läuft aber selbst schon auf `lgpio`) statt der echten `RPi.GPIO` - siehe
„Raspberry Pi 5: was sich geändert hat" oben für den genauen Grund.
Zusätzlich sucht `owlbox/gpio_chip.py` den richtigen `lgpio`-Chip über
seinen Namen (`pinctrl-rp1` auf dem Pi 5) und stellt RFID-Leser und
gpiozero auf denselben Chip ein – siehe oben.

**Historischer Hintergrund zum Lautstärke-Encoder auf GPIO1 statt GPIO17:**
Das frühere SPI-Display beanspruchte zusätzlich zu SPI0 CE0/CE1 auch
**GPIO17 als Interrupt-Pin („pendown") für den (nie verdrahteten) Touch-
Controller** - fest im damaligen Overlay einprogrammiert, unabhängig davon,
ob Touch physisch angeschlossen war. Deshalb liegt der Lautstärke-Encoder-CLK
auf **GPIO1** (ID_SC, konventionell für ein HAT-ID-EEPROM reserviert, hier
aber echt frei, da der HiFiBerry ohnehin per manueller `dtoverlay`-Zeile
statt EEPROM-Erkennung konfiguriert wird). Mit dem neuen DSI-Display war
GPIO17 zwischenzeitlich wieder frei - inzwischen aber wieder belegt, siehe
„Zweiter Dreh-Encoder für Helligkeit" unten (dessen Taster für den
Nachtmodus). Die Verkabelung des Lautstärke-Encoders bleibt trotzdem auf
GPIO1, um nicht ohne Grund vom dokumentierten Standard abzuweichen.

## Taster (vor/zurück)

Als Taster kommen Cherry-MX-Switches (3-Pin-Variante) zum Einsatz. Elektrisch
sind das ganz normale Momentary-Schalter (schließt nur beim Drücken, öffnet
sonst) - dieselbe Verdrahtung wie jeder andere Taster:

- Von den 3 Pins sind nur die **beiden Metall-Pins** die elektrischen
  Kontakte (die sich diagonal gegenüberliegen); der dritte, meist aus
  Kunststoff, ist nur ein mechanischer Halteclip fürs Gehäuse/die Platine
  und hat keine elektrische Funktion - er muss nirgends angeschlossen werden.
- Jeweils einer der beiden Metall-Pins an GPIO, der andere an GND. Kein
  externer Widerstand nötig, der interne Pull-up wird von gpiozero aktiviert.
- Da Cherry-MX-Switches (anders als billige Blechtaster) sehr sauber
  prellen, reicht die Default-Entprellzeit (`gpio.bounce_time`, 50ms)
  komfortabel aus.

| Funktion | BCM Pin |
|----------|---------|
| Zurück   | 6       |
| Weiter   | 5       |

Kurz drücken springt zum vorherigen/nächsten Track. Gedrückt halten (länger
als `gpio.seek_hold_seconds`, Default 0.4s) spult stattdessen im aktuellen
Track vor/zurück, in Schritten von `gpio.seek_step_seconds` (Default 10s) -
kein Trackwechsel, solange gehalten wird.

## Dreh-Encoder mit Taster (KY-040)

| Encoder Pin | Raspberry Pi |
|-------------|--------------|
| CLK         | GPIO1 (nicht 17 - siehe „RC522 RFID-Leser" weiter oben) |
| DT          | GPIO27       |
| SW          | GPIO22       |
| +           | 3.3V         |
| GND         | GND          |

Das KY-040-Modul bringt eigene Pull-up-Widerstände für CLK/DT mit; die
zusätzlich von gpiozero aktivierten Pull-ups des Pi stören dabei nicht
(einfach parallel). Für den Taster (SW) hat das Modul in der Regel
**keinen** eigenen Pull-up - das übernimmt `gpiozero.Button(pull_up=True)`
in `owlbox/controls/gpio_controls.py`, hier also nichts weiter nötig.

Drehen ändert die Lautstärke (Schritweite `audio.volume_step`), Drücken
schaltet Play/Pause um. Ein langer Druck (`gpio.shutdown_hold_seconds`,
Default 4s) fährt den Pi sicher herunter - praktisch für ein Kindergerät
ohne Zugriff auf ein Terminal. Auf 0 setzen, um das abzuschalten.

**Pi 5 nach dem Herunterfahren wieder einschalten** (egal ob per
Encoder-Langdruck, Einschlaf-Timer, Funktions-Chip „Pi herunterfahren“ oder
Web-UI):

1. Netzteil an der Hohlbuchse des Amp2 abziehen.
2. Etwa 10 Sekunden warten (startet er danach nicht, beim nächsten Mal 30 s).
3. Netzteil wieder einstecken.

Ab Werk bleibt der Pi 5 nach dem Herunterfahren im Halt-Zustand (zieht noch
etwa 1-1,4 W, der Amp2 kommt dazu).

### Pi 5 komplett ausschalten (optional, nur nach Messung)

Mit der Bootloader-Einstellung `POWER_OFF_ON_HALT=1` schaltet der Pi 5 beim
Herunterfahren auch seine 3,3 V ab (laut Raspberry-Pi-Doku ~0,01 W statt
~1,3 W). **Nicht freigegeben ohne diese Messung** (pinnible-peter): Der Amp2
liefert weiter 5 V auf die Leiste (Pin 2/4). Erzeugt er eigene 3,3 V oder hat
er Pull-ups auf eigene 3,3 V, speist er in den abgeschalteten Pi zurück. Das
gilt auch für ein Display, dessen 5-V-Ader an Pin 4 hängt.

**Messung 1 – ohne Pi** (wie Schritt 4 in
[amp2-halterung/LIESMICH.md](hardware/amp2-halterung/LIESMICH.md)): Pi
abgezogen, nur Netzteil am Amp2, Multimeter „V⎓“ 20 V, schwarz an Pin 6 (GND),
rot an Pin 1 und an Pin 17 (beide 3V3). Die Werte aus Schritt 4 gelten, wenn
sie notiert sind.
- beide etwa **0 V** → weiter mit Messung 2.
- einer etwa **3,3 V** → der Amp2 erzeugt eigene 3,3 V: **Komplett-Aus nicht
  einschalten.** Fertig.

**Vorsicht beim Messen unter Strom:** Pin 1 liegt direkt neben Pin 2 (5 V),
Pin 6 neben Pin 4 (5 V). Eine Messspitze, die zwei Kontakte gleichzeitig
berührt, legt 5 V auf die 3,3 V des Pi (zerstört ihn) oder schließt 5 V gegen
Masse kurz. Nur dünne Spitzen, immer genau einen Kontakt, Multimeter nur auf
„V⎓“ (nie auf Strom oder Durchgang, solange Strom anliegt).

**Freischalten** (nur wenn Messung 1 an Pin 1 und Pin 17 etwa 0 V ergab):

    sudo touch /etc/owlbox-komplett-aus
    sudo owlbox-install
    sudo reboot

**Messung 2 – im ausgeschalteten Zustand:** Box herunterfahren (Encoder lang
drücken), warten bis Display und grüne LED am Pi aus sind. Schwarze Spitze
an Pin 39 (GND, weit weg von den 5-V-Pins; am besten mit Klemme). Pins
**1, 3, 5, 7, 8, 10, 11, 12, 17, 27, 28, 35, 38, 40** müssen jeweils
**unter 0,3 V** liegen. Pin 2/4: ~5 V sind normal. Hintergrundbeleuchtung des
Displays muss dunkel sein.
- Ein Pin mit **0,3 V oder mehr** → **sofort Netzteil ziehen** (der Pi soll
  nicht länger so gespeist werden), ~10 s warten, einstecken, Pi startet.
  Dann zurücknehmen: `sudo rm /etc/owlbox-komplett-aus`, dann
  `sudo rpi-eeprom-config --edit`, die Zeilen `POWER_OFF_ON_HALT=1` und
  `WAKE_ON_GPIO=0` löschen (oder `POWER_OFF_ON_HALT=0`), speichern,
  `sudo reboot`. Kontrolle nach dem Neustart: `rpi-eeprom-config` zeigt kein
  `POWER_OFF_ON_HALT=1` mehr. Komplett-Aus danach nicht wieder freischalten.
- Danach 3- bis 5-mal Netzteil ziehen, ~10 s warten, einstecken – der Pi muss
  jedes Mal starten.

## Zweiter Dreh-Encoder für Helligkeit (KY-040)

Gehört zum Standardaufbau, zusammen mit dem dimmbaren Backlight oben -
dasselbe KY-040-Modul wie beim Lautstärke-Encoder, diesmal **mit** Taster
(anders als früher, s.u. warum):

| Encoder Pin | Raspberry Pi |
|-------------|--------------|
| CLK         | GPIO23       |
| DT          | GPIO12       |
| SW          | GPIO17 (`gpio.brightness_encoder_switch`) |
| +           | 3.3V         |
| GND         | GND          |

Drehen ändert die Helligkeit (Schrittweite `gpio.brightness_step`, Standard
5%), sofort und rein manuell - es gibt kein automatisches Dimmen. Das
Waveshare-Display kann laut Auftraggeber seine Helligkeit auch eigenständig
per Touch regeln - diese Box nutzt das **bewusst nicht**, ausschließlich
den Encoder/die Web-UI. Beide gleichzeitig zu verwenden würde die hier
gespeicherte `brightness`-Einstellung und die tatsächliche
Display-Helligkeit auseinanderlaufen lassen, ohne dass OwlBox davon etwas
mitbekommt - die Touch-Helligkeitsregelung des Displays also am besten gar
nicht erst anfassen.

**An echter Hardware bestätigt:** der Encoder dimmt das Display jetzt auch
sichtbar - siehe „Zur Hintergrundbeleuchtung" oben für den dabei
verwendeten Mechanismus (Sysfs-Backlight-Gerät, automatisch erkannt).

**Nachtmodus, noch nicht an echter Hardware verifiziert:** Ein Druck auf den
Taster (SW) schaltet zwischen der normalen ("Tag"-)Helligkeit und einer
separat konfigurierbaren, oft deutlich dunkleren Nachtmodus-Helligkeit um -
konfigurierbar in Einstellungen → Anzeige (`night_brightness`, Standard 5%).
Anders als die normale Helligkeit darf die Nachtmodus-Helligkeit bewusst
unter die dort eingestellte Minimal-Helligkeit gehen, das ist der ganze
Zweck. Kein Zeitplan - bleibt aktiv, bis erneut gedrückt wird, außer über
einen Neustart hinweg (startet immer im Tag-Modus). Ändert sich die
Helligkeit während des Nachtmodus direkt (Schieberegler, Drehen an
demselben Encoder), beendet das den Nachtmodus automatisch, statt den neuen
Wert beim nächsten Tastendruck wieder zu verwerfen - siehe
`Engine.toggle_night_mode`/`Engine._exit_night_mode_without_restoring_locked`
in `owlbox/engine.py`. `gpio.brightness_encoder_switch` auf `null` setzen,
um den Taster unverdrahtet zu lassen und die Funktion nur über die Web-UI
nutzbar zu machen (dort geht sie immer, unabhängig von diesem Pin).

Damit Shutdown/Neustart (auch über die Web-UI unter Einstellungen bzw.
über einen "Pi neu starten"/"WLAN aus"-Funktions-Chip, siehe unten), der
Update-Button auf der Info-Seite (startet nur den `owlbox`-Dienst neu, nicht
den ganzen Pi) sowie der Gerätename in Einstellungen > System (siehe unten)
ohne Passwortabfrage funktionieren, braucht der Service-User `owlbox`
passwortloses sudo dafür. **`scripts/install.sh` richtet das automatisch ein**
(`/etc/sudoers.d/owlbox`, syntaxgeprüft per `visudo -c` vor dem Einspielen) -
hier nur zur Referenz bzw. zum manuellen Nachtragen auf einer Installation von
vor dieser Automatisierung:

```
owlbox ALL=(ALL) NOPASSWD: /sbin/shutdown, /usr/bin/nmcli, /usr/bin/systemctl restart --no-block owlbox, /usr/bin/hostnamectl set-hostname *
```

**Wichtig:** Die Argumente müssen exakt so dastehen wie hier gezeigt (inklusive
`--no-block`) - sudo vergleicht die komplette Befehlszeile, nicht nur den
Programmnamen. Fehlt `--no-block` in der sudoers-Zeile, meldet der
Update-Button auf der Info-Seite beim Neustart `sudo: a password is required`,
weil der tatsächlich ausgeführte Befehl dann nicht mehr zur Regel passt. Ein
einfaches `git pull` reicht auf einem Bestandssystem nicht, um eine bereits
vorhandene `/etc/sudoers.d/owlbox` zu aktualisieren - dafür entweder
`sudo owlbox-install` erneut laufen lassen oder die Zeile per
`sudo visudo -f /etc/sudoers.d/owlbox` von Hand anpassen.

### Gerätename (mehrere OwlBoxen im selben Haus/WLAN unterscheiden)

Einstellungen > System > "Gerätename" ändert den echten Linux-Hostnamen des
Pi selbst (`hostnamectl set-hostname`, siehe `owlbox/system_info.py`), nicht
nur eine kosmetische Anzeigebezeichnung. Freitext wird dabei automatisch in
einen gültigen Namen umgewandelt (Kleinbuchstaben/Ziffern/Bindestriche, siehe
`normalize_hostname`) - "Kinderzimmer!" wird z.B. zu "kinderzimmer". Der neue
Name erscheint sofort oben neben "OwlBox" auf jeder Verwaltungsseite (nicht
auf dem Kiosk-Display, `player.html` bindet `_admin_nav.html` gar nicht erst
ein) sowie im Browser-Tab-Titel - beides über `/api/system/hostname` (GET),
live bei jedem Seitenaufruf abgefragt statt in einer eigenen DB-Spalte
dupliziert, damit es nie mit dem echten Hostnamen auseinanderlaufen kann.

Für volle Erreichbarkeit unter dem neuen `<name>.local` im ganzen Netzwerk
(mDNS/Avahi - bei Raspberry Pi OS vorinstalliert, keine eigene Einrichtung
nötig) empfiehlt sich danach ein Neustart, da avahi-daemon eine
Laufzeit-Umbenennung nicht unbedingt von selbst bemerkt.

## Fallback-Hotspot (WLAN-Recovery)

Ist WLAN eingeschaltet, aber für `network.hotspot_after_seconds` (Standard
60s) mit keinem Netzwerk verbunden - z.B. weil das Heimnetz sein Passwort
geändert hat oder der Pi an einen neuen Ort umgezogen ist - macht der Pi
automatisch seinen eigenen Access Point auf (`nmcli device wifi hotspot`),
statt komplett unerreichbar zu bleiben. SSID und Passwort (aus
`config.yaml` unter `network:`, Standard `OwlBox-Setup` /
`owlbox-setup`) werden dafür auf dem Kiosk-Display (Banner oben) und im
Admin-Bereich (Home und Einstellungen → WLAN) angezeigt, inklusive der
URL, unter der die Einstellungen-Seite dann im Hotspot erreichbar ist
(normalerweise `http://10.42.0.1:5000/admin` - NetworkManagers
Standard-Adresse für einen geteilten Access Point).

Ablauf: mit einem Laptop/Handy in dieses WLAN einwählen, die angezeigte
URL öffnen, unter Einstellungen → WLAN das eigentliche Netzwerk
auswählen/verbinden. Sobald das klappt, beendet der Pi den Hotspot von
selbst wieder. Solange keine echte Verbindung zustande kommt, prüft er
außerdem alle `network.hotspot_retry_interval_seconds` (Standard 120s)
kurz, ob ein bereits bekanntes Netzwerk wieder in Reichweite ist, und
schaltet dann automatisch zurück.

Das WLAN-Radio explizit auszuschalten (Einstellungen oder
"WLAN aus"-Funktions-Chip) wird respektiert - der Hotspot startet dann
nicht automatisch.

**Sicherheitshinweis**: Das Standardpasswort `owlbox-setup` steht so im
Repo und ist damit öffentlich bekannt - für den Einsatz in einer Umgebung,
in der Fremde in Funkreichweite kommen könnten, unbedingt in
`config.yaml` ein eigenes Passwort setzen.

## DSI-Display: kein separater Treiber-Installer nötig

Im Gegensatz zum früheren 3,5"-SPI-Display (das einen virtuellen-HDMI-Trick,
`fbcp` und den alten Legacy-Grafiktreiber brauchte, um überhaupt ein Bild zu
zeigen) kommt das aktuelle DSI-Display an einem normalen Raspberry Pi OS
Bookworm-Image **ohne Treiber-Installer, ohne extra Paket** aus - nur die
eine `dtoverlay=`-Zeile aus dem Anschluss-Abschnitt oben ist nötig, sonst
nichts. Empfohlenes Basis-Image bleibt **Raspberry Pi OS Lite, 64-bit**
(ohne Desktop-Umgebung) - der Kiosk startet X selbst nur für Chromium
(siehe unten), eine mitinstallierte Desktop-Umgebung (lightdm, LXDE) würde
beim Boot nur unnötig Zeit kosten, ohne dass sie je zu sehen wäre. Wichtig
ist nur: der moderne KMS-Grafiktreiber (`vc4-kms-v3d`) bleibt **aktiv**
(Bookworm-Standard) - er wurde beim alten SPI-Display extra deaktiviert,
das ist mit einem DSI-Display nicht mehr nötig und würde die
GPU-Beschleunigung sogar wieder kosten.

### Falls es doch ein anderes Board ist

Sollte es ein anderes DSI-Board als das oben genannte Waveshare-Modell
sein, oder falls Waveshare für dieses Modell zwischenzeitlich ein anderes
Vorgehen dokumentiert als oben angenommen: gerne kurz Bescheid geben, dann
passe ich diese Seite an.

## Kiosk-Autostart (Chromium fullscreen, ohne Desktop-Umgebung)

Da die Basis "Lite" **keine** Desktop-Umgebung mitbringt, gibt es auch kein
lightdm/LXDE, in das sich der Kiosk einhängen könnte. Stattdessen startet
ein eigener systemd-Dienst (`owlbox-kiosk.service`) X direkt selbst (per
`startx`), übernimmt dafür `tty1` und lässt `scripts/kiosk.sh` (das Chromium
im Kiosk-Modus startet) als einzigen "Client" laufen - keine Fensterleiste,
kein Dateimanager-Desktop, kein Panel. Mit aktivem KMS-Treiber findet X's
eigener, automatisch gewählter "modesetting"-Treiber `/dev/dri/card0` von
selbst - keine eigene Xorg-Konfiguration nötig (anders als beim alten
Display, das X explizit auf einen Framebuffer-Treiber zwingen musste).

**Autostart einrichten:**

```
# X ohne Display-Manager erlauben:
cat > /etc/X11/Xwrapper.config <<'EOF'
allowed_users=anybody
needs_root_rights=yes
EOF

sudo cp /opt/owlbox/systemd/owlbox-kiosk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now owlbox-kiosk.service
```

`owlbox-kiosk.service` bringt `Conflicts=getty@tty1.service` schon mit, muss
also `getty@tty1.service` nicht extra deaktiviert bekommen - läuft aber
sauberer, wenn man es trotzdem tut (`sudo systemctl disable getty@tty1.service`),
damit dort kein ungenutzter Login-Prompt mehr mitstartet.

Läuft doch eine volle Desktop-Umgebung (z.B. weil bewusst die volle Variante
statt Lite geflasht wurde), lässt sich der Kiosk alternativ ganz klassisch
über deren Autostart-Datei einhängen: `~/.config/lxsession/LXDE-pi/autostart`
um die Zeile `@/opt/owlbox/scripts/kiosk.sh` ergänzen.

`owlbox-kiosk.service` läuft bewusst mit niedrigerer CPU-/IO-Priorität als
`owlbox.service` (`Nice=15`, `IOSchedulingClass=best-effort`,
`IOSchedulingPriority=7`). Grund: Chromium läuft auf dieser Hardware
komplett softwaregerendert (keine GPU-Beschleunigung verfügbar) - ohne eine
Prioritätsdifferenz konkurrieren Chromium und `mpv` (läuft in
`owlbox.service`) mit exakt gleicher Priorität um die knappe CPU eines Pi
3B+. Ein positiver `Nice`-Wert braucht keine besonderen Rechte (nur ein
*negativer*, also höhere Priorität als Standard, würde das) - `install.sh`
trägt das automatisch ein und startet `owlbox-kiosk.service` bei Bedarf
neu, damit die neue Priorität auch ohne kompletten Neustart greift.

**Hinweis für den Pi 5:** Der komplette Rest dieses Abschnitts (Nice-Fix,
die folgenden zwei Korrekturen/Vermutungen zum Knacken, die entfernten
Dauerschleifen) wurde ausschließlich an einem Pi 3B+ untersucht - "die
knappe CPU eines Pi 3B+" trifft auf einen Pi 5 (deutlich schnellere CPU,
zudem echte GPU-Beschleunigung für Chromium grundsätzlich möglich) so
womöglich gar nicht mehr zu. Die Priorisierung selbst bleibt harmlos und
wird nicht entfernt, aber ob sie auf einem Pi 5 überhaupt noch etwas
bewirkt (oder das zugrundeliegende Knack-Problem auf dieser Hardware
überhaupt noch auftritt) ist offen - noch nicht an echter Pi-5-Hardware
verifiziert.

**Korrektur, an echter Hardware geprüft:** Dieser Nice-Fix allein hat das
durchgehende Knacken bei Wiedergabe *nicht* behoben - an echter Hardware
mit dem Fix aktiv knackte es weiterhin. `vcgencmd get_throttled` zeigte
`0x0` (keine Unterspannung/Drosselung), `top` zeigte im knackenden Zustand
noch 62.5% CPU im Leerlauf (Load Average 0.52) und `dmesg` keinerlei
ALSA-/I2S-Fehler - die CPU war also im klassischen Sinn nie wirklich
ausgelastet, der Nice-Unterschied konnte also gar nicht viel bewirken.
Trotzdem bleibt die Priorisierung sinnvoll (kostet nichts, kann in anderen
Situationen helfen) und wurde nicht wieder zurückgenommen.

**Aktuelle, noch nicht an echter Hardware verifizierte Vermutung:** nicht
die *Menge* an CPU-Last war das Problem, sondern *kontinuierliches*
Repaint/Compositing im Kiosk selbst, das auf dem komplett softwaregerenderten
Chromium immer wieder kurze, aber regelmäßige Lastspitzen erzeugt haben
könnte - genug, um `mpv`s Audio-Thread gelegentlich einen Scheduling-Slot
zu kosten, ohne dass das in einer `top`-Momentaufnahme auffällt. Zwei
Dauerschleifen in der Jetzt-läuft-Seite kamen dafür in Frage und wurden
entfernt:

- Der Titel-Marquee-Effekt (langer Titel läuft als Laufschrift durch)
  nutzte eine CSS-`@keyframes`-Animation mit
  `animation-iteration-count: infinite`, die lief, solange ein langer Titel
  angezeigt wurde - nicht nur kurz beim Wechsel. Ersetzt durch einfaches
  Abschneiden mit "…" (`text-overflow: ellipsis`), das nur einmal beim
  Rendern kostet.
- Die VU-Meter-Balkenanzeige (rein dekorativ) randomisierte per
  `setInterval` alle 450ms erneut die Höhe von 5 Balken, samt CSS-
  `transition`, für die komplette Dauer der Wiedergabe. Ersetzt durch eine
  einmalige Randomisierung beim Start der Wiedergabe.

Diese beiden Änderungen sind Stand jetzt **noch nicht auf echter Hardware
getestet** - sie beheben nichts nachweislich, sind aber die nächsten
plausiblen Kandidaten, nachdem `config.txt`, Kernel/ALSA, Stromversorgung
und CPU-Auslastung alle bereits sauber geprüft wurden.
