import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO_ROOT = Path(__file__).resolve().parents[2]
from functools import partial

from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, Spacer, PageBreak, ListFlowable, ListItem

from pdf_common import (
    PAGE_W, PAGE_H, MARGIN, ACCENT_DARK,
    S_H1, S_H2, S_H3, S_BODY, S_BULLET, S_MONO,
    spec_table, note_box, cover_page, draw_header_footer,
    make_toc, TocDocTemplate, style,
)

OUT = str(REPO_ROOT / "owlbox/web/static/docs/OwlBox-Verkabelung.pdf")
TITLE = "OwlBox – Verkabelung"

story = []
S_CODE_BLOCK = style("CodeBlock", fontName="DejaVuSansMono", fontSize=8.3, leading=12,
                      textColor=ACCENT_DARK, backColor=None, spaceAfter=6, leftIndent=8)


def h1(t):
    story.append(PageBreak())
    story.append(Paragraph(t, S_H1))


def h2(t):
    story.append(Paragraph(t, S_H2))


def h3(t):
    story.append(Paragraph(t, S_H3))


def p(t, style=S_BODY):
    story.append(Paragraph(t, style))


def bullets(items, style=S_BULLET):
    story.append(ListFlowable(
        [ListItem(Paragraph(i, style), bulletColor=ACCENT_DARK) for i in items],
        bulletType="bullet", start="•", leftIndent=14,
    ))
    story.append(Spacer(1, 6))


def parts_table(rows):
    return spec_table(
        [["Bauteil", "Spezifikation", "Menge"]] + rows,
        col_widths=[60 * mm, 88 * mm, 22 * mm],
    )


def code(lines):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    from pdf_common import LIGHT_BG, RULE
    txt = "<br/>".join(l.replace("&", "&amp;").replace("<", "&lt;") for l in lines)
    t = Table([[Paragraph(txt, S_CODE_BLOCK)]], colWidths=[PAGE_W - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 6))


# ============================================================ Titelseite
story.append(PageBreak())

# ============================================================ Inhalt
toc = make_toc()
story.append(Paragraph("Inhalt", S_H1))
story.append(toc)

# ============================================================ 1. Zielhardware
h1("1. Zielhardware")
bullets([
    "Raspberry Pi 5 (4GB) mit aktiver Kühlung (siehe Kapitel 3). Ersetzt das früher hier "
    "dokumentierte Pi 3B+; dessen vollständig verifiziertes Setup ist noch in der Git-Historie "
    "dieser Datei zu finden. Noch NICHT an echter Hardware verifiziert.",
    "HiFiBerry Amp2 (I2S-Verstärker-HAT, TAS5756M-Chip) - sitzt wegen des Kühlkörpers NICHT mehr "
    "direkt gestapelt auf dem 40-Pin-Header, sondern hochkant über Nano HAT Hacker und "
    "Winkel-Wannenstecker (Wanne OBEN, siehe Kapitel 3.2). Noch NICHT an echter Hardware verifiziert.",
    "RC522 RFID-Modul (SPI, 13,56 MHz)",
    "Waveshare 5″ DSI Capacitive Touch Display (Modell 5-DSI-TOUCH-A, 720×1280, DSI-Flachbandkabel "
    "für Bild und Touch, optional 2 Jumperkabel für Strom (5 V, GND) laut Waveshare, siehe unten). Ersetzt das früher hier "
    "dokumentierte offizielle Raspberry-Pi-7″-Touch-Display (800×480); dessen Anleitung ist noch "
    "in der Git-Historie dieser Datei zu finden, falls je wieder gebraucht. Noch NICHT an echter "
    "Hardware verifiziert, siehe Kapitel 1.1.",
    "2 Taster (vor/zurück)",
    "1 Dreh-Encoder mit Druckschalter (Lautstärke/Play-Pause)",
    "1 weiterer Dreh-Encoder mit Druckschalter (Helligkeit, Taster schaltet den Nachtmodus, "
    "s.u.)",
])
p("Alle Pin-Angaben sind BCM-Nummerierung und entsprechen den Standardwerten in "
  "config/config.example.yaml. Wer andere Pins verdrahtet, passt einfach die gpio:/rfid:-Sektion "
  "in config.yaml an.")
story.append(note_box(
    "Referenzgrafik zusätzlich zu dieser PDF im Projekt: docs/owlbox-gpio-pinout.svg "
    "(kompletter 40-Pin-Header, direkte Jumperkabel wie in dieser PDF). Für eine eigene, separat "
    "verdrahtete Adapter-Platine statt direkter Jumperkabel (optional, nicht Teil des "
    "Standardaufbaus): docs/owlbox-wiring-diagram.svg (Gesamtaufbau), "
    "docs/owlbox-adapter-layout.svg (Platinenlayout-Vorschlag) und docs/hat-wiring.html "
    "(kompletter Schaltplan, im Browser öffnen) - alle drei aktuell für RC522 auf "
    "Hardware-SPI0/CE0; die Display-Zeilen zeigen nur die generischen Strom-/I2C-Adern, nicht die "
    "produktspezifische Overlay-/Auflösungs-Konfiguration (siehe unten)."
))

h2("Anschluss: 5″ Waveshare DSI Touch Display")
story.append(note_box(
    "Dieser Abschnitt ist noch NICHT an echter Hardware verifiziert - anders als der Rest dieser "
    "PDF. Das Display (Waveshare 5-DSI-TOUCH-A, 720×1280, kapazitiver Touch, Aluminiumgehäuse) "
    "löst das bisherige offizielle 7″-Touch-Display (800×480) ab; dessen vollständig verifizierte "
    "Anleitung bleibt in der Git-Historie dieser Datei erhalten.",
    kind="warn",
))
p(
    "Wie beim bisherigen Display sitzt es <b>nicht</b> auf dem 40-Pin-Header - Bild und Touch "
    "laufen über das DSI-Flachbandkabel (eigener Steckplatz auf dem Pi, neben den HDMI-Buchsen), "
    "keine Steckplatz-Kollision mit dem HiFiBerry (der über Nano HAT Hacker und Wannenstecker am "
    "40-Pin-Header hängt, siehe Kapitel 3.2)."
)
p(
    "Strom für das Display (Ist-Stand): optional 5 V an Pin 4 und GND an Pin 20 - nur falls das "
    "Waveshare-Handbuch das verlangt. Kein SDA/SCL vom Display an Pin 3/5."
)
story.append(spec_table(
    [
        ["Display", "Pi-Pin (physisch)", "Zweck"],
        ["5V", "Pin 4", "Stromversorgung (optional, nur falls laut Waveshare nötig)"],
        ["GND", "Pin 20", "Masse (optional, zusammen mit 5V)"],
    ],
    col_widths=[55 * mm, 55 * mm, 50 * mm],
))
story.append(note_box(
    "Bitte gegen das Waveshare-eigene Handbuch prüfen, sobald das Display da ist - die Tabelle "
    "oben ist nicht produktspezifisch bestätigt. Ob der Touch ohne SDA/SCL-Verbindung zum Pi "
    "funktioniert, ist ungeprüft und am Gerät zu klären.",
    kind="warn",
))
p(
    "(Hinweis aus dem früheren, direkt gestapelten Aufbau, hier nur noch der Vollständigkeit "
    "halber: säße der HiFiBerry doch einmal wieder direkt auf dem 40-Pin-Header und die Pins "
    "dadurch von oben nicht mehr mit Dupont-Kabeln erreichbar, würde ein GPIO-Stacking-Header "
    "[Extra-Höhe, mit durchgeführten Pins] zwischen Pi und HiFiBerry das lösen. Auf dem aktuellen "
    "Aufbau nicht relevant, da der HiFiBerry ohnehin über Nano HAT Hacker und Wannenstecker "
    "angeschlossen ist, s. Kapitel 3.2.)"
)
story.append(note_box(
    "Overlay laut Waveshare-Wiki (waveshare.com/wiki/5-DSI-TOUCH-A - nicht direkt erreichbar "
    "geprüft, nur über Suchergebnisse, bitte gegenlesen): dtparam=i2c_arm=on plus "
    "dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a. NICHT der bisherige "
    "dtoverlay=vc4-kms-dsi-7inch (spezifisch fürs alte Display) und NICHT das ähnlich klingende "
    "vc4-kms-dsi-waveshare-panel,5_0_inch ohne \"-v2\"/\"_a\" (andere Waveshare-5″-Modelle). "
    "install.sh trägt den Overlay automatisch ein. Rotation/Ausrichtung bewusst nicht "
    "konfiguriert - wird laut Auftraggeber beim physischen Einbau gelöst, nicht per Software; "
    "Details siehe Kapitel 10.",
    kind="warn",
))

h2("GPIO-Belegung im Überblick")
story.append(spec_table(
    [
        ["Funktion", "BCM-Pin", "Genutzt von"],
        ["I2S BCLK", "18", "HiFiBerry"],
        ["I2S LRCLK", "19", "HiFiBerry"],
        ["I2S PCM_DIN (Eingang am Pi)", "20", "HiFiBerry (vom Amp2 ungenutzt)"],
        ["I2S PCM_DOUT (Audiodaten zum Amp)", "21", "HiFiBerry"],
        ["I2C SDA", "2", "HiFiBerry (Amp-Steuerung); Display ohne SDA/SCL-Verbindung, s.o."],
        ["I2C SCL", "3", "HiFiBerry (Amp-Steuerung)"],
        ["SPI0 SCLK/MOSI/MISO/CE0", "11 / 10 / 9 / 8", "RC522 (Hardware-SPI, s. Kapitel 5)"],
        ["SPI0 CE1", "7", "frei (nicht genutzt - der RC522 braucht nur CE0)"],
        ["RC522 RST", "26", "RC522 (rfid.reset_pin)"],
        ["Taster Weiter", "5", "Taster"],
        ["Taster Zurück", "6", "Taster"],
        ["Encoder CLK", "1", "Lautstärke-Encoder (17 ist inzwischen wieder belegt, s.u.)"],
        ["Encoder DT", "27", "Lautstärke-Encoder"],
        ["Encoder SW", "22", "Lautstärke-Encoder"],
        ["Display-Backlight", "-", "läuft über Sysfs, kein GPIO mehr - Helligkeit über den Encoder "
         "unten; ob sie physisch wirkt, ist noch am Gerät zu prüfen (s. Kapitel 8)"],
        ["Helligkeits-Encoder CLK", "23", "Helligkeits-Encoder"],
        ["Helligkeits-Encoder DT", "12", "Helligkeits-Encoder"],
        ["Helligkeits-Encoder SW", "17", "Helligkeits-Encoder - Nachtmodus-Umschalter "
         "(gpio.brightness_encoder_switch), s.u."],
    ],
    col_widths=[62 * mm, 28 * mm, 70 * mm],
))

# ============================================================ 2. Komponenten
h1("2. Komponentenübersicht")
p(
    "Bevor es an die einzelnen Pin-Tabellen geht: welches Bauteil und welches Kabel pro "
    "Baugruppe gebraucht wird. Angaben zu Typ/Spezifikation/Menge, bewusst ohne Preise oder "
    "konkrete Händlerlinks - die schwanken zu schnell, um sie in einem Dokument zu pflegen. Bei "
    "allen mit „Noch nicht an echter Hardware verifiziert“ markierten Positionen gilt dieselbe "
    "Einschränkung wie im Rest dieser PDF: vor dem Kauf gegen das jeweilige Datenblatt prüfen."
)

h2("Zentraleinheit")
story.append(parts_table([
    ["Raspberry Pi 5 (4GB)", "Quad-Core Cortex-A76, 40-Pin-GPIO-Header, DSI- und "
     "CSI-Anschluss. Ersetzt das früher verbaute Pi 3B+.", "1×"],
    ["GeeekPi Low-Profile Plus CPU Cooler", "Aluminium-Kühlkörper mit Lüfter, steckt auf den "
     "eigenen 4-Pin-JST-Lüfteranschluss des Pi 5 (kein GPIO, keine config.txt-Zeile nötig, "
     "s. Kapitel 3.1).", "1×"],
    ["Netzteil für den Amp2", "18 V DC (bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V) an die Hohlbuchse des Amp2 - der Amp2 versorgt "
     "den Pi über GPIO-Pin 2/4 mit. KEIN zusätzliches USB-C-Netzteil am Pi, nie beide gleichzeitig.", "1×"],
    ["microSD-Karte", "Mind. 16GB, empfohlen 32GB+, Class 10 / A2 für flüssiges Booten und die "
     "Hörspiel-/Spiele-Bibliothek.", "1×"],
]))

h2("Audio (Kapitel 3)")
story.append(parts_table([
    ["HiFiBerry Amp2", "I2S-Verstärker-HAT, TAS5756M-Chip, Class-D, 2 Kanäle. Sitzt wegen des "
     "Kühlkörpers nicht mehr direkt auf dem 40-Pin-Header, sondern hochkant über Nano HAT Hacker "
     "und Winkel-Wannenstecker (s. Kapitel 3.2).", "1×"],
    ["Passivlautsprecher", "Impedanz/Belastbarkeit gegen das Amp2-Datenblatt prüfen (typ. "
     "4-8Ω).", "2×"],
    ["Lautsprecherkabel, 2-adrig", "Querschnitt ≥ 0,75mm² / AWG18 (reicht für 15W/4Ω); bei "
     "Kabelwegen über 3-5m eher 1,0-1,5mm² nehmen. Für die Federklemmen des Amp2, kein Cinch/"
     "Klinke.", "nach Bedarf"],
]))

h2("Display (Kapitel 1.1 und 10)")
story.append(note_box(
    "Noch NICHT an echter Hardware verifiziert.",
    kind="warn",
))
story.append(parts_table([
    ["Waveshare 5″ DSI Capacitive Touch Display", "Modell 5-DSI-TOUCH-A, 720×1280, kapazitiver "
     "Touch, Aluminiumgehäuse. Bild+Touch über eigenes DSI-Flachbandkabel (Lieferumfang), "
     "optional 2 Adern (5 V, GND) laut Waveshare-Handbuch, kein SDA/SCL.", "1×"],
    ["Jumperkabel, Dupont female-female", "Nur falls laut Waveshare nötig: 5 V an Pin 4, "
     "GND an Pin 20.", "2×"],
]))

h2("RFID (Kapitel 5)")
story.append(parts_table([
    ["RC522-Modul", "SPI-RFID-Leser, 13,56 MHz, läuft am Pi über Hardware-SPI0/CE0.", "1×"],
    ["Jumperkabel, Dupont female-female", "Für SPI (SCLK/MOSI/MISO/CE0), RST und 3,3V/GND - "
     "VCC ausdrücklich an 3,3V, nicht 5V.", "7×"],
    ["RFID-Chips/Tags", "13,56 MHz, Mifare-kompatibel (Karte, Sticker oder "
     "Schlüsselanhänger) - je ein Chip pro Hörspiel/Funktion, plus optional je einer pro "
     "Nutzer-Login.", "nach Bedarf"],
]))

h2("Bedienelemente (Kapitel 6 und 7)")
story.append(parts_table([
    ["Taster (Cherry MX oder kompatibel)", "3-Pin-Bauform, nur 2 Metallpins aktiv genutzt - "
     "vor/zurück.", "2×"],
    ["KY-040 Dreh-Encoder-Modul, mit Druckschalter", "Lautstärke/Play-Pause; langer Druck "
     "fährt den Pi sicher herunter.", "1×"],
    ["KY-040 Dreh-Encoder-Modul, mit Druckschalter", "Helligkeit; Druckschalter schaltet den "
     "Nachtmodus um.", "1×"],
]))

h2("Verkabelung Amp2 & Bedienteile (Kapitel 3.2)")
story.append(parts_table([
    ["Gerade 2×20-Buchse", "Sitzt auf dem 40-Pin-Header des Pi 5 (siehe Kapitel 3.2).", "1×"],
    ["Pimoroni Nano HAT Hacker", "Verbindet seine beiden Lochfelder 1:1, alle 40 Pins gehen "
     "durch.", "1×"],
    ["Winkel-Wannenstecker WSC40 (40-pol., 90°)", "Kommt OBEN auf den Nano HAT Hacker, "
     "Steckseite zum Amp2. Nie von unten einlöten.", "1×"],
    ["DuPont-2×20-Gehäuse", "Für die Bedienteile (RC522, Taster, Encoder) auf den "
     "durchgehenden Stiften vorn am Amp2. Belegung laut Lötplan (X3–X8).", "1×"],
    ["Multimeter", "Pflicht-Prüfung vor dem ersten Einschalten (siehe Kapitel 3.2).", "1×"],
]))
story.append(note_box(
    "Nach dem Zusammenbau prüfen: vcgencmd get_throttled sollte 0x0 zeigen (keine "
    "Unterspannung) - bei Verzerren/Aussetzern unter Last zuerst hier ansetzen."
))

h2("Werkzeug (nicht Teil der Stückliste, aber sinnvoll)")
bullets([
    "Lötkolben + Lötzinn (für den Winkel-Wannenstecker auf dem Nano HAT Hacker, Kapitel 3.2)",
    "Abisolierzange (für die Lautsprecher- und Netzteil-Adern)",
    "Multimeter (Polaritäts-/Kurzschlussprüfung vor dem ersten Einschalten)",
    "microSD-Kartenleser (zum Flashen des OS-Images, falls nicht schon vorhanden)",
])

# ============================================================ 3. HiFiBerry
h1("3. HiFiBerry Amp2")
p(
    "Der HiFiBerry belegt die I2S-Pins (BCM 18/19/20/21) sowie I2C (BCM 2/3) zur "
    "Verstärkersteuerung. In /boot/firmware/config.txt (bzw. /boot/config.txt auf älteren Images):"
)
code(["dtparam=audio=off", "dtoverlay=hifiberry-dacplus"])
story.append(note_box(
    "Auf dem Pi 5 stattdessen dtoverlay=hifiberry-dacplus-std - ein kernelseitiger Probe-Fix, "
    "spezifisch für die BCM2712-SoC/RP1-Kombination des Pi 5 (laut HiFiBerry und dem "
    "raspberrypi/linux-Issue-Tracker). Noch NICHT an echter Pi-5-Hardware verifiziert. "
    "install.sh wählt das automatisch anhand des erkannten Boards (/proc/device-tree/model).",
    kind="warn",
))
story.append(note_box(
    "An echter Hardware bestätigt: Der Amp2 hat einen TAS5756M-Chip - dieselbe PCM512x-Chipfamilie "
    "wie die DAC+ Pro, ein komplett anderer Chip als der TAS5713 des älteren Amp/Amp+. "
    "dtoverlay=hifiberry-amp ist speziell für den TAS5713 und funktioniert mit dem Amp2 nicht: der "
    "Kernel spricht dann die falsche I2C-Adresse an, aplay -l zeigt „no soundcards found“ - äußert "
    "sich als Lautstärke, die sich nie ändert (bleibt bei 0). Zum Nachprüfen, welcher Chip verbaut "
    "ist: i2cdetect -y 1. Bei 0x4d (TAS5756M/Amp2, hifiberry-dacplus) heißt UU: Treiber aktiv "
    "(richtig); 4d: Chip antwortet, Treiber nicht geladen (Overlay prüfen); --: Amp2 antwortet "
    "nicht. 0x1b steht für den TAS5713 vom Amp/Amp+ (hifiberry-amp).",
))
p("Nach einer Overlay-Änderung neu starten - dabei verschiebt sich meist auch die Kartennummer.")
p(
    "Danach mit <font face=\"DejaVuSansMono\" size=\"9\">aplay -l</font> die Kartennummer der "
    "HiFiBerry ermitteln (z.B. „card 2: ...“) und mit "
    "<font face=\"DejaVuSansMono\" size=\"9\">amixer -c &lt;Kartennummer&gt; scontrols</font> den "
    "Mixer-Namen prüfen - beides in config.yaml eintragen: audio.alsa_device "
    "(\"hw:&lt;Kartennummer&gt;,0\"), audio.mixer_control (Amp/Amp2 nutzen meist „Digital“, manche "
    "Boards „PCM“ oder „Master“) <b>und audio.mixer_card</b> (nur die Kartennummer, ohne hw:/,0)."
)
story.append(note_box(
    "Alle drei müssen zur selben Karte passen. install.sh trägt sie NICHT ein: stage.sh zeigt "
    "Karte und Mixer an (owlbox-stage sound), config.yaml ggf. von Hand anpassen. Wer das von "
    "Hand einträgt, vergisst leicht "
    "mixer_card: bleibt die auf ihrem Standardwert \"0\" stehen während die HiFiBerry tatsächlich "
    "auf einer anderen Kartennummer läuft, zielt jede Lautstärkeabfrage/-änderung ins Leere - "
    "äußert sich als „eingestellte Lautstärke wird nie gespeichert, zeigt immer 0“.",
    kind="warn",
))
h2("Wichtig: vc4-kms-v3d braucht ,noaudio")
p(
    "Der vc4-kms-v3d-Grafiktreiber-Overlay registriert standardmäßig zusätzlich eine eigene "
    "HDMI-Audio-ALSA-Karte (taucht in aplay -l als „card N: vc4hdmi“ auf), auch wenn HDMI-Audio "
    "in diesem Projekt nie genutzt wird (Anzeige läuft über DSI, Ton ausschließlich über den "
    "HiFiBerry)."
)
story.append(note_box(
    "An echter Hardware bestätigt, Ursache eines tagelangen „Wiedergabe knackt/fragmentiert "
    "trotz digital korrektem Signalweg“-Rätsels: Diese HDMI-Audio-Registrierung kollidiert "
    "offenbar mit dem I2S-Pfad des HiFiBerry (beide laufen letztlich über denselben "
    "VC4-I2S/Audio-Hardwareblock) - äußert sich als digital sauber ankommende, aber physisch "
    "knacksende/fragmentierte Wiedergabe, dazu wiederkehrende pcm512x-I2C-Fehler im Kernel-Log. "
    "Keins der naheliegenden Gegenmittel (Auto Mute an/aus, Bluetooth deaktivieren, "
    "Runtime-Power-Management-Sysfs-Override, selbst ein komplett frisches SD-Karten-Image) "
    "behebt das, weil keins davon die eigentliche Ursache anfasst.",
    kind="warn",
))
p("Der Fix: ,noaudio an den Overlay anhängen, damit vc4-kms-v3d sich aus der Audio-Seite dieses "
  "gemeinsam genutzten Hardwareblocks komplett heraushält:")
code(["dtoverlay=vc4-kms-v3d,noaudio"])
p("install.sh trägt das automatisch so ein.")
story.append(note_box(
    "Zweite Falle, an echter Hardware bestätigt: Der Fix wirkt nur, wenn er die EINZIGE "
    "dtoverlay=vc4-kms-v3d-Zeile in der Datei ist. Ein frisches Raspberry Pi OS Bookworm-Image "
    "bringt in config.txt bereits eine eigene, unkommentierte dtoverlay=vc4-kms-v3d-Zeile mit "
    "(ohne ,noaudio). Anders als dtparam=-Zeilen sind dtoverlay=-Zeilen "
    "KEINE Key/Value-Overrides - jede einzelne wendet den Overlay unabhängig an. Stehen beide "
    "Zeilen in der Datei, registriert die erste trotzdem ihre eigene vc4hdmi-Karte, und das "
    "Knacksen bleibt bestehen. Kontrolle: grep -n dtoverlay=vc4-kms-v3d config.txt sollte genau "
    "einen Treffer zeigen (den mit ,noaudio); aplay -l sollte keine vc4hdmi-Karte mehr auflisten. "
    "install.sh passt die vorbestehende Zeile jetzt automatisch direkt an Ort und Stelle an "
    "(statt sie zu löschen und eine eigene Kopie ans Dateiende anzuhängen) - auf einer schon "
    "länger laufenden Installation reicht dafür ein erneutes "
    "sudo owlbox-install plus Neustart. Wichtig: dafür wirklich owlbox-install verwenden (ein "
    "stabiler Befehl, den das Skript bei seinem ersten erfolgreichen Durchlauf selbst unter "
    "/usr/local/bin anlegt), nicht cd owlbox && sudo ./scripts/install.sh - cd owlbox von "
    "innerhalb eines bereits ausgecheckten Repos landet nicht im Repo-Root, sondern eine Ebene "
    "zu tief im gleichnamigen Python-Paket-Unterordner, und ./scripts/install.sh meldet dann "
    "nur „command not found“, ohne dass irgendetwas vom Skript tatsächlich läuft.",
    kind="warn",
))
story.append(note_box(
    "Dritte Falle, ebenfalls an echter Hardware bestätigt: dtparam=audio=on muss aus demselben "
    "Grund verschwinden, nicht nur auskommentiert oder von einem späteren dtparam=audio=off "
    "\"überschrieben\" werden. Ein frisches Bookworm-Image bringt standardmäßig eine eigene, "
    "unkommentierte dtparam=audio=on-Zeile mit. Die naheliegende Annahme - dtparam=-Zeilen "
    "seien Key/Value-Overrides, bei denen die letzte Zeile gewinnt, also würde install.sh's "
    "eigenes, weiter unten stehendes dtparam=audio=off automatisch siegen - hat sich an echter "
    "Hardware NICHT zuverlässig bestätigt: die onboard „bcm2835 Headphones“-ALSA-Karte tauchte "
    "trotz korrekt zuletzt stehendem dtparam=audio=off über mehrere Neustarts hinweg immer "
    "wieder in aplay -l auf. install.sh kommentiert seit dieser Erkenntnis die vorbestehende "
    "dtparam=audio=on-Zeile automatisch direkt an Ort und Stelle aus (#dtparam=audio=on), statt "
    "sich auf Override-Semantik zu verlassen - derselbe sudo owlbox-install plus Neustart wie "
    "oben behebt beides in einem Rutsch.",
    kind="warn",
))
h2("Lautsprecher anschließen")
p(
    "Der HiFiBerry Amp2 hat dafür keine Stecker (kein Cinch/Klinke), sondern zwei 2-polige "
    "Federklemmen direkt auf der Platine (eine pro Kanal, jeweils +/-). Angeschlossen wird ganz "
    "normales 2-adriges Lautsprecherkabel:"
)
bullets([
    "Querschnitt ≥ 0,75 mm² (AWG 18) reicht für 15W/4Ω locker; bei längeren Kabelwegen (&gt; 3-5m) "
    "eher 1,0-1,5 mm² nehmen.",
    "Enden abisolieren (~10mm); bei feindrähtiger Litze verzinnen oder Aderendhülsen verwenden, "
    "damit die Federklemme sauber greift.",
    "Polarität an beiden Lautsprechern konsistent anschließen (+ zu + und Minus zu Minus) - sonst "
    "laufen sie gegenphasig und Bass/Stereo-Ortung leiden.",
    "Am Lautsprecher selbst hängt der Anschluss vom jeweiligen Modell ab (blanker Draht, "
    "Flachsteckhülsen/Bananas oder Lötfahnen).",
])

h2("3.1 Aktive Kühlung (Pi 5)")
story.append(note_box(
    "Dieser komplette Abschnitt ist noch NICHT an echter Hardware verifiziert - die "
    "Software-Anpassungen sind vorbereitet, aber dieses Projekt lief zum Zeitpunkt des Schreibens "
    "noch auf einem Pi 3B+.",
    kind="warn",
))
p(
    "Verbaut: GeeekPi Low-Profile Plus CPU Cooler (Aluminium-Kühlkörper mit Lüfter, für Pi 5 "
    "4GB/8GB/16GB). Steckt wie der offizielle Raspberry-Pi-„Active Cooler“ auf den eigenen "
    "4-Pin-JST-Lüfteranschluss des Pi 5 (rechts oben, zwischen 40-Pin-Header und den USB-2-Ports) "
    "- <b>kein GPIO-Pin, keine config.txt-Zeile nötig</b>. Die Drehzahl regelt die Pi-5-Firmware "
    "selbst temperaturabhängig (Stufen bei ca. 60°C/67,5°C/75°C), unabhängig vom Betriebssystem. "
    "Damit ist die Kühlung für dieses Projekt reine Mechanik - sie taucht in keiner GPIO-Tabelle "
    "auf und braucht keine eigene config.yaml-Einstellung."
)
story.append(note_box(
    "Nur falls stattdessen doch einmal ein anderer, GPIO-verdrahteter Lüfter verbaut wird (nicht "
    "der hier tatsächlich verbaute, nur zur Einordnung): das bräuchte einen zusätzlichen freien "
    "BCM-Pin plus einen eigenen Fan-Overlay/eine eigene Steuerlogik - für den GeeekPi-Kühler oben "
    "nicht relevant, der läuft komplett über den festen 4-Pin-Anschluss."
))
story.append(note_box(
    "Stromversorgung: Das Netzteil (18 V; bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V) steckt an der Hohlbuchse des HiFiBerry Amp2. Der Amp2 "
    "versorgt den Pi über GPIO-Pin 2/4 mit 5V. Nie zusätzlich ein USB-C-Netzteil am Pi anstecken. "
    "Vor dem ersten Einschalten die Pflicht-Prüfung aus docs/hardware/amp2-halterung/LIESMICH.md "
    "machen: ein vertauschter Stecker legt sonst 5V auf Pins, die nur 3,3V vertragen.",
    kind="warn",
))

h2("3.2 Anschluss über Nano HAT Hacker und Wannenstecker")
story.append(note_box(
    "Dieser Abschnitt ist noch NICHT an echter Hardware verifiziert.",
    kind="warn",
))
p(
    "Wegen des Kühlkörpers auf dem Pi 5 sitzt der Amp2 nicht mehr direkt gestapelt auf dem "
    "40-Pin-Header, sondern steht hochkant daneben. Der Aufbau, alle 40 Pins gehen 1:1 durch:"
)
bullets([
    "<b>Gerade 2×20-Buchse</b> auf dem Pi 5.",
    "<b>Pimoroni Nano HAT Hacker</b> darauf, der seine beiden Lochfelder 1:1 verbindet.",
    "<b>Winkel-Wannenstecker WSC40</b> (40-pol., 90°) <b>OBEN</b> auf dem Nano HAT Hacker "
    "(Seite weg vom Pi), im äußeren Lochfeld, Steckseite nach außen zum Amp2.",
    "Der <b>Amp2</b> steckt hochkant mit seiner 2×20-Buchse in der Wanne.",
])
story.append(note_box(
    "Den Wannenstecker NIE von unten einlöten. Von unten eingelötet kommen die beiden "
    "Stiftreihen am Amp2 vertauscht an: Amp2-Pin 2 mit 5 V landet auf Pi-Pin 1 (3,3 V). So wurde "
    "ein Pi 5 zerstört. Kodiernut und Dreieck auf der Wanne taugen nicht zur Orientierung, nur "
    "die Messung.",
    kind="warn",
))
story.append(spec_table(
    [
        ["HiFiBerry Amp2", "Pi-Pin (BCM)", "Zweck"],
        ["BCLK", "GPIO18", "I2S-Bit-Clock"],
        ["LRCLK/WS", "GPIO19", "I2S-Wortauswahl (links/rechts)"],
        ["DATA", "GPIO21 (PCM_DOUT)", "I2S-Audiodaten vom Pi zum Verstärker - ohne diese Ader kein Ton"],
        ["-", "GPIO20 (PCM_DIN)", "I2S-Eingang am Pi (vom Amp2 ungenutzt für reine Wiedergabe, trotzdem verbinden)"],
        ["SDA", "GPIO2", "I2C-Datenleitung (Verstärkersteuerung)"],
        ["SCL", "GPIO3", "I2C-Taktleitung (Verstärkersteuerung)"],
    ],
    col_widths=[45 * mm, 40 * mm, 75 * mm],
))
story.append(spec_table(
    [
        ["HiFiBerry Amp2", "Pi-Pin (physisch)", "Zweck"],
        ["5V", "Pin 2 UND Pin 4", "5 V vom Amp2 zum Pi (der Amp2 selbst bezieht seinen Strom über die Hohlbuchse)"],
        ["GND", "mind. 1-2 GND-Pins (z.B. 6, 9, 14)", "Masse"],
    ],
    col_widths=[45 * mm, 55 * mm, 60 * mm],
))
story.append(note_box(
    "Stromfluss: Das Netzteil (18 V; bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V) steckt an der "
    "Hohlbuchse des Amp2. Die Lautsprecherleistung kommt aus diesem Netzteil. Der Amp2 speist "
    "darüber den Pi über Pin 2/4 mit 5 V; Pi 5, Lüfter, Display und RC522 hängen an dieser "
    "Versorgung. Nie zusätzlich USB-C am Pi. Nach dem Zusammenbau prüfen: vcgencmd get_throttled "
    "sollte 0x0 zeigen (keine Unterspannung); bei hörbarem Verzerren/Aussetzern unter Last zuerst "
    "hier ansetzen. Die genaue Belastbarkeit steht im Datenblatt des Amp2 (HiFiBerry-eigene "
    "Seite) - vor dem endgültigen Verkabeln dort noch einmal gegenprüfen.",
    kind="warn",
))
p(
    "Bedienteile (RC522, Taster, Encoder) hängen an einem DuPont-2×20-Gehäuse auf den durchgehenden "
    "Stiften vorn am Amp2. Die Belegung steht im Lötplan (X3–X8); der Ist-Stand ist dort "
    "maßgeblich."
)
story.append(note_box(
    "Pflicht vor dem ersten Einschalten (Kurzfassung, ersetzt nicht die Anleitung): Jedes Mal, "
    "wenn Wannenstecker, Nano HAT Hacker, Amp2 oder DuPont-Stecker gelötet oder gesteckt wurden, "
    "Multimeter-Prüfung mit abgezogenem Pi. Vollständig mit allen Messpunkten: "
    "docs/hardware/amp2-halterung/LIESMICH.md, Abschnitt „Pflicht vor dem ersten Einschalten“, "
    "Schritte 0–7. Kurz: 0 Pin 1 am Pi markieren. 1 Lötbrücken messen (nichts darf piepen). "
    "2 Durchgang ohne Strom (1→1, 3→3, 12→12, 35→35, 40→40 piepen; 1→2, 2→1, 3→4 nicht). "
    "3 Netzteilpolarität am Winkelstecker messen: etwa 18 V OHNE Minuszeichen; steht ein Minus "
    "davor, Netzteil ab. 4 Spannung ohne Pi: nur Pin 2 und 4 etwa 5 V, alle anderen höchstens "
    "3,6 V. 5 DuPont-Stecker: Pin-1-Ecke an Gehäuse und Amp2 farbig markieren (keine Kodierung, "
    "180° verdreht kommen 5 V auf GPIO-Leitungen), dann ohne Strom durchmessen. 6 Pi erst danach aufstecken. "
    "7 Nie gleichzeitig USB-C am Pi und Netzteil am Amp2.",
    kind="warn",
))

# ============================================================ 3. AirPlay
h1("4. AirPlay (optional, shairport-sync)")
p(
    "Kein zusätzliches Kabel, kein zusätzlicher Chip - AirPlay läuft komplett über WLAN und "
    "dieselbe HiFiBerry-Ausgabe, die OwlBox ohnehin schon nutzt. Ein optionales Software-Add-on: "
    "sudo ./scripts/install.sh airplay installiert shairport-sync "
    "(github.com/mikebrady/shairport-sync), den etablierten Open-Source-AirPlay-Empfänger für "
    "Linux, als eigenen systemd-Dienst - bewusst NICHT Teil von sudo ./scripts/install.sh (bzw. "
    "\"all\") ohne Argument, da es kein Kernbestandteil der Box ist."
)
story.append(note_box(
    "Zusammenspiel mit der eigentlichen Wiedergabe: mpv (für Geschichten) und shairport-sync (für "
    "AirPlay) würden sich sonst dasselbe ALSA-Gerät streitig machen bzw. beide gleichzeitig hörbar "
    "übereinanderlaufen. Gelöst über automatisches Ducking statt gemeinsamer ALSA-Nutzung: "
    "shairport-sync ruft über seine sessioncontrol-Hooks (run_this_before_play_begins/"
    "run_this_after_play_ends in /etc/shairport-sync.conf, vom Installer geschrieben) zwei kleine "
    "Skripte auf (scripts/airplay-session-start.sh/-end.sh, per curl gegen 127.0.0.1:5000), die "
    "Engine.airplay_session_started()/_ended() antriggern: läuft gerade eine Geschichte, wird sie "
    "pausiert (Position gespeichert wie gewohnt); nur falls der Start-Hook tatsächlich pausiert "
    "hat, wird beim Session-Ende wieder fortgesetzt. Eine Geschichte, die schon vorher aus einem "
    "anderen Grund pausiert war, bleibt pausiert."
))
p(
    "Auf dem Kiosk-Display erscheint währenddessen unten rechts ein kleines „📡 AirPlay“-Abzeichen "
    "(owlbox/web/static/js/player.js, gespeist aus state.airplay.active), damit auf einen Blick "
    "klar ist, warum eine Geschichte gerade pausiert wirkt. Die beiden "
    "/api/airplay/session-start/-end-Endpunkte (owlbox/web/api.py) sind bewusst NICHT "
    "@admin_required - ein headless laufendes Systemd-Skript kann keinen Login-Flow durchlaufen - "
    "stattdessen auf lokale Aufrufe beschränkt (request.remote_addr gegen 127.0.0.1/::1 geprüft, "
    "nicht spoofbar wie ein Header)."
)
p(
    "AirPlay-Version: das Debian/Raspberry-Pi-OS-Paket unterstützt AirPlay 1 (von praktisch jeder "
    "AirPlay-Quell-App weiterhin akzeptiert, nur ohne AirPlay 2s Mehrraum-/„Gerade läuft“-"
    "Zusatzfunktionen). AirPlay 2 bräuchte einen Build aus dem Quellcode mit zusätzlichen "
    "Abhängigkeiten (nqptp, libplist, libsodium, libavahi-client) - zu fehleranfällig, um das "
    "blind ohne echte Hardware zum Gegenprüfen zu skripten."
)
story.append(note_box(
    "Noch NICHT an echter Hardware verifiziert - weder der apt install shairport-sync-Ablauf noch "
    "das tatsächliche Ducking-Verhalten (Pause/Fortsetzen im richtigen Moment, kein hörbares "
    "Überlappen) wurden bisher an einem echten Gerät gegengeprüft, nur die OwlBox-eigene Seite "
    "(Engine-Methoden, API-Endpunkte, Kiosk-Abzeichen) über die Testsuite bzw. den "
    "Simulationsmodus.",
    kind="warn",
))

# ============================================================ 4. RC522
h1("5. RC522 RFID-Leser (Hardware-SPI0)")
story.append(note_box(
    "Der RC522 hängt an SPI0, dem Hardware-SPI-Bus des Pi (/dev/spidev0.0, CE0). Grund, warum das "
    "möglich ist: SPI1 liegt auf GPIO18-21, exakt den Pins, die der HiFiBerry für I2S-Ton braucht "
    "- SPI0 ist mit dem aktuellen DSI-Touch-Display aber frei (anders als beim früheren "
    "SPI-Display, dessen Overlay beide Chip-Selects von SPI0 belegte)."
))
story.append(spec_table(
    [
        ["RC522-Pin", "Raspberry Pi", "Config-Feld"],
        ["VCC", "3.3V (nicht 5V!)", "-"],
        ["GND", "GND", "-"],
        ["RST", "GPIO26", "rfid.reset_pin"],
        ["SDA (CS)", "GPIO8 (SPI0 CE0)", "-"],
        ["SCK", "GPIO11 (SPI0 SCLK)", "-"],
        ["MOSI", "GPIO10 (SPI0 MOSI)", "-"],
        ["MISO", "GPIO9 (SPI0 MISO)", "-"],
        ["IRQ", "nicht verbunden", "-"],
    ],
    col_widths=[45 * mm, 55 * mm, 45 * mm],
))
p(
    "Die mfrc522-Python-Bibliothek spricht den Bus direkt über spidev an, kein Bit-Banging mehr "
    "nötig. SPI selbst muss aktiviert bleiben (macht scripts/install.sh bereits via "
    "raspi-config nonint do_spi 0, alternativ sudo raspi-config → Interface Options → SPI)."
)
story.append(note_box(
    "Historischer Hintergrund zum Lautstärke-Encoder auf GPIO1 statt GPIO17: Das frühere "
    "SPI-Display beanspruchte zusätzlich zu SPI0/CE0/CE1 auch GPIO17 als Interrupt-Pin "
    "(„pendown“) für den Touch-Controller - fest im damaligen Overlay einprogrammiert. Deshalb "
    "liegt der Lautstärke-Encoder-CLK auf GPIO1 (Pin 28). GPIO1 ist ID_SC, konventionell für ein "
    "HAT-ID-EEPROM reserviert; ob der Amp2 darauf ein ID-EEPROM hat, ist noch offen (s. docs/hardware.md). "
    "GPIO17 ist heute der Taster des Helligkeits-Encoders (Kapitel 7)."
))
p(
    "An echter Hardware bestätigt: Der RC522-Reset-Pin läuft über lgpio (owlbox/rfid/"
    "lgpio_compat.py), nicht über RPi.GPIO - obwohl die mfrc522-Bibliothek intern eigentlich fest "
    "auf RPi.GPIO setzt (wird per unittest.mock.patch umgeleitet, nur für diesen einen Pin - die "
    "SPI-Datenleitungen selbst laufen über den Kernel-spidev-Treiber). Grund: gpiozero "
    "(Taster/Encoder) braucht auf aktuellen Kerneln zwingend lgpio, weil RPi.GPIOs eigene "
    "Kantenerkennung dort mit „Failed to add edge detection“ abbricht - RPi.GPIO zeigte in diesem "
    "Prozess außerdem selbst für unbenutzte Pins sofort „already in use“-Warnungen. Deshalb läuft "
    "die komplette GPIO-Ansteuerung dieses Projekts konsistent über lgpio, nirgends mehr über "
    "RPi.GPIO."
)

# ============================================================ 5. Taster
h1("6. Taster (vor/zurück)")
p(
    "Als Taster kommen Cherry-MX-Switches (3-Pin-Variante) zum Einsatz - elektrisch ganz normale "
    "Momentary-Schalter (schließt nur beim Drücken, öffnet sonst)."
)
bullets([
    "Von den 3 Pins sind nur die beiden Metall-Pins die elektrischen Kontakte (diagonal "
    "gegenüberliegend); der dritte, meist aus Kunststoff, ist nur ein mechanischer Halteclip ohne "
    "elektrische Funktion und muss nirgends angeschlossen werden.",
    "Jeweils einer der beiden Metall-Pins an GPIO, der andere an GND. Kein externer Widerstand "
    "nötig, der interne Pull-up wird von gpiozero aktiviert.",
    "Da Cherry-MX-Switches (anders als billige Blechtaster) sehr sauber prellen, reicht die "
    "Standard-Entprellzeit (gpio.bounce_time, 50ms) komfortabel aus.",
])
story.append(spec_table(
    [["Funktion", "BCM-Pin"], ["Zurück", "6"], ["Weiter", "5"]],
    col_widths=[100 * mm, 60 * mm],
))
p(
    "Kurz drücken springt zum vorherigen/nächsten Track. Gedrückt halten (länger als "
    "gpio.seek_hold_seconds, Standard 0,4s) spult stattdessen im aktuellen Track vor/zurück, in "
    "Schritten von gpio.seek_step_seconds (Standard 10s) - kein Trackwechsel, solange gehalten wird."
)

# ============================================================ 7. Encoder
h1("7. Dreh-Encoder mit Taster (KY-040)")
story.append(spec_table(
    [["Encoder-Pin", "Raspberry Pi"], ["CLK", "GPIO1 (nicht 17, siehe Kapitel 5)"], ["DT", "GPIO27"],
     ["SW", "GPIO22"], ["+", "3.3V"], ["GND", "GND"]],
    col_widths=[100 * mm, 60 * mm],
))
p(
    "Das KY-040-Modul bringt eigene Pull-up-Widerstände für CLK/DT mit; die zusätzlich von gpiozero "
    "aktivierten Pull-ups des Pi stören dabei nicht (einfach parallel). Für den Taster (SW) hat das "
    "Modul in der Regel keinen eigenen Pull-up - das übernimmt gpiozero.Button(pull_up=True) im "
    "Code, hier also nichts weiter nötig."
)
p(
    "Drehen ändert die Lautstärke (Schrittweite audio.volume_step), Drücken schaltet Play/Pause um. "
    "Ein langer Druck (gpio.shutdown_hold_seconds, Standard 4s) fährt den Pi sicher herunter - "
    "praktisch für ein Kindergerät ohne Zugriff auf ein Terminal. Auf 0 setzen, um das abzuschalten."
)

h2("Zweiter Dreh-Encoder für Helligkeit (KY-040)")
p(
    "Gehört zum Standardaufbau - dasselbe KY-040-Modul wie beim Lautstärke-Encoder, diesmal "
    "<b>mit</b> Taster (anders als früher - der Taster wird jetzt für den Nachtmodus gebraucht, "
    "s.u.)."
)
story.append(spec_table(
    [["Encoder-Pin", "Raspberry Pi"], ["CLK", "GPIO23"], ["DT", "GPIO12"],
     ["SW", "GPIO17 (gpio.brightness_encoder_switch)"], ["+", "3.3V"], ["GND", "GND"]],
    col_widths=[100 * mm, 60 * mm],
))
p("Drehen ändert die Helligkeit (Schrittweite gpio.brightness_step, Standard 5%), sofort und rein "
  "manuell - es gibt kein automatisches Dimmen. Diese Box nutzt bewusst nicht die eigene "
  "Touch-Helligkeitsregelung, die das Waveshare-Display selbst laut Auftraggeber mitbringt - "
  "ausschließlich Encoder und Web-UI.")
story.append(note_box(
    "An echter Hardware bestätigt: eine Helligkeitsänderung per Encoder/Web-UI dimmt tatsächlich "
    "sichtbar das Display - Details zur Sysfs-Backlight-Schnittstelle siehe Kapitel 8."
))
p(
    "<b>Nachtmodus:</b> Ein Druck auf den Taster (SW) schaltet zwischen der normalen "
    "(\"Tag\"-)Helligkeit und einer separat konfigurierbaren, oft deutlich dunkleren "
    "Nachtmodus-Helligkeit um - konfigurierbar in Einstellungen → Anzeige (night_brightness, "
    "Standard 5%). Anders als die normale Helligkeit darf die Nachtmodus-Helligkeit bewusst unter "
    "die dort eingestellte Minimal-Helligkeit gehen, das ist der ganze Zweck. Kein Zeitplan - "
    "bleibt aktiv, bis erneut gedrückt wird, außer über einen Neustart hinweg (startet immer im "
    "Tag-Modus). Ändert sich die Helligkeit während des Nachtmodus direkt (Schieberegler, Drehen "
    "an demselben Encoder), beendet das den Nachtmodus automatisch, statt den neuen Wert beim "
    "nächsten Tastendruck wieder zu verwerfen. gpio.brightness_encoder_switch auf null setzen, um "
    "den Taster unverdrahtet zu lassen und die Funktion nur über die Web-UI nutzbar zu machen."
)
story.append(note_box(
    "Damit Shutdown/Neustart (auch über die Web-UI oder einen Funktions-Chip) sowie der "
    "Update-Button auf der Info-Seite ohne Passwortabfrage funktionieren, braucht der Service-User "
    "owlbox passwortloses sudo dafür. install.sh richtet das automatisch ein "
    "(/etc/sudoers.d/owlbox, syntaxgeprüft vor dem Einspielen) - hier nur zur Referenz:"
))
code(["owlbox ALL=(ALL) NOPASSWD: /sbin/shutdown, /usr/bin/nmcli, \\", "  /usr/bin/systemctl restart --no-block owlbox"])
story.append(note_box(
    "Die Argumente müssen exakt wie oben dastehen (inklusive --no-block) - sudo "
    "vergleicht die komplette Befehlszeile. Fehlt --no-block, meldet der Update-Button "
    "auf der Info-Seite beim Neustart „sudo: a password is required“.",
    kind="warn",
))

# ============================================================ 8. Backlight
h1("8. Display-Hintergrundbeleuchtung")
story.append(note_box(
    "An echter Hardware bestätigt: dieses Display bietet Helligkeitsregelung über eine interne "
    "Linux-Backlight-Sysfs-Schnittstelle an (/sys/class/backlight/<id>/brightness, auf dem "
    "geprüften Gerät als /sys/class/backlight/11-0045/ zu finden - die Zahl davor ist eine "
    "I2C-Bus/Adress-Kombination und kann je nach Board/Kernel-Version abweichen; max_brightness "
    "war 255, die Datei group-schreibbar für video, dieselbe Gruppe, die owlbox.service ohnehin "
    "schon hat). owlbox/backlight.py erkennt dieses Sysfs-Gerät automatisch und nutzt es - keine "
    "GPIO-Verkabelung nötig, passend dazu, dass die Anschluss-Tabelle oben nur 4 Kabel "
    "(5V/GND/SDA/SCL) kennt. Der alte GPIO13-PWM-Ansatz bleibt als Fallback im Code, greift aber "
    "nur noch, wenn kein Sysfs-Gerät gefunden wird.",
    kind="note",
))
p(
    "Software-seitig ist der zweite Encoder vollständig verdrahtet und angebunden (CLK/DT fürs "
    "Drehen, SW für den Nachtmodus-Taster, siehe Kapitel 7) - jede Helligkeitsänderung über "
    "Encoder, Web-Oberfläche oder Nachtmodus-Taster ändert den intern gespeicherten "
    "brightness-Wert zuverlässig, blendet ihn kurz auf dem Display ein und dimmt jetzt auch "
    "tatsächlich die Display-Helligkeit sichtbar."
)

# ============================================================ 8. Fallback-Hotspot
h1("9. Fallback-Hotspot (WLAN-Recovery)")
p(
    "Ist WLAN eingeschaltet, aber für network.hotspot_after_seconds (Standard 60s) mit keinem "
    "Netzwerk verbunden - z.B. weil das Heimnetz sein Passwort geändert hat oder der Pi an einen "
    "neuen Ort umgezogen ist - macht der Pi automatisch seinen eigenen Access Point auf (nmcli "
    "device wifi hotspot), statt komplett unerreichbar zu bleiben."
)
p(
    "SSID und Passwort (aus config.yaml unter network:, Standard „OwlBox-Setup“ / „owlbox-setup“) "
    "werden auf dem Kiosk-Display und im Admin-Bereich angezeigt, inklusive der URL, unter der die "
    "Einstellungen im Hotspot erreichbar sind (normalerweise http://10.42.0.1:5000/admin - "
    "NetworkManagers Standard-Adresse für einen geteilten Access Point)."
)
p(
    "Ablauf: mit einem Laptop/Handy in dieses WLAN einwählen, die angezeigte URL öffnen, unter "
    "Einstellungen → WLAN das eigentliche Netzwerk auswählen/verbinden. Sobald das klappt, beendet "
    "der Pi den Hotspot von selbst wieder."
)
story.append(note_box(
    "Das Standardpasswort „owlbox-setup“ steht so im Quellcode und ist damit öffentlich bekannt - "
    "für den Einsatz in einer Umgebung, in der Fremde in Funkreichweite kommen könnten, unbedingt "
    "in config.yaml ein eigenes Passwort setzen.",
    kind="warn",
))

# ============================================================ 9. Display-Treiber
h1("10. DSI-Display: kein separater Treiber-Installer nötig")
p(
    "Im Gegensatz zum früheren 3,5″-SPI-Display (das einen virtuellen-HDMI-Trick, fbcp und den "
    "alten Legacy-Grafiktreiber brauchte, um überhaupt ein Bild zu zeigen) kommt das aktuelle "
    "DSI-Display an einem normalen Raspberry Pi OS Bookworm-Image ohne Treiber-Installer, ohne "
    "Extra-Paket aus - nur die eine dtoverlay=-Zeile unten ist nötig, sonst nichts. Empfohlenes "
    "Basis-Image bleibt Raspberry Pi OS Lite, 64-bit (ohne Desktop-Umgebung) - der Kiosk startet X "
    "selbst nur für Chromium (siehe Kapitel 11), eine mitinstallierte Desktop-Umgebung (lightdm, "
    "LXDE) würde beim Boot nur unnötig Zeit kosten. Wichtig ist nur: der moderne KMS-Grafiktreiber "
    "(vc4-kms-v3d) bleibt aktiv (Bookworm-Standard) - er wurde beim alten SPI-Display extra "
    "deaktiviert, das ist mit einem DSI-Display nicht mehr nötig und würde die GPU-Beschleunigung "
    "sogar wieder kosten."
)
story.append(note_box(
    "Noch NICHT an echter Hardware verifiziert. Laut Waveshare-Wiki "
    "(waveshare.com/wiki/5-DSI-TOUCH-A): dtoverlay=vc4-kms-v3d,noaudio allein aktiviert nur den "
    "generellen KMS-Treiber, kennt aber die Timings dieses konkreten Panels nicht - zusätzlich "
    "braucht es dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a (NICHT das bisherige "
    "dtoverlay=vc4-kms-dsi-7inch, das war spezifisch für das alte offizielle Display). Beim alten "
    "Display äußerte sich ein fehlender displayspezifischer Overlay als komplett schwarzer "
    "Bildschirm (dmesg: „[drm] Cannot find any crtc or sizes“) - für dieses Display noch nicht "
    "bestätigt, aber vermutlich vergleichbar. install.sh trägt beide Zeilen automatisch in "
    "/boot/firmware/config.txt ein:",
    kind="warn",
))
code(["dtparam=i2c_arm=on", "dtoverlay=vc4-kms-v3d,noaudio",
      "dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a"])

h2("Drehung/Ausrichtung: bewusst nicht konfiguriert")
p(
    "Das Panel ist nativ 720×1280 (Hochformat) - anders als das bisherige, physisch auf dem Kopf "
    "verbaute 800×480-Display wird die Ausrichtung hier über den physischen Einbau gelöst, nicht "
    "per Software. Falls sich das nach dem Einbau doch als nötig herausstellt, zwei Dinge, die "
    "beim alten Display an echter Hardware mühsam herausgefunden wurden und vermutlich weiter "
    "gelten:"
)
bullets([
    "<b>Bild selbst:</b> gehört als Kernel-Boot-Parameter in cmdline.txt (nicht config.txt!): "
    "video=DSI-1:&lt;Modus&gt;,rotate=&lt;Grad&gt;. NICHT über xrandr oder display_lcd_rotate "
    "versuchen - an echter Hardware bestätigt (beim alten Display): xrandr --output DSI-1 --rotate "
    "wird zwar anstandslos angenommen, das Panel zeichnet aber nie tatsächlich neu, selbst nach "
    "einem erzwungenen Modeset. display_lcd_rotate/lcd_rotate ist unter KMS ebenfalls wirkungslos.",
    "<b>Touch-Koordinaten:</b> bei 180° hat sich beim alten Display gezeigt, dass X11/libinput die "
    "Touch-Koordinaten am gedrehten Ausgang automatisch mitkorrigiert, zusätzlich gesetztes "
    "invx/invy hat das nochmal drübergedreht. Bei 90°/270° ist das noch nicht getestet - anders "
    "als bei 180° vertauschen 90°/270° die X/Y-Achsen, ob das automatisch mitkorrigiert wird oder "
    "invx/invy/swapxy von Hand nötig sind, muss an echter Hardware geprüft werden.",
])

# ============================================================ 10. Kiosk-Autostart
h1("11. Kiosk-Autostart (Chromium fullscreen, ohne Desktop-Umgebung)")
p(
    "Da die Basis „Lite“ keine Desktop-Umgebung mitbringt, gibt es auch kein lightdm/LXDE, in das "
    "sich der Kiosk einhängen könnte. Stattdessen startet ein eigener systemd-Dienst "
    "(owlbox-kiosk.service) X direkt selbst (per startx), übernimmt dafür tty1 und lässt "
    "scripts/kiosk.sh (das Chromium im Kiosk-Modus startet) als einzigen „Client“ laufen - keine "
    "Fensterleiste, kein Dateimanager-Desktop, kein Panel. Mit aktivem KMS-Treiber findet X's "
    "eigener, automatisch gewählter „modesetting“-Treiber /dev/dri/card0 von selbst - keine "
    "eigene Xorg-Konfiguration nötig (anders als beim alten Display, das X explizit auf einen "
    "Framebuffer-Treiber zwingen musste)."
)
code([
    "# X ohne Display-Manager erlauben:",
    "cat > /etc/X11/Xwrapper.config <<'EOF'",
    "allowed_users=anybody",
    "needs_root_rights=yes",
    "EOF",
    "",
    "sudo cp /opt/owlbox/systemd/owlbox-kiosk.service /etc/systemd/system/",
    "sudo systemctl daemon-reload",
    "sudo systemctl enable --now owlbox-kiosk.service",
])
story.append(note_box(
    "owlbox-kiosk.service bringt Conflicts=getty@tty1.service schon mit, muss also "
    "getty@tty1.service nicht extra deaktiviert bekommen - läuft aber sauberer, wenn man es "
    "trotzdem tut (sudo systemctl disable getty@tty1.service), damit dort kein ungenutzter "
    "Login-Prompt mehr mitstartet."
))
p(
    "Läuft doch eine volle Desktop-Umgebung (z.B. weil bewusst die volle Variante statt Lite "
    "geflasht wurde), lässt sich der Kiosk alternativ ganz klassisch über deren Autostart-Datei "
    "einhängen: ~/.config/lxsession/LXDE-pi/autostart um die Zeile "
    "@/opt/owlbox/scripts/kiosk.sh ergänzen."
)
story.append(note_box(
    "owlbox-kiosk.service läuft bewusst mit niedrigerer CPU-/IO-Priorität als owlbox.service "
    "(Nice=15, IOSchedulingClass=best-effort, IOSchedulingPriority=7). Grund: Chromium läuft "
    "auf dieser Hardware komplett softwaregerendert (keine GPU-Beschleunigung verfügbar) - ohne "
    "Prioritätsdifferenz konkurrieren Chromium und mpv (läuft in owlbox.service) mit exakt "
    "gleicher Priorität um die knappe CPU eines Pi 3B+. Ein positiver Nice-Wert braucht keine "
    "besonderen Rechte - install.sh trägt das automatisch ein und startet owlbox-kiosk.service "
    "bei Bedarf neu, damit die neue Priorität auch ohne kompletten Neustart greift.",
))
story.append(note_box(
    "Hinweis für den Pi 5: Der komplette Rest dieses Abschnitts (Nice-Fix, die folgenden "
    "Korrekturen/Vermutungen zum Knacken, die entfernten Dauerschleifen) wurde ausschließlich an "
    "einem Pi 3B+ untersucht - \"die knappe CPU eines Pi 3B+\" trifft auf einen Pi 5 (deutlich "
    "schnellere CPU, zudem echte GPU-Beschleunigung für Chromium grundsätzlich möglich) so "
    "womöglich gar nicht mehr zu. Die Priorisierung selbst bleibt harmlos, ob sie auf einem Pi 5 "
    "überhaupt noch etwas bewirkt ist offen - noch nicht an echter Pi-5-Hardware verifiziert.",
    kind="warn",
))
story.append(note_box(
    "Korrektur, an echter Hardware geprüft: Dieser Nice-Fix allein hat ein durchgehendes "
    "Knacken bei Wiedergabe NICHT behoben - mit dem Fix aktiv knackte es an echter Hardware "
    "weiterhin. vcgencmd get_throttled zeigte 0x0 (keine Unterspannung/Drosselung), top zeigte "
    "im knackenden Zustand noch 62.5% CPU im Leerlauf (Load Average 0.52) und dmesg keinerlei "
    "ALSA-/I2S-Fehler - die CPU war im klassischen Sinn nie wirklich ausgelastet. Die "
    "Priorisierung bleibt trotzdem bestehen (kostet nichts), war aber nicht die vollständige "
    "Lösung. Aktuelle, noch nicht an echter Hardware verifizierte Vermutung: kontinuierliches "
    "Repaint im Kiosk selbst (unendlich laufende CSS-Animation für lange Story-Titel als "
    "Laufschrift, sowie ein setInterval alle 450ms für die VU-Meter-Balken) erzeugte auf dem "
    "softwaregerenderten Chromium regelmäßige kurze Lastspitzen, die in einer top-Momentaufnahme "
    "nicht auffallen, aber mpvs Audio-Thread gelegentlich einen Scheduling-Slot gekostet haben "
    "könnten. Beide Dauerschleifen wurden entfernt (Laufschrift durch einfaches Abschneiden mit "
    "\"...\" ersetzt, VU-Balken randomisieren nur noch einmal beim Start der Wiedergabe) - "
    "dieser Fix ist Stand jetzt noch nicht an echter Hardware getestet.",
    kind="warn",
))

# ============================================================ 11. Konfiguration
h1("12. Konfigurationsdatei (config.yaml)")
p(
    "Alle in dieser Anleitung genannten Werte (Pins, Schrittweiten, Zeiten) stehen gesammelt in "
    "config/config.yaml (aus config/config.example.yaml kopieren). Die wichtigsten Abschnitte:"
)
story.append(spec_table(
    [
        ["Abschnitt", "Wichtigste Werte"],
        ["audio:", "alsa_device, mixer_control, default_volume, volume_step, chime_enabled"],
        ["rfid:", "reader, reset_pin, poll_interval"],
        ["gpio:", "button_next/prev, encoder_clk/dt/switch, backlight_pin, "
         "brightness_encoder_clk/dt, shutdown_hold_seconds, seek_hold_seconds"],
        ["playback:", "restart_track_after_seconds, position_save_interval, auto_sleep_minutes, "
         "sleep_fade_seconds"],
        ["network:", "hotspot_ssid, hotspot_password, hotspot_after_seconds"],
        ["web:", "host, port, secret_key"],
    ],
    col_widths=[35 * mm, 125 * mm],
))
story.append(note_box(
    "config/config.yaml ist in .gitignore eingetragen, damit lokale, gerätespezifische Werte "
    "(insb. das Session-Secret) nie versehentlich committet werden."
))

# ---------------------------------------------------------------- build
doc = TocDocTemplate(
    OUT, pagesize=(PAGE_W, PAGE_H),
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=22 * mm, bottomMargin=20 * mm,
    title="OwlBox Verkabelung", author="OwlBox",
)

on_cover = partial(
    cover_page,
    kicker="OWLBOX",
    title=["Verkabelung"],
    subtitle=["Vollständige Hardware-Referenz:", "Pinbelegung, DSI-Display, HiFiBerry, Netzwerk-Fallback."],
    meta_lines=["Hardware-Aufbau Raspberry Pi 5", "Schnelleinstieg: OwlBox-Schnellstart.pdf"],
)
on_page = partial(draw_header_footer, title=TITLE)

doc.multiBuild(story, onFirstPage=on_cover, onLaterPages=on_page)
print("wrote", OUT)
