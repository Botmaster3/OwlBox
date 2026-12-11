import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO_ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"
from functools import partial

from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, PageBreak, ListFlowable, ListItem,
)

from pdf_common import (
    PAGE_W, PAGE_H, MARGIN, ACCENT, ACCENT_DARK, DARK, TEXT, MUTED, RULE, LIGHT_BG,
    S_H1, S_H2, S_H3, S_BODY, S_BODY_TIGHT, S_SMALL, S_BULLET, S_LABEL, S_MONO,
    spec_table, note_box, cover_page, draw_header_footer,
    make_toc, TocDocTemplate, style,
    imager_window_mockup, terminal_mockup, browser_mockup,
    screenshot_with_chrome, screenshot,
)

OUT = str(REPO_ROOT / "owlbox/web/static/docs/OwlBox-Installation.pdf")
TITLE = "OwlBox – Installation"

story = []
S_CODE_BLOCK = style("CodeBlock", fontName="DejaVuSansMono", fontSize=8.3, leading=12,
                      textColor=ACCENT_DARK, spaceAfter=6, leftIndent=8)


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


def code(lines):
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


def step(number, title, *paragraphs):
    num = Table([[Paragraph(str(number), S_LABEL)]], colWidths=[9 * mm], rowHeights=[9 * mm])
    num.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "DejaVuSans-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("ROUNDEDCORNERS", [5, 5, 5, 5]),
    ]))
    cell = [Paragraph(title, S_H3)] + [Paragraph(t, S_BODY) for t in paragraphs]
    row = Table([[num, cell]], colWidths=[13 * mm, PAGE_W - 2 * MARGIN - 13 * mm])
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(row)


def mono(t):
    return f"<font face=\"DejaVuSansMono\" size=\"9\">{t}</font>"


# ============================================================ Titelseite
story.append(PageBreak())

# ============================================================ Inhalt
toc = make_toc()
story.append(Paragraph("Inhalt", S_H1))
story.append(toc)

# ============================================================ 1. Voraussetzungen
h1("1. Was du brauchst")
h2("1.1 Hardware")
bullets([
    "Raspberry Pi 5 (4GB) mit aktiver Kühlung (z.B. GeeekPi Low-Profile Plus CPU Cooler, steckt "
    "auf den eingebauten 4-Pin-Lüfteranschluss FAN, kein GPIO nötig). Der Pi 5 läuft nur mit "
    "Raspberry Pi OS <b>Bookworm</b> (Pflicht – das neuere Trixie wird noch nicht unterstützt, "
    "die Installation bricht dort ab); Einstellungen stehen in /boot/firmware/config.txt. "
    "Noch nicht an echter Hardware verifiziert, siehe OwlBox-Verkabelung.pdf Kapitel 3.1.",
    "microSD-Karte, mindestens 8 GB (16 GB oder mehr empfohlen), Class 10",
    "Netzteil 18 V (bei 4-Ω-Lautsprechern 12–18 V, nie über 24 V) an die Hohlbuchse des HiFiBerry Amp2 - der Amp2 versorgt den Pi mit. "
    "Mit verbautem Amp2 KEIN USB-C-Netzteil am Pi, nie beide gleichzeitig (siehe OwlBox-Verkabelung.pdf "
    "Kapitel 3.1). Für den ersten Start ohne Amp2 optional ein USB-C-Netzteil, siehe Abschnitt „Erster Start“.",
    "HiFiBerry Amp2 (I2S-Verstärker-HAT) + Lautsprecher - sitzt wegen der aktiven Kühlung nicht "
    "mehr direkt auf dem Pi, sondern hochkant über Nano HAT Hacker und Winkel-Wannenstecker "
    "(Wanne OBEN), siehe OwlBox-Verkabelung.pdf Kapitel 3.2",
    "RC522 RFID-Modul + mindestens ein RFID-Chip oder eine RFID-Karte (13,56 MHz, Typ MIFARE Classic oder NTAG213/215/216)",
    "Waveshare 5″ DSI Touch Display (5-DSI-TOUCH-A, 720×1280) - noch nicht an echter "
    "Hardware verifiziert, siehe OwlBox-Verkabelung.pdf Kapitel 1.1",
    "2 Taster, 2 Dreh-Encoder (KY-040) - siehe OwlBox-Verkabelung.pdf für die genaue Bauteilliste",
    "PC oder Laptop mit SD-Kartenleser (zum Beschreiben der SD-Karte) - Windows, macOS oder Linux",
    "Netzwerkkabel oder WLAN-Zugang für den Pi",
])
h2("1.2 Software (auf deinem PC)")
bullets([
    "Raspberry Pi Imager (kostenlos, für Windows/macOS/Linux) - " + mono("raspberrypi.com/software"),
    "Ein SSH-fähiges Terminal (bei allen drei Betriebssystemen bereits eingebaut bzw. mit "
    "Bordmitteln nachrüstbar - Details dazu jeweils im passenden Kapitel)",
])
story.append(note_box(
    "Diese Anleitung führt vom leeren Raspberry Pi bis zur fertig eingerichteten, laufenden "
    "OwlBox. Die Kapitel 2, 3 und 4 enthalten dafür die komplette Anleitung gleich dreimal - "
    "einmal für Windows, einmal für macOS und einmal für Linux, jeweils vollständig und "
    "in sich abgeschlossen. Einfach das passende Kapitel wählen und von vorn bis hinten "
    "durcharbeiten, ohne zwischendurch etwas anderswo nachschlagen zu müssen. Für die reine "
    "Bedienung danach siehe OwlBox-Schnellstart.pdf und OwlBox-Bedienungsanleitung.pdf, für die "
    "komplette Verkabelungsreferenz OwlBox-Verkabelung.pdf - hierhin wird an den passenden "
    "Stellen verwiesen."
))


# ============================================================ Gemeinsamer Aufbau für die drei
# Betriebssystem-Kapitel (Windows / macOS / Linux) - bewusst als eine Funktion, die dreimal mit
# unterschiedlichen Parametern aufgerufen wird, statt dreimal von Hand ausformuliert: so bleiben
# alle drei Fassungen garantiert inhaltsgleich, nur die paar echten Unterschiede (Imager-Installation,
# Terminal-App, Tastenkombination, SD-Karte auswerfen) wandern als Parameter durch.
def install_section(n, os_name, imager_steps, terminal_name, terminal_open, eject_hint,
                     app_name, os_key):
    h1(f"{n}. Installation unter {os_name}")
    p(
        f"Vollständige Schritt-für-Schritt-Anleitung für {os_name} - von der leeren SD-Karte bis "
        "zur fertig eingerichteten, laufenden OwlBox. Dieser Abschnitt wiederholt bewusst alles "
        "noch einmal komplett (auch wenn du schon eines der anderen Betriebssysteme "
        "durchgearbeitet hast) - nichts muss anderswo nachgeschlagen werden."
    )

    # -- X.1 Imager installieren --------------------------------------------
    h2(f"{n}.1 Raspberry Pi Imager installieren")
    p("Diese Anleitung beschreibt den Imager <b>ab Version 2.0</b> (geprüft mit 2.0.10). Ältere "
      "Versionen sehen anders aus – dann die aktuelle Version neu herunterladen. Die Version steht "
      "oben im Fenstertitel („Raspberry Pi Imager v2.0.10“).")
    for i, (title, *paras) in enumerate(imager_steps, start=1):
        step(i, title, *paras)

    # -- X.2 OS flashen -------------------------------------------------------
    h2(f"{n}.2 Raspberry Pi OS auf die SD-Karte flashen")
    p("SD-Karte in den PC stecken (bzw. in den Kartenleser) und den Raspberry Pi Imager öffnen. "
      "Der Imager (ab Version 2.0, hier beschrieben mit 2.0.10, deutsche Oberfläche) führt "
      "Schritt für Schritt durch die Einrichtung: links steht die Liste <b>Modell → "
      "Betriebssystem → Speicher → Anpassung → Schreiben → Fertig</b>, unten rechts geht es "
      "jeweils mit <b>WEITER</b> zum nächsten Schritt, mit <b>ZURÜCK</b> einen Schritt zurück. "
      "Die Bilder sind am Mac aufgenommen; unter Windows und Linux sieht nur der Fensterrahmen "
      "anders aus. Die Zahlen in den Bildern zeigen die Reihenfolge der Klicks.")
    story.append(note_box(
        "Die Werte (Hostname, Benutzer, WLAN-Name) sind nur Beispiele – trage "
        "deine eigenen ein. <b>Nicht</b> auf „ANPASSUNG ÜBERSPRINGEN“ klicken: ohne die Anpassung "
        "hat der Pi weder WLAN noch SSH, und du kommst nicht an ihn heran."
    ))
    step(1, "Modell",
         "„Wählen Sie Ihr Raspberry Pi-Modell aus“: ganz oben <b>Raspberry Pi 5</b> anklicken "
         "(„Raspberry Pi 5, 500 / 500+, and Compute Module 5“), dann <b>WEITER</b>.")
    story.append(screenshot(str(ASSETS / "imager2-modell.jpg"), "Schritt 1: Raspberry Pi 5 wählen (1), dann WEITER (2).", max_width=125 * mm))
    step(2, "Betriebssystem – unbedingt Bookworm",
         "In der Liste „Betriebssystem auswählen“ steht oben das neueste System (<b>Trixie</b>) – "
         "das ist für die OwlBox <b>falsch</b>, die Installation bricht dort beim Paket lgpio ab. "
         "Stattdessen <b>„Raspberry Pi OS (other)“</b> öffnen und in der Liste nach unten scrollen "
         "bis <b>„Raspberry Pi OS (Legacy, 64-bit) Lite“</b>. Darunter muss stehen: „A port of "
         "Debian <b>Bookworm</b> with security updates and <b>no desktop environment</b>“ "
         "(Download ca. 420 MB). Anklicken (wird blau hinterlegt), dann <b>WEITER</b>.",
         "Nicht verwechseln: „… (Legacy, 64-bit)“ ohne „Lite“ (mit Desktop, ca. 1,1 GB) und "
         "„… (Legacy, 64-bit) Full“ (ca. 3,4 GB) sind falsch. „Legacy“ heißt nur „vorherige "
         "Version“: Bookworm bekommt weiter Sicherheitsupdates. Es hat den modernen "
         f"KMS-Grafiktreiber (das Display braucht keinen extra Treiber, siehe {n}.5), aber keine "
         "Desktop-Umgebung – OwlBox startet für den Kiosk selbst nur ein minimales X.")
    story.append(screenshot(str(ASSETS / "imager2-betriebssystem.jpg"), "Schritt 2: „Raspberry Pi OS (Legacy, 64-bit) Lite“ – Debian Bookworm, ohne Desktop (1), dann WEITER (2).", max_width=125 * mm))
    step(3, "Speicher",
         "„Wählen Sie ihr Speichermedium aus“: die SD-Karte anklicken. Sie heißt oft nur nach dem "
         "Kartenleser, z. B. „Generic STORAGE DEVICE Media“, mit der Größe darunter (z. B. "
         "„238.4 GB“ – passt die Zahl zu deiner Karte?). Den Haken „Systemlaufwerke "
         "ausschließen“ gesetzt lassen. <b>Alles auf der Karte wird überschrieben.</b> "
         "Dann <b>WEITER</b>.")
    story.append(screenshot(str(ASSETS / "imager2-speicher.jpg"), "Schritt 3: SD-Karte wählen (1), Haken angehakt lassen (2), WEITER (3).", max_width=125 * mm))
    step(4, "Anpassung",
         "Jetzt folgen nacheinander fünf Seiten (links unter „Anpassung“ zu sehen). Jede mit "
         "<b>WEITER</b> abschließen:")
    bullets([
        "<b>Hostname</b> („Anpassung: Hostnamen auswählen“): " + mono("owlbox") + " eintragen. "
        "Damit ist der Pi später unter " + mono("owlbox.local") + " erreichbar. Nur Buchstaben, "
        "Zahlen und Bindestriche.",
        "<b>Lokalisierung</b>: Hauptstadt „Berlin (Germany)“, Zeitzone „Europe/Berlin“, "
        "Tastaturlayout „de“.",
        "<b>Benutzer</b> („Anpassung: Benutzernamen auswählen“): Benutzername, z. B. " +
        mono("pi") + " (nur Kleinbuchstaben, Zahlen, Unterstrich, Bindestrich), und ein Passwort "
        "zweimal. Beides aufschreiben – du brauchst es später zum Anmelden am Pi. (Das ist nicht der "
        "OwlBox-Verwaltungslogin, der kommt später im Browser.) Hast du den Imager schon einmal "
        "benutzt, steht dort „Gespeichert (versteckt)“: das alte Passwort wird übernommen, wenn "
        "du nichts änderst.",
        "<b>WLAN</b> („Anpassung: WLAN auswählen“): „GESICHERTES NETZWERK“ lassen, bei SSID den "
        "Namen deines WLANs genau so eintragen, wie er am Handy erscheint (Groß-/Kleinschreibung, "
        "Ausrufezeichen), Passwort zweimal. „Verborgene SSID“ nur anhaken, wenn dein WLAN "
        "unsichtbar ist. Mit Netzwerkkabel kannst du die Felder leer lassen. Tipp: Den "
        "WLAN-Namen nehmen, in dem auch dein Rechner ist – sonst findest du den Pi nicht.",
        "<b>Fernzugriff</b> („Anpassung: SSH Authentifizierung“): Schalter <b>„SSH aktivieren“</b> "
        "einschalten (rot), darunter „<b>Passwort zur Authentifizierung verwenden</b>“ wählen.",
    ])
    story.append(screenshot(str(ASSETS / "imager2-hostname.jpg"), "Anpassung – Hostname: owlbox eintragen (1), WEITER (2). „ANPASSUNG ÜBERSPRINGEN“ nie anklicken.", max_width=125 * mm))
    story.append(screenshot(str(ASSETS / "imager2-lokalisierung.jpg"), "Anpassung – Lokalisierung: Berlin, Europe/Berlin, de (1), WEITER (2).", max_width=125 * mm))
    story.append(screenshot(str(ASSETS / "imager2-benutzer.jpg"), "Anpassung – Benutzer: Benutzername (1), Passwort zweimal (2), WEITER (3).", max_width=125 * mm))
    story.append(screenshot(str(ASSETS / "imager2-wlan.jpg"), "Anpassung – WLAN: Name deines WLANs (1, Beispiel), Passwort zweimal (2), WEITER (3).", max_width=125 * mm))
    story.append(screenshot(str(ASSETS / "imager2-fernzugriff.jpg"), "Anpassung – Fernzugriff: SSH aktivieren (1), Passwort zur Authentifizierung (2), WEITER (3).", max_width=125 * mm))
    step(5, "Schreiben",
         "Seite „Schreibe Image“: die Zusammenfassung prüfen – Modell <b>Raspberry Pi 5</b>, "
         "Betriebssystem <b>Raspberry Pi OS (Legacy, 64-bit) Lite</b>, Speicher = deine SD-Karte, "
         "und unter „Anzuwendende Anpassungen“ fünf Punkte: Hostname, Lokalisierung, Benutzerkonto, "
         "WLAN konfiguriert, <b>SSH aktiviert</b>. Fehlt etwas, mit ZURÜCK bzw. links auf den "
         "Punkt klicken und nachtragen. Dann <b>SCHREIBEN</b> und bestätigen; der Mac/PC fragt "
         "eventuell nach dem Administrator-Passwort deines Rechners.")
    story.append(screenshot(str(ASSETS / "imager2-schreiben.jpg"), "Schritt 5: Zusammenfassung prüfen (1, 2), dann SCHREIBEN (3).", max_width=125 * mm))
    step(6, "Fertig",
         "Schreiben und Prüfen dauern einige Minuten. Wenn „Fertig“ erscheint, die SD-Karte "
         f"sicher auswerfen ({eject_hint}) und herausnehmen.")

    # -- X.3 Erster Start -------------------------------------------------------
    h2(f"{n}.3 Erster Start und Verbindung zum Pi")
    story.append(note_box(
        "Vor dem ersten Einschalten mit verbautem Amp2 die Pflicht-Prüfung mit dem Multimeter "
        "machen: OwlBox-Verkabelung.pdf, Kapitel 3.2, und docs/hardware/amp2-halterung/LIESMICH.md, "
        "Abschnitt „Pflicht vor dem ersten Einschalten“ (Schritte 0–7). Nie USB-C am Pi und "
        "Netzteil am Amp2 gleichzeitig. Netzteilpolarität messen: am Winkelstecker etwa 18 V "
        "OHNE Minuszeichen. Steht ein Minus davor, Netzteil ab und Adern prüfen. USB-C am Pi nur, "
        "solange der Amp2 noch nicht verbaut ist; sobald er steckt, gilt ausschließlich das "
        "Netzteil am Amp2.",
        kind="warn",
    ))
    p(
        "SD-Karte in den Pi einsetzen. Für die allererste Inbetriebnahme reicht Strom + "
        "Netzwerk - die restliche Hardware (HiFiBerry, Display, RC522, Taster/Encoder) kommt "
        f"erst in {n}.4 dazu, wenn die Software-Grundlage steht."
    )
    p(
        "<b>Strom für den ersten Start (Pi 5):</b> Solange der Amp2 noch nicht steckt, geht ein "
        "USB-C-Netzteil am Pi: am besten das offizielle 27-W-Netzteil (5 V / 5 A). Ein normales "
        "5-V/3-A-Netzteil reicht für die Einrichtung ebenfalls; der Pi 5 begrenzt dann den Strom an "
        "den USB-Buchsen auf 600 mA, für die Einrichtung ohne USB-Geräte ist das egal. Hast du kein USB-C-Netzteil, baue zuerst den Amp2 "
        "ein, mache die Pflicht-Prüfung und starte gleich über das 18-V-Netzteil am Amp2. "
        "Sobald der Amp2 steckt, nie mehr USB-C am Pi. Über den Amp2 (GPIO-5-V) bleibt die "
        "600-mA-Grenze an USB dauerhaft und der Pi bootet nicht von USB; für die OwlBox ohne "
        "USB-Geräte ist das unkritisch. usb_max_current_enable nicht setzen."
    )
    p("Nach dem Einschalten 1–2 Minuten warten – der erste Start dauert länger als spätere.")
    h3("IP-Adresse des Pi herausfinden")
    p("Der Pi bekommt vom Router eine Adresse wie " + mono("192.168.178.45") + " (FRITZ!Box) oder "
      + mono("192.168.0.23") + " / " + mono("192.168.1.23") + " (andere Router). Drei Wege, sie zu finden:")
    step(1, "Mit dem Namen probieren (am einfachsten)",
         f"{terminal_open} öffnen und " + mono("ping owlbox.local") + " eingeben (unter Windows "
         "endet ping von selbst, unter macOS/Linux mit Strg+C beenden). Steht dort eine Antwort wie "
         + mono("Antwort von 192.168.178.45") + " bzw. " + mono("64 bytes from 192.168.178.45") +
         ", ist das die IP-Adresse. Steht dort eine Adresse mit Doppelpunkten (IPv6), "
         + mono("ping -4 owlbox.local") + " nehmen. Kommt eine Fehlermeldung wie „konnte Host nicht "
         "finden“ oder „Unknown host“, Weg 2 nehmen.")
    step(2, "Im Router nachsehen",
         "Router-Oberfläche im Browser öffnen (FRITZ!Box: " + mono("fritz.box") + ", sonst meist "
         + mono("192.168.0.1") + " oder " + mono("192.168.1.1") + "). FRITZ!Box: „Heimnetz → "
         "Netzwerk → Netzwerkverbindungen“. Dort das Gerät „owlbox“ (der Hostname aus dem Imager) "
         "suchen, daneben steht die IP-Adresse. Tipp: In der FRITZ!Box beim Gerät (Stift-Symbol) „Diesem "
         "Netzwerkgerät immer die gleiche IPv4-Adresse zuweisen“ anhaken, dann ändert sie sich nie.")
    step(3, "Mit dem Handy",
         "Eine Netzwerk-Scanner-App (z. B. „Fing“) im selben WLAN zeigt alle Geräte; der Pi "
         "heißt „owlbox“ oder „Raspberry Pi“.")
    h3("Per SSH mit dem Pi verbinden (IP-Adresse eingeben)")
    p("Die Form ist immer " + mono("ssh BENUTZER@ADRESSE") + ". BENUTZER ist der Benutzername, den "
      "du im Imager festgelegt hast (nicht unbedingt „pi“). ADRESSE ist entweder "
      + mono("owlbox.local") + " oder die IP-Adresse. Beispiele (das letzte für einen Benutzer „anna“):")
    code([
        "ssh pi@owlbox.local",
        "ssh pi@192.168.178.45",
        "ssh anna@192.168.178.45",
    ])
    bullets([
        "Beim allerersten Verbinden fragt SSH „Are you sure you want to continue connecting "
        "(yes/no/[fingerprint])?“ – " + mono("yes") + " ausschreiben und Enter drücken.",
        "Dann das Passwort aus dem Imager eingeben. Beim Tippen erscheint <b>nichts</b> (keine "
        "Sternchen) – das ist normal. Einfach tippen und Enter.",
        "Erfolgreich verbunden, wenn die Zeile so aussieht: " + mono("pi@owlbox:~ $") +
        ". Alles Weitere tippst du jetzt auf dem Pi.",
        "Verbindung abbrechen/beenden: " + mono("exit") + ".",
        "In allen folgenden Beispielen steht " + mono("pi") + " als Benutzername und "
        + mono("owlbox.local") + " als Adresse – setze deinen Benutzernamen bzw. die IP-Adresse ein.",
    ])
    story.append(note_box(
        "<b>Warnung „REMOTE HOST IDENTIFICATION HAS CHANGED!“ – kommt fast immer vor.</b> "
        "Hast du schon einmal mit einem Pi unter dieser Adresse gearbeitet und die SD-Karte neu "
        "beschrieben oder einen neuen Pi eingesetzt, bricht SSH mit dieser Meldung ab "
        "(darunter „Offending ED25519 key in …/.ssh/known_hosts“ – statt ED25519 kann auch ECDSA oder RSA stehen – und „Host key verification "
        "failed.“). Grund: Jedes frisch installierte System hat eine neue Kennung, dein Rechner "
        "kennt aber noch die alte. Die Warnung ist dann harmlos. Lösung – auf deinem Rechner, "
        "nicht auf dem Pi, mit deiner IP-Adresse statt der Beispieladresse:<br/>"
        + mono("ssh-keygen -R 192.168.178.45") + "<br/>"
        + mono("ssh-keygen -R owlbox.local") + "<br/>"
        "(„not found“ bei einer der beiden Zeilen ist in Ordnung.) Danach neu verbinden und die "
        "Frage nach dem Fingerprint mit " + mono("yes") + " beantworten. Nur wenn du an Pi und "
        "SD-Karte nichts geändert hast, nimm die Warnung ernst und verbinde dich nicht.",
        kind="warn",
    ))
    p(
        "Nach dem Verbinden kurz prüfen, ob wirklich Bookworm installiert ist: "
        + mono("grep VERSION_CODENAME /etc/os-release") + " muss " + mono("VERSION_CODENAME=bookworm")
        + " zeigen. Steht dort " + mono("trixie") + ", die SD-Karte mit der Legacy-Variante "
        f"(Schritt 2 in Abschnitt {n}.2) neu beschreiben – sonst bricht die Installation später ab."
    )
    p(
        "Jetzt wie oben per SSH verbinden. Raspberry Pi OS Lite "
        "bringt git nicht von Haus aus mit - gleich mit installieren, dann das System einmal "
        "komplett aktualisieren und neu starten:"
    )
    story.append(terminal_mockup(app_name, [
        (True, "ssh pi@owlbox.local"),
        (False, "pi@owlbox.local's password:"),
        (False, "Linux owlbox 6.12 ..."),
        (True, "sudo apt update"),
        (True, "sudo apt install -y git"),
        (True, "sudo apt full-upgrade -y"),
        (True, "sudo reboot"),
    ], os_key=os_key))
    p("Zum Abtippen bzw. Kopieren, Zeile für Zeile:")
    code([
        "ssh pi@owlbox.local",
        "sudo apt update",
        "sudo apt install -y git",
        "sudo apt full-upgrade -y",
        "sudo reboot",
    ])
    story.append(note_box(
        "Falls owlbox.local nicht gefunden wird: manche Router/Netzwerke unterstützen mDNS "
        "(.local-Namen) nicht. Dann die IP-Adresse des Pi direkt verwenden - am Router "
        "nachsehen oder, falls ein Bildschirm+Tastatur direkt am Pi angeschlossen ist, dort " +
        mono("hostname -I") + " ausführen."
    ))
    story.append(note_box(
        f"Kein SSH-Client zur Hand? Empfohlen wird {terminal_name}."
    ))

    # -- X.4 Hardware verkabeln --------------------------------------------------
    h2(f"{n}.4 Hardware verkabeln")
    p(
        "Jetzt den Pi <b>vom Strom trennen</b> und die komplette restliche Hardware verkabeln: "
        "HiFiBerry Amp2 (wegen der aktiven Kühlung hochkant über Nano HAT Hacker und "
        "Wannenstecker, siehe OwlBox-Verkabelung.pdf Kapitel 3.2), RC522-RFID-Leser, beide Taster, "
        "beide Dreh-Encoder sowie das 5″-Waveshare-Touch-Display - per DSI-Flachbandkabel am "
        "eigenen DSI-Steckplatz (keine Steckplatzkollision mit dem HiFiBerry). Der Pi 5 hat dafür zwei "
        "schmale 22-polige Buchsen (CAM/DISP 0 und 1): Flachbandkabel 22-polig auf 15-polig nehmen "
        "und an Buchse 1 stecken – das Overlay aus install.sh nutzt Buchse 1 (für Buchse 0 "
        "bräuchte es den Zusatz ,dsi0). Die Bedienteile "
        "hängen an einem DuPont-2×20-Gehäuse auf den Stiften vorn am Amp2. Für das Display "
        "optional 5 V (Pin 4) und GND (Pin 20), nur falls laut Waveshare-Handbuch nötig."
    )
    story.append(note_box(
        "Die komplette, detaillierte Verkabelung (jeder Pin, jedes Bauteil, inkl. "
        "Schaltplan-Grafiken) steht in <b>OwlBox-Verkabelung.pdf</b> - diese Anleitung hier "
        "wiederholt sie bewusst nicht, um nicht an zwei Stellen unterschiedlich aktuell zu "
        "sein. Erst weiterlesen, wenn die Hardware fertig verkabelt ist."
    ))
    p(
        "Danach den Pi wieder mit Strom versorgen und erneut per SSH verbinden. Mit verbautem Amp2 "
        f"ausschließlich über das Netzteil an der Hohlbuchse des Amp2, und erst nach der "
        f"Pflicht-Prüfung aus der Warnbox in Kapitel {n}.3."
    )

    # -- X.5 Software installieren ------------------------------------------------
    h2(f"{n}.5 OwlBox-Software installieren")
    h3(f"{n}.5.1 Code herunterladen")
    story.append(terminal_mockup(app_name, [
        (True, "git clone https://github.com/Botmaster3/owlbox.git"),
        (True, "cd owlbox"),
    ], os_key=os_key))
    p("Zum Abtippen bzw. Kopieren:")
    code([
        "git clone https://github.com/Botmaster3/owlbox.git",
        "cd owlbox",
    ])
    h3(f"{n}.5.2 Installationsskript ausführen (1. Durchlauf)")
    story.append(terminal_mockup(app_name, [
        (True, "sudo ./scripts/install.sh"),
        (False, "[*] Installiere Systempakete ..."),
        (False, "[*] Aktiviere SPI/I2C ..."),
        (False, "[*] Trage HiFiBerry- und Display-Overlay in config.txt ein ..."),
        (False, "[*] Neustart erforderlich - starte neu ..."),
    ], os_key=os_key))
    p("Zum Abtippen bzw. Kopieren:")
    code(["sudo ./scripts/install.sh"])
    p(
        "Für die in Kapitel 1 gelistete Standardhardware (HiFiBerry Amp2, Waveshare-"
        "Touch-Display) automatisiert das Skript inzwischen praktisch alles, was früher von "
        "Hand nachgetragen werden musste. Im ersten Durchlauf erledigt es:"
    )
    bullets([
        "Benötigte System-Pakete installieren (Python, mpv, alsa-utils, git, Chromium, ein "
        "minimaler X-Stack für den Kiosk, ...)",
        "SPI (für den RC522) und I2C aktivieren",
        "Ungenutzte Dienste und Boot-Wartezeiten abschalten, um den Bootvorgang zu verkürzen",
        "Einen eigenen Service-User „owlbox“ anlegen (mit Zugriff auf gpio/spi/audio/video/i2c)",
        "Die Anwendung nach " + mono("/opt/owlbox") + " kopieren, eine "
        "Python-virtuelle-Umgebung anlegen und alle Abhängigkeiten installieren",
        mono("config/config.yaml") + " aus der Vorlage anlegen, falls noch nicht vorhanden",
        "HiFiBerry-Overlay (" + mono("dtoverlay=hifiberry-dacplus") + ", passend zum "
        "TAS5756M-Chip des Amp2 - auf einem Pi 5 automatisch " +
        mono("dtoverlay=hifiberry-dacplus-std") + " stattdessen, noch nicht an echter "
        "Pi-5-Hardware verifiziert) sowie den Grafiktreiber-Overlay (" +
        mono("dtoverlay=vc4-kms-v3d,noaudio") + " plus " +
        mono("dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a") +
        " fürs Display, noch nicht an echter Hardware verifiziert) in config.txt eintragen - "
        "das Display selbst braucht keinen separaten Treiber-Installer",
        "Den Pi am Ende automatisch neu starten",
    ])
    story.append(note_box(
        "Meldet das Skript am Ende trotzdem, dass ein Neustart noch aussteht (z.B. weil der "
        "automatische Neustart fehlgeschlagen ist): einmal von Hand " + mono("sudo reboot") +
        " ausführen, bevor der zweite Durchlauf sinnvoll ist."
    ))
    story.append(note_box(
        "Was konkret abgeschaltet wird: die Dienste bluetooth, hciuart, triggerhappy, "
        "ModemManager und dphys-swapfile (auf dieser Box ungenutzt), der Text-Login auf tty1 "
        "(der Kiosk übernimmt dieses Terminal direkt), das Warten auf eine Netzwerkverbindung "
        "beim Boot sowie der Boot-Splash-Bildschirm. Alles reine Boot-Zeit-Optimierungen ohne "
        "Funktionsverlust für OwlBox."
    ))
    h3(f"{n}.5.3 Installationsskript erneut ausführen (2. Durchlauf, nach dem Neustart)")
    p(
        "Nach dem Neustart erneut per SSH verbinden und das Skript noch einmal starten - dafür "
        "nicht mehr in das Repo-Verzeichnis wechseln, sondern den stabilen Befehl "
        + mono("owlbox-install") + " verwenden, den der erste Durchlauf gerade selbst unter "
        "/usr/local/bin angelegt hat:"
    )
    story.append(terminal_mockup(app_name, [
        (True, "sudo owlbox-install"),
        (False, "[*] Richte Kiosk-Autostart ein ..."),
        (False, "[OK] Alles eingerichtet."),
    ], os_key=os_key))
    p("Zum Abtippen bzw. Kopieren:")
    code(["sudo owlbox-install"])
    story.append(note_box(
        "Wichtig: nicht cd owlbox && sudo ./scripts/install.sh probieren, wenn schon einmal "
        "ein Repo-Ordner ausgecheckt wurde (z.B. weil man gerade schon darin steht) - cd owlbox "
        "von innerhalb eines bereits ausgecheckten Repos landet nicht im Repo-Root, sondern eine "
        "Ebene zu tief im gleichnamigen Python-Paket-Unterordner, und ./scripts/install.sh "
        "meldet dann nur „command not found“, ohne dass irgendetwas vom Skript tatsächlich "
        "läuft - an echter Hardware genau so aufgetreten. owlbox-install funktioniert dagegen "
        "unabhängig vom aktuellen Verzeichnis."
    ))
    p("Jetzt ist die Hardware aktiv, deshalb erledigt das Skript in diesem Durchlauf "
      "zusätzlich:")
    bullets([
        "Den Kiosk-Autostart vorbereiten: ein eigener systemd-Dienst "
        "(" + mono("owlbox-kiosk.service") + "), der X direkt startet (kein Desktop, kein "
        "Login-Bildschirm) und darin Chromium im Vollbild - noch nicht aktiviert, siehe "
        f"nächster Schritt ({n}.5.4)",
        "Den systemd-Dienst " + mono("owlbox.service") + " installieren - ebenfalls noch "
        "nicht aktiviert oder gestartet",
    ])
    p(
        "Soundkarte und Mixer trägt das Skript nicht in config.yaml ein. owlbox-stage sound zeigt "
        "sie an (aplay -l, amixer); config.yaml danach ggf. von Hand anpassen."
    )
    p(
        "Ist alles fertig, meldet das Skript das explizit. Bleibt danach noch eine Meldung zu "
        "einem weiteren nötigen Neustart übrig, das Skript einfach ein drittes Mal laufen "
        "lassen - es ist beliebig oft gefahrlos wiederholbar und bricht nichts, wenn ein "
        "Schritt schon erledigt ist."
    )
    story.append(note_box(
        "Abweichende Hardware (anderes HiFiBerry-Modell, anderes Display, kein Display)? Dann "
        "bitte OwlBox-Verkabelung.pdf zurate ziehen - dort steht jeder Schritt, den das Skript "
        "für die Standardhardware automatisch erledigt, einzeln zum manuellen Nachvollziehen "
        "und Anpassen."
    ))

    h3(f"{n}.5.4 Autostart aktivieren")
    p(
        "Bewusst getrennt vom Installationsskript: " + mono("owlbox.service") + " und " +
        mono("owlbox-kiosk.service") + " werden erst durch das separate, geführte Werkzeug " +
        mono("owlbox-stage") + " dauerhaft aktiviert (siehe OwlBox-Verkabelung.pdf, Kapitel "
        "„Gestaffelte Einrichtung“) - so startet nach der Installation nichts von "
        "selbst, bevor nicht mindestens einmal bestätigt wurde, dass die Hardware tatsächlich "
        "sauber läuft. Bei bereits vollständig verkabelter Standardhardware genügt es, alle "
        "vier Stufen direkt nacheinander durchzugehen (jede davon fragt nur kurz nach "
        "Bestätigung per Tastendruck, keine weitere Verkabelung nötig):"
    )
    code([
        "sudo owlbox-stage sound",
        "sudo owlbox-stage display",
        "sudo owlbox-stage rfid",
        "sudo owlbox-stage controls",
    ])
    story.append(note_box(
        "Wird dieser Schritt übersprungen, läuft OwlBox zwar sofort nach der Installation, "
        "aber der Kiosk-Bildschirm bleibt nach dem nächsten Neustart schwarz (weder " +
        mono("owlbox.service") + " noch " + mono("owlbox-kiosk.service") + " sind dann "
        "dauerhaft aktiviert). Direkt nachholen ohne die geführten Testschritte: " +
        mono("sudo systemctl enable --now owlbox.service owlbox-kiosk.service") + "."
    ))
    story.append(note_box(
        "Mit " + mono("sudo systemctl status owlbox") + " lässt sich jederzeit prüfen, ob der "
        "Dienst sauber läuft; " + mono("sudo journalctl -u owlbox -f") + " zeigt die Logs live "
        "an, falls etwas nicht wie erwartet aussieht."
    ))

    # -- X.6 Browser-Einrichtung -----------------------------------------------
    h2(f"{n}.6 Erste Einrichtung im Browser")
    step(1, "IP-Adresse ermitteln",
         "Direkt am Pi: " + mono("hostname -I") + f". Oder am Router nachsehen. Oder den "
         "Hostnamen bzw. die IP-Adresse aus Abschnitt „IP-Adresse des Pi herausfinden“ in "
         f"{n}.3 verwenden.")
    step(2, "Verwaltung öffnen",
         "Mit einem beliebigen Gerät im selben Netzwerk (Handy reicht) im Browser " +
         mono("http://&lt;pi-ip-oder-hostname&gt;:5000/admin") + " aufrufen. Genau so in die "
         "Adresszeile tippen (nicht ins Google-Suchfeld), mit " + mono("http://") + " vorne und "
         + mono(":5000/admin") + " hinten, z. B. " + mono("http://192.168.178.45:5000/admin") +
         " oder " + mono("http://owlbox.local:5000/admin") + ". Android-Handys kennen "
         ".local-Namen oft nicht – dort die IP-Adresse nehmen.")
    step(3, "Setup-Assistent durchlaufen",
         "Beim allerersten Aufruf fragt OwlBox nach Benutzername und Passwort für die "
         "Verwaltung - das gilt ab jetzt für jeden Zugriff.")
    story.append(browser_mockup(
        "http://owlbox.local:5000/admin",
        "OwlBox einrichten",
        ["Benutzername", "Passwort", "Passwort bestätigen"],
        "Konto anlegen",
    ))
    story.append(note_box(
        "Kein WLAN in Reichweite bzw. die Verbindung klappt nicht? Der Pi spannt nach kurzer "
        "Zeit automatisch einen eigenen Notfall-Hotspot auf (Standard-SSID „OwlBox-Setup“), "
        "über den die Verwaltung ebenfalls erreichbar ist - siehe "
        "OwlBox-Bedienungsanleitung.pdf, Kapitel 10.5."
    ))

    # -- X.7 Erste Geschichte -----------------------------------------------------
    h2(f"{n}.7 Erste Geschichte anlegen und Chip zuweisen")
    p(
        "Unter „Hinzufügen“ Titel vergeben und Audiodateien bzw. einen Ordner hochladen, dann "
        "in der „Bibliothek“ bei dieser Geschichte auf „Chip zuweisen“ klicken und einen "
        "RFID-Chip an den Leser halten. Chip auf die Box legen - die Wiedergabe startet "
        "automatisch."
    )
    story.append(note_box(
        "Diese sechs Schritte im Detail (mit Screenshots der Bedienelemente) stehen in "
        "OwlBox-Schnellstart.pdf."
    ))

    # -- X.8 Fertig ----------------------------------------------------------------
    h2(f"{n}.8 Fertig - wie geht es weiter?")
    bullets([
        "<b>OwlBox-Schnellstart.pdf</b> - die ersten Schritte im Alltag, kompakt auf drei "
        "Seiten.",
        "<b>OwlBox-Bedienungsanleitung.pdf</b> - jede Seite der Verwaltung und jeder "
        "physische Taster einzeln erklärt, inkl. der Design-Themes und aller "
        "Funktions-Chip-Aktionen.",
        "<b>OwlBox-Verkabelung.pdf</b> - vollständige Hardware-Referenz für spätere "
        "Änderungen oder Fehlersuche an der Verkabelung.",
    ])
    p(
        "Alle drei PDFs stehen außerdem jederzeit direkt in der Verwaltung unter Info → "
        "Dokumentation zum Download bereit."
    )


# ============================================================ 2. Windows
install_section(
    2, "Windows",
    imager_steps=[
        ("Herunterladen", "Im Browser " + mono("raspberrypi.com/software") + " öffnen und auf "
         "„Download for Windows“ klicken."),
        ("Installieren", "Die heruntergeladene .exe-Datei ausführen. Warnt Windows SmartScreen "
         "vor einer unbekannten App: auf „Weitere Informationen“ und dann „Trotzdem "
         "ausführen“ klicken. Im Installationsassistenten „Install“ und am Ende „Finish“ "
         "klicken."),
        ("Starten", "Raspberry Pi Imager über das Startmenü öffnen."),
    ],
    terminal_name="die Eingabeaufforderung (cmd) - seit Windows 10 Version 1809 mit eingebautem "
                   "SSH-Client; alternativ PowerShell oder die neuere Windows-Terminal-App "
                   "(Windows 11 vorinstalliert, für Windows 10 kostenlos im Microsoft Store); "
                   "PuTTY ist bei älteren Windows-Versionen eine Alternative",
    terminal_open="die Eingabeaufforderung (Startmenü öffnen, „cmd“ eingeben, Enter - "
                   "alternativ PowerShell oder Windows Terminal)",
    eject_hint="im Explorer per Rechtsklick auf das Laufwerk → „Auswerfen“",
    app_name="Eingabeaufforderung",
    os_key="windows",
)

# ============================================================ 3. macOS
install_section(
    3, "macOS",
    imager_steps=[
        ("Herunterladen", "Im Browser " + mono("raspberrypi.com/software") + " öffnen und auf "
         "„Download for macOS“ klicken."),
        ("Installieren", "Die heruntergeladene .dmg-Datei per Doppelklick öffnen. Im sich "
         "öffnenden Fenster „Raspberry Pi Imager“ auf den Ordner „Applications“ ziehen, "
         "anschließend das dmg-Laufwerk im Finder auswerfen."),
        ("Starten", "Raspberry Pi Imager aus dem Programme-Ordner bzw. über Launchpad oder "
         "Spotlight (⌘+Leertaste, „Raspberry Pi Imager“ eingeben) öffnen. Meldet macOS, die "
         "App stamme von einem „nicht verifizierten Entwickler“: bei gedrückter ctrl-Taste "
         "(bzw. Rechtsklick) auf die App klicken → „Öffnen“ wählen und bestätigen."),
    ],
    terminal_name="Terminal.app (unter Programme → Dienstprogramme, mit eingebautem SSH-Client)",
    terminal_open="Terminal.app (Programme → Dienstprogramme → Terminal, oder per Spotlight - "
                   "⌘+Leertaste, „Terminal“ eingeben)",
    eject_hint="im Finder auf das Auswurfsymbol neben der SD-Karte klicken",
    app_name="Terminal.app",
    os_key="macos",
)

# ============================================================ 4. Linux
install_section(
    4, "Linux",
    imager_steps=[
        ("Installieren (Debian/Ubuntu-basiert)", "Terminal öffnen und " +
         mono("sudo apt install rpi-imager") + " ausführen."),
        ("Alternative für andere Distributionen", "AppImage oder Flatpak von " +
         mono("raspberrypi.com/software") + " herunterladen, falls rpi-imager nicht im "
         "Paketmanager verfügbar ist oder eine neuere Version gewünscht wird."),
        ("Starten", "Über das Anwendungsmenü oder im Terminal mit " + mono("rpi-imager") + "."),
    ],
    terminal_name="ein beliebiges Terminalprogramm mit Bash (z.B. GNOME Terminal oder Konsole, "
                   "mit eingebautem SSH-Client)",
    terminal_open="ein Terminalprogramm (z.B. GNOME Terminal oder Konsole, über das "
                   "Anwendungsmenü) - darin läuft standardmäßig Bash",
    eject_hint="im Dateimanager auswerfen, oder im Terminal mit udisksctl unmount / eject",
    app_name="Bash",
    os_key="linux",
)

# ============================================================ 5. Fehlerbehebung
h1("5. Fehlerbehebung bei der Installation")
story.append(spec_table(
    [
        ["Problem", "Lösungsansatz"],
        ["SD-Karte wird vom Imager nicht erkannt", "Anderen Kartenleser/USB-Anschluss "
         "probieren; Karte in einem anderen Gerät auf Schreibschutz/Defekt prüfen."],
        ["„git: command not found“", "Prompt genau ansehen: Steht dort pi@owlbox (SSH-Sitzung "
         "auf dem Pi), fehlt git auf dem frischen Raspberry Pi OS Lite - beheben mit "
         "sudo apt update && sudo apt install -y git. Steht dort der eigene Rechnername (lokal "
         "im Terminal, macOS), stattdessen xcode-select --install ausführen und den Dialog "
         "bestätigen."],
        ["owlbox-install bricht ab mit „Failed building wheel for lgpio“ / „command 'swig' failed“, "
         "davor „debian trixie“ in den Paketquellen",
         "Falsches System: Trixie statt Bookworm. Mit grep VERSION_CODENAME /etc/os-release prüfen. "
         "SD-Karte neu beschreiben mit „Raspberry Pi OS (other)“ → „Raspberry Pi OS (Legacy, "
         "64-bit) Lite“ (Debian Bookworm), danach die SSH-Kennung auf dem Rechner löschen "
         "(ssh-keygen -R, siehe oben)."],
        ["SSH: „WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!“ / „Host key verification failed.“",
         "Neues System auf der SD-Karte oder neuer Pi, alte Kennung noch auf deinem Rechner. Auf "
         "deinem Rechner ssh-keygen -R &lt;IP-Adresse&gt; und ssh-keygen -R owlbox.local, dann neu "
         "verbinden und mit yes bestätigen (Kasten im Abschnitt „Erster Start“)."],
        ["SSH: „Connection closed by … port 22“ oder „Connection refused“",
         "Der Pi startet noch bzw. gerade neu (erster Start, nach sudo reboot). 1–2 Minuten "
         "warten und erneut verbinden. Bleibt es so: im Imager unter „Fernzugriff“ SSH aktiviert? Sonst SD-Karte neu "
         "beschreiben und dabei SSH einschalten."],
        ["SSH: „Permission denied, please try again.“",
         "Benutzername oder Passwort falsch. Benutzername ist der aus dem Imager (nicht "
         "unbedingt pi); beim Passwort erscheinen beim Tippen keine Zeichen. Tastaturlayout "
         "beachten (y/z vertauscht?)."],
        ["SSH: „Operation timed out“ / „Connection timed out“ / „No route to host“",
         "Falsche IP-Adresse oder Pi nicht im Netz. IP im Router prüfen, Rechner im selben "
         "WLAN/Netz wie der Pi?"],
        ["owlbox.local nicht erreichbar", "IP-Adresse stattdessen verwenden (Router-Oberfläche "
         "oder Bildschirm+Tastatur direkt am Pi mit hostname -I)."],
        ["SSH-Verbindung wird abgelehnt", "Prüfen, ob SSH beim Flashen (Schritt „Anpassungen "
         "vornehmen“ im jeweiligen Betriebssystem-Kapitel) wirklich aktiviert wurde; "
         "Benutzername/Passwort exakt wie beim Flashen vergeben verwenden."],
        ["apt update/full-upgrade bricht ab", "Netzwerkverbindung des Pi prüfen "
         "(WLAN-Zugangsdaten korrekt? Kabel eingesteckt?); erneut versuchen, manche "
         "Spiegelserver sind kurzzeitig überlastet."],
        ["scripts/install.sh bricht ab", "Fehlermeldung genau lesen - meist ein fehlendes "
         "Netzwerkpaket oder fehlende Root-Rechte (mit sudo ausführen). Skript ist mehrfach "
         "gefahrlos wiederholbar."],
        ["„sudo: ./scripts/install.sh: command not found“ beim erneuten Ausführen",
         "cd owlbox von innerhalb eines bereits ausgecheckten Repos landet nicht im Repo-Root, "
         "sondern eine Ebene zu tief im gleichnamigen Python-Paket-Unterordner "
         "owlbox/owlbox - an echter Hardware genau so aufgetreten. Ab dem ersten "
         "erfolgreichen Durchlauf stattdessen sudo owlbox-install verwenden (legt das Skript "
         "selbst unter /usr/local/bin an, funktioniert unabhängig vom aktuellen Verzeichnis)."],
        ["systemctl status owlbox zeigt „failed“", "sudo journalctl -u owlbox -n 50 für die "
         "letzten Log-Zeilen; sudo owlbox-install ein weiteres Mal ausführen - meist fehlt nur "
         "der zweite Durchlauf nach einem Neustart (Abschnitt „OwlBox-Software "
         "installieren“)."],
        ["Kein Ton", "aplay -l zeigt die HiFiBerry-Karte erst nach einem Neustart mit aktivem "
         "Overlay. Danach sudo owlbox-stage sound ausführen: es zeigt Karte und Mixer an; "
         "config.yaml trägt install.sh nicht selbst ein (ggf. von Hand anpassen). Zeigt "
         "aplay -l „no soundcards found“ dauerhaft: falsches Overlay für den Chip - der Amp2 "
         "braucht dtoverlay=hifiberry-dacplus (TAS5756M-Chip, auf einem Pi 5 stattdessen "
         "hifiberry-dacplus-std, noch nicht an echter Pi-5-Hardware verifiziert), nicht "
         "hifiberry-amp (das ist für den älteren Amp/Amp+ mit TAS5713); mit i2cdetect -y 1 "
         "prüfen, ob Adresse 0x4d (TAS5756M/Amp2) oder 0x1b (TAS5713/Amp) antwortet."],
        ["Eingestellte Lautstärke wird nie gespeichert, zeigt immer 0", "audio.mixer_card in "
         "config.yaml prüfen - muss zur tatsächlichen, mit aplay -l ermittelten Kartennummer "
         "passen (nicht nur audio.alsa_device). install.sh trägt die Audio-Werte nicht ein; von "
         "Hand anpassen (Karte und Mixer zeigt sudo owlbox-stage sound)."],
        ["Ton knackst/klingt fragmentiert (trotz sonst unauffälligem Signalweg)",
         "vc4-kms-v3d ohne ,noaudio registriert eine eigene, ungenutzte HDMI-Audio-ALSA-Karte, "
         "die mit dem I2S-Pfad des HiFiBerry kollidiert. grep -n dtoverlay=vc4-kms-v3d "
         "config.txt ausführen - MUSS genau eine Zeile zeigen, die mit ,noaudio endet. Zeigt es "
         "zwei Treffer (Bookworm-Images bringen oft schon eine eigene, unkommentierte Zeile "
         "ohne ,noaudio mit): sudo owlbox-install erneut ausführen (entfernt vorbestehende "
         "Duplikate automatisch, nicht cd owlbox && sudo ./scripts/install.sh - siehe Zeile "
         "„command not found“ oben) und neu starten. aplay -l sollte danach keine "
         "vc4hdmi-Karte mehr zeigen, siehe OwlBox-Verkabelung.pdf, Kapitel 3."],
        ["aplay -l zeigt zusätzlich „card N: Headphones [bcm2835 Headphones]“ (nur ältere Pi-Modelle, "
         "der Pi 5 hat keinen Kopfhörerausgang)",
         "Dieselbe Duplikat-Falle wie oben, nur für dtparam=audio=on statt dtoverlay=vc4-kms-v3d "
         "- grep -n dtparam=audio config.txt prüfen, sollte nur noch dtparam=audio=off zeigen. "
         "sudo owlbox-install erneut ausführen (entfernt vorbestehende dtparam=audio=on-Zeilen "
         "automatisch) und neu starten."],
        ["Display zeigt „This site can’t be reached – localhost refused to connect“",
         "Der Kiosk-Browser läuft, aber die OwlBox-Software nicht (er wartet beim Start bis zu 60 s "
         "auf sie und zeigt dann diese Seite). Deshalb ist auch die Verwaltung im Browser nicht "
         "erreichbar. Per SSH: sudo journalctl -u owlbox -b -n 60 zeigt den Grund. Steht dort "
         "„can not open gpiochip“: Software aktualisieren (sudo owlbox-install) – ältere Stände "
         "fanden den GPIO-Chip auf neueren Pi-5-Kerneln (gpiochip11 … 16) nicht. Danach "
         "sudo systemctl restart owlbox owlbox-kiosk."],
        ["Display bleibt schwarz", "dmesg | grep -i drm prüfen - „Cannot find any crtc or "
         "sizes“ bedeutet, dass in config.txt der displayspezifische Overlay fehlt oder falsch "
         "ist: neben dtoverlay=vc4-kms-v3d,noaudio wird zusätzlich "
         "dtoverlay=vc4-kms-dsi-waveshare-panel-v2,5_0_inch_a gebraucht (siehe "
         "OwlBox-Verkabelung.pdf, Kapitel 10, dort auch der Hinweis, dass der genaue Overlay-Name "
         "noch nicht an echter Hardware verifiziert ist); sudo owlbox-install noch einmal "
         "ausführen, falls das noch nicht eingetragen ist (Abschnitt "
         "„OwlBox-Software installieren“). Pi 5: Kabel an Buchse 1 (CAM/DISP 1), 22-polig auf "
         "15-polig richtig herum eingesteckt."],
        ["Display zeigt nur einen Textcursor/Login, kein Chromium",
         "sudo systemctl status owlbox-kiosk prüfen; journalctl -u owlbox-kiosk zeigt bei einem "
         "X-Absturz meist nur „status=1“ ohne echten Grund - die eigentliche Fehlermeldung steht "
         "in sudo tail /var/log/Xorg.0.log. Xwrapper.config wurde von scripts/install.sh unter "
         "/etc/X11/Xwrapper.config angelegt - prüfen, ob die Datei noch existiert."],
        ["Verwaltung im Browser nicht erreichbar", "IP-Adresse erneut prüfen; auf dem "
         "Kiosk-Display nachsehen, ob gerade der Notfall-Hotspot aktiv ist (Abschnitt „Erste "
         "Einrichtung im Browser“)."],
    ],
    col_widths=[55 * mm, 105 * mm],
))

# ---------------------------------------------------------------- build
doc = TocDocTemplate(
    OUT, pagesize=(PAGE_W, PAGE_H),
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=22 * mm, bottomMargin=20 * mm,
    title="OwlBox Installation", author="OwlBox",
)

on_cover = partial(
    cover_page,
    kicker="OWLBOX",
    title=["Installation"],
    subtitle=["Vom leeren Raspberry Pi bis zur fertig", "eingerichteten, laufenden OwlBox -",
              "für Windows, macOS und Linux."],
    meta_lines=["Komplette Installationsanleitung", "Danach: OwlBox-Schnellstart.pdf"],
)
on_page = partial(draw_header_footer, title=TITLE)

doc.multiBuild(story, onFirstPage=on_cover, onLaterPages=on_page)
print("wrote", OUT)
