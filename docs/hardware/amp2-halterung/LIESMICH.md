# Schlitten-Rahmen und Amp2-Stütze (aktuell)

Pi 5 (mit GeeekPi-Kühler und Alu-Platte), Nano HAT Hacker und der hochkant stehende Amp2
sitzen als eine Einheit auf einem **Schlitten**, der in den beiden T-Nuten am Gehäuseboden
läuft und von hinten eingeschoben wird (Rückplatte vorher abnehmen). Der Schlitten ist ein
offener **Rahmen** (zwei Längsholme über den Nuten, drei Querstege, 5,5 mm stark). Holme und Füße
reichen über die ganze Nut von der Rückwand bis zur Frontplatte (119,4 mm), die früheren
Abstandshalter sind angeformt – ein Bauteil, der Schlitten steht ohne Zusatzteile fest.
Pi und Amp2 sitzen 21 mm links der ursprünglichen Lage, weg vom Display: vor dem 40-pol.
DuPont-Stecker am Amp2 sind so ca. 26–28 mm Platz bis zur Display-Rückseite (bei der Anprobe nachmessen), und die Netzteilbuchse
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
| `dupont-klammer.stl` | Klammer für 4 × DuPont 1×10 als Ersatz für ein 2×20-Gehäuse (Stecker X1). Aufrecht drucken. Pin-1-Ecke ist abgeschrägt und mit „1“ beschriftet, Leisten A–D außen beschriftet, Auflagerand unten (Leisten von oben einschieben); Spiel über `spiel` in `dupont-klammer.scad` |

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
  **2. Anprobe (09.12.2026):** Zwischen Stütze und Amp2-Rückseite war ca. 2 mm Luft. Die Stütze steht
  deshalb 2 mm weiter Richtung Display (`stuetze_korr = 2`); ihre M3-Löcher bleiben über den Löchern des
  schon gedruckten Schlittens, der Fuß ist 2 mm länger. **Nur die Stütze neu drucken, der Schlitten
  passt weiter.**
- **Wannenstecker WSC40** (40-pol., 90°, RM 2,54) **oben** auf dem Nano HAT Hacker (Seite weg vom Pi),
  im äußeren Lochfeld, Steckseite nach außen zum Amp2. Der Stecker-Körper liegt oben, nur seine Beinchen gehen durch und werden
  auf der Pi-Seite verlötet. **Den Stecker-Körper nie unten (Pi-Seite) einsetzen:** Der Nano HAT Hacker verbindet seine beiden Lochfelder 1:1, so eingelötet kommen die
  beiden Stiftreihen am Amp2 vertauscht an (Amp2-Pin 2 mit 5 V landet auf Pi-Pin 1 = 3,3 V). Genau das
  hat einen Pi 5 zerstört. Kodiernut und Dreieck auf der Wanne taugen nicht zur Orientierung, nur die
  Messung unten. Die 2×20-Buchse des Amp2 steckt bis zum Boden in der Wanne, mittig (sie hat in der Wanne
  seitlich Spiel, Spalte 1 auf Spalte 1). Maße der Wanne im Modell angenommen (8,9 hoch, 9,0 tief,
  Steckweg 6,5), bitte nachmessen. Durch die Lage oben steht der Amp2 9,7 mm höher als früher
  gezeichnet (`wanne_oben = true` in `schlitten.scad` und `aufbau-modell.scad`, `H = 9.7` in `adern.py` – alle drei gemeinsam ändern), Stütze und Adern sind darauf ausgelegt.
  Die unteren Amp2-Löcher liegen vor der Wanne und bleiben frei.
- 2 × M2,5 × 6 Zylinderkopf (normale Maschinenschrauben) für den Amp2, nur in die **oberen** Löcher. Die Pfosten stehen neben der
  Wanne, der Querriegel oben hat Kernlöcher (2,2 mm), die Schrauben schneiden ihr Gewinde beim ersten Eindrehen selbst – langsam
  eindrehen, nicht überdrehen. **Vorher anprobieren:** Amp2 bis zum Boden und mittig in den
  Wannenstecker stecken, Stütze mit den M3-Schrauben handfest anschrauben. Die Amp2-Rückseite muss an
  den Pfosten anliegen, ohne gedrückt oder gezogen zu werden (höchstens ca. 0,5 mm Luft); sonst
  `stuetze_korr` anpassen (+ = Richtung Display) und die Stütze neu drucken. Beim Eindrehen der M2,5
  darf sich der Amp2 nicht in der Wanne bewegen. Danach die Pflicht-Prüfung ab Schritt 2 wiederholen
  (der Amp2 wurde neu gesteckt). Außerdem prüfen,
  ob seine Löcher über den Bohrungen stehen; weicht die Höhe ab, `amp_hoehe_korr` in der `.scad`
  anpassen (+ = höher) und die Stütze neu drucken. Alternativen über `befestigung`:
  `"einschmelz"` (Einschmelzmuttern M2,5, Bohrung 3,6 mm, dann M2,5 × 5) oder `"langloch"`
  (Langlöcher ±1,5 mm für selbstschneidende Schrauben).

**Passung der Füße:** Hals 5,6 mm im 6-mm-Schlitz, Kopf unter den Lippen mit 45°-Schräge.
Klemmt es, `hals_b` / Kopfmaße in der `.scad` um 0,1–0,2 mm verkleinern.

**Lage in Längsrichtung:** Die Nuten sind innen 120 mm lang (Rückwand bis Frontplatte). Holme und
Füße des Schlittens laufen über diese ganze Länge (je 0,3 mm Luft), die Querstege mit dem Pi sitzen
5 mm vor der Rückwand. Für eine andere Lage `abstand_hinten` in der `.scad` ändern.

![GPIO-Ecke: Wannenstecker oben auf dem Nano HAT Hacker](modell-adapter-wanne.png)

## Pflicht vor dem ersten Einschalten

Mach diese Prüfung jedes Mal, wenn du Wannenstecker, Nano HAT Hacker, Amp2 oder DuPont-Stecker neu
lötest oder steckst. **Der Pi bleibt bis einschließlich Schritt 5 abgezogen.** Der Amp2 versorgt den Pi über Pin 2/4 – ein vertauschter
oder versetzter Kontakt legt 5 V auf Pins, die nur 3,3 V vertragen. So ist schon ein Pi 5 kaputtgegangen.

**Vorbereitung**
- Multimeter: rote Messleitung in die Buchse „VΩ“, nie in „A“ oder „mA“. Durchgang (Lautsprechersymbol)
  vorher testen: Spitzen zusammenhalten, es muss piepen. Für Spannungen „V⎓“, Bereich 20 V oder Auto.
- Ein kurzes Zirpen, das sofort aufhört, kommt von Kondensatoren und ist in Ordnung. Nur ein Dauerton
  ist Durchgang. Im Zweifel auf Ohm umschalten: Ein echter Durchgang zeigt wenige Ohm, und der Wert bleibt stabil.
- Netzteil mindestens 1 Minute abgezogen, Lautsprecher bis einschließlich Schritt 5 abgeklemmt.
- Begriffe: **Buchse** = die gerade 2×20-Buchse unter dem Nano HAT Hacker (steckt später auf dem Pi).
  **Wanne** = der Winkel-Wannenstecker WSC40 oben. **Hohlbuchse** = Strombuchse am Amp2.
- In der Buchse misst es sich am besten mit einem eingesteckten Stück Stiftleiste oder einem DuPont-Stift.

**0. Pin 1 markieren.** Nano HAT Hacker ohne Strom kurz auf den Pi stecken. Pin 1 des Pi ist die Ecke
am Ende **weg von USB/LAN**, in der Reihe **zur Pi-Mitte** (die Reihe am Platinenrand hat die geraden
Pins; auf der Unterseite des Pi hat Pin 1 das eckige Lötauge). Die Ecke der Buchse über Pin 1 mit einem Stift markieren,
wieder abziehen. Damit gilt für die Buchse: Pin 1/2 am Ende zur Rückwand, **gerade Reihe zur Wanne hin**,
ungerade Reihe zur Pi-Mitte. Am Amp2 (von der Display-Seite auf die Stifte gesehen): ungerade oben, gerade
unten, Pin 1/2 rechts. Ab hier nur nach dieser Markierung zählen, nicht nach Grafiken.

**1. Lötbrücken, noch ohne Amp2.** Nano HAT Hacker mit Buchse und Wannenstecker, Amp2 nicht eingesteckt.
Jeden Kontakt der Buchse gegen seine Nachbarn messen (links, rechts, gegenüber): **nichts darf piepen.**
Dazu alle Lötstellen mit der Lupe ansehen.

**2. Durchgang mit Amp2, ohne Strom.** Amp2 bis zum Boden in die Wanne, mittig (Spalte 1 auf Spalte 1,
die Buchse hat in der Wanne seitlich Spiel). Von der Buchse unten (Pi-Seite) zu den Stiften vorn am Amp2:
- muss piepen: **1→1, 3→3, 12→12, 35→35, 40→40** (diese zeigen Vertauschen und Versatz sicher an),
  außerdem 2→2 und 6→6
- darf nicht piepen: **1→2, 2→1, 3→4** (Reihen vertauscht), **1→3, 3→5, 40→38** (um eine Spalte versetzt)
- Gegenprobe über die Masse: Buchse 6 piept mit Amp2 9, 14 und 39; Buchse 5 und Buchse 7 piepen
  **nicht** mit Amp2 6 oder 9. Sonst ist etwas vertauscht – nicht weitermachen.
- an der Buchse **kein** Dauerton zwischen 1–2, 1–6, 2–6, 4–6. **2–4 muss piepen** (beide führen 5 V
  über den Amp2). 1–17 darf piepen oder nicht – beides ist in Ordnung.

**3. Netzteilkabel: Polarität.** Der Winkelstecker bleibt **vom Amp2 getrennt**. Netzteil an die
Einbaubuchse der Rückwand anschließen und in die Steckdose stecken. Rote Messspitze in den Innenkontakt des Winkelsteckers (das Loch in der Mitte, notfalls mit
einer dünnen Nadel an der Spitze), schwarze an die äußere Hülse: etwa **18 V (17–19 V) ohne Minuszeichen**.
Zeigt das Multimeter ein Minuszeichen vor der Zahl, sind die Adern vertauscht – dann nicht weitermachen.
Netzteil ab.

**4. Spannung ohne Pi.** Winkelstecker jetzt an die Hohlbuchse des Amp2. Der Pi bleibt abgezogen.
Netzteil an (dein Netzteil: 18 V / 3,33 A; für 4-Ω-Lautsprecher 12–18 V, nie über 24 V).
Schwarze Messspitze an Pin 6 der Buchse.
- Pin 2 und Pin 4: etwa 5 V (4,9–5,3 V). **Kontrolle:** Die 5 V müssen an den beiden Kontakten am
  Ende zur Rückwand liegen, in der Reihe zur Wanne. Liegen sie an einem anderen Paar, hast du falsch gezählt:
  Netzteil ab und mit Schritt 0 neu anfangen.
- an keinem anderen Kontakt 5 V, alle übrigen höchstens 3,6 V
- die Werte an Pin 1 und Pin 17 notieren. 0 V oder etwa 3,3 V sind beide in Ordnung (ohne Pi kommen die 3,3 V nur, wenn der Amp2 sie selbst erzeugt). Dann Netzteil ab.

**5. DuPont-Stecker, erst ohne Strom.** Die Geräte (RC522, Display, Encoder, Taster) noch nicht anschließen.
**Zuerst markieren – X1 hat keine Kodierung:** Pin-1-Ecke am DuPont-Gehäuse und neben Stift 1 am Amp2 mit
derselben Farbe markieren und nur so aufstecken. Um 180° verdreht landet Pin n auf Pin 41−n: Die Ader von
Pin 39 bekäme 5 V (über den Encoder auf GPIO-Leitungen), die RC522-RST-Ader von Pin 37 läge auf Pin 4 (5 V am RC522).
Stecker so aufstecken, dass er alle 40 Stifte deckt, an beiden Enden bündig, Pin 1 an Pin 1. Jede Ader am
freien Ende gegen ihren Kontakt an der Buchse unten messen (Belegung laut Lötplan): RC522 3,3 V → 1,
Display 5 V → 4 und Display GND → 20 (falls vorhanden), RC522 GND → 25, Taster GND (beide) → 30, Lautstärke-Encoder GND → 39,
Helligkeits-Encoder GND → 34, beide KY-040 „+“ → 17. Jede GND-Ader piept zusätzlich mit Pin 6. Die
RC522-3,3-V-Ader darf nicht mit Pin 2/4 piepen.
Dann Netzteil an, Geräte weiterhin ab: Display-5-V-Ader (falls vorhanden) etwa 5 V; RC522-3,3-V-Ader höchstens der Wert von
Pin 1 aus Schritt 4, KY-040-„+“ höchstens der Wert von Pin 17 aus Schritt 4 – beide **nie über 3,6 V**. Netzteil ab, erst jetzt die Geräte anschließen.

**Nach jedem späteren Neu-Aufstecken von X1** (ohne Strom; bei X1 aus vier 1×10-Leisten nur, wenn beide
Lackstriche durchgehend sind und keine Leiste herausgenommen wurde, sonst die Kennadern oben): Die RC522-GND-Ader (Pin 25) piept mit Masse
(Pin 6 der Buchse, oder bei eingebautem Pi das Blech einer USB-Buchse). Piept sie nicht, steckt X1 verdreht
oder versetzt.

**X1 aus 4 × DuPont 1×10 statt eines 2×20-Gehäuses** (mit `dupont-klammer.stl`): Einzelne Leisten
lassen sich vertauschen und einzeln umdrehen – bei Leiste B kämen dann 5 V auf Signalleitungen oder das
Display würde verpolt. Deshalb:
- Leisten kennzeichnen (Buchstabe + Farbpunkt am Ende mit der niedrigsten Pinnummer): **A** gelb =
  ungerade 1–19, **B rot** = gerade 2–20 (5 V/GND Display), **C** blau = ungerade 21–39, **D** grün =
  gerade 22–40. Die Klammer trägt dieselben Buchstaben außen an den passenden Plätzen, A an der Ecke „1“.
- Lage der Klammer am Amp2 (von der Display-Seite auf die Stifte gesehen): Seite mit „1“, **A** und **C**
  = ungerade Reihe = **oben**; Seite mit **B** und **D** = gerade Reihe = unten; Ecke „1“ **rechts** (zur
  Rückwand). Die abgeschrägte Ecke reicht nur über die obere Hälfte der Klammer – diese Hälfte zeigt zur
  Kabelseite, die gerade Kante sitzt am Amp2.
- Block ohne Kraft über alle 40 Stifte schieben, an beiden Enden bündig, Ecke „1“ an der Pin-1-Markierung.
- Vorher die freie Stiftlänge vorn am Amp2 messen (ab Platine bis zur Spitze): **mindestens 6 mm**, weil
  0,6 mm durch den Rand der Klammer abgehen. Ist sie kürzer, die Klammer nicht verwenden.
- **Kennadern messen** (ohne Strom, Pi ab, freies Aderende gegen die Buchse unten). Jede muss genau mit
  ihrem Pin piepen – damit sind Platz und Richtung jeder Leiste bewiesen:
  A: MOSI grün → **19**, B: Helligkeits-Encoder CLK gelb → **16**, C: RST violett → **37**,
  D: CS weiß → **24**.
- Versorgung gegenprüfen: RC522-3,3-V-Ader und Encoder-„+“ **kein** Durchgang mit 2/4 und mit 6;
  Display-GND-Ader (falls vorhanden) piept mit 6, **nicht** mit 2; Display-5-V-Ader piept mit 4,
  **nicht** mit 6.
- Kein Kleber nötig: Die Klammer hat unten (Amp2-Seite) einen 0,5-mm-Rand, die Leisten werden **von
  oben** eingeschoben und liegen darauf.
  - **Aufstecken:** mit dem Daumen gleichmäßig auf die Oberseiten **aller vier Gehäuse** drücken, bis der
    Rand der Klammer auf der Platine aufsitzt – nicht auf die Klammer drücken (sie rutscht sonst über die
    Gehäuse, die Kontakte stecken nur halb).
  - **Abziehen:** nur an der Klammer, nie an einzelnen Leisten oder Adern – dann kommt der Block als
    Ganzes mit.
- Nach der Prüfung mit Lackstift **zwei Striche** ziehen, beide bis auf die Klammer: einen
  **Längsstrich** über die ganze Länge genau auf der Fuge zwischen den beiden Reihen (über A/B und C/D)
  und einen **Querstrich** über die Mittelfuge (zwischen Pin 19/20 und 21/22). Nur diese Form bricht bei
  jeder Vertauschung, auch bei A↔B.
- Vor jedem Einschalten bei geöffnetem Gehäuse hinsehen: Ist ein Strich unterbrochen oder versetzt, wurde
  eine Leiste bewegt – dann **nicht einschalten** und die Kennadern neu messen.
- **Ist eine Leiste herausgefallen oder herausgenommen worden, gelten die Striche als ungültig, auch wenn
  sie danach wieder passen** – immer die Kennadern messen und die Striche neu ziehen.
- Kennadern messen, wenn die Geräte schon angeschlossen sind: am Bauteil statt am freien Aderende – MOSI
  am RC522 gegen Buchse 19, SDA/CS am RC522 gegen 24, RST am RC522 gegen 37, CLK am Helligkeits-Encoder
  gegen 16. Die Buchse ist nur ohne Pi zugänglich: Netzteil ab, Pi abnehmen, messen, erst danach wieder
  aufstecken.

**6. Pi aufstecken, noch ohne Strom.** Netzteil ab. Nano HAT Hacker auf den Pi stecken und die vier
Schrauben mit den Muttern einsetzen (Muttern nur handfest, die gedruckten Abstandshalter nicht quetschen).
- Seitlich auf die Buchse schauen: keine Stiftreihe des Pi steht frei heraus, an beiden Enden bündig.
- Die Lötstellen an Pin 1/2 und 39/40 flach halten: Schraube und Mutter sitzen dort nur gut 1 mm daneben.
  Schraube/Mutter gegen Buchse 1, 2 und 40: **kein Durchgang**. Piept die Schraube mit Pin 6, liegt das Loch auf Masse – das ist in Ordnung, dann zählen nur 1, 2 und 40.
- Durchgang (die Stifte am Amp2 sind jetzt von X1 verdeckt, deshalb über die Adern): eine GND-Ader von X1
  (z. B. RC522-GND) gegen das Blech einer USB-Buchse des Pi piept; die orange 3,3-V-Ader dagegen gibt keinen
  Dauerton.

**7. Nie gleichzeitig** USB-C am Pi und Netzteil am Amp2. Erst jetzt das Netzteil anstecken.

**Nach dem ersten Start**
- Grüne LED blinkt, das Bild kommt. An der Leiste: Pin 1 etwa 3,3 V, Pin 2/4 etwa 5 V.
- `aplay -l` zeigt die HiFiBerry-Karte. `sudo i2cdetect -y 1` zeigt bei 0x4d **`UU`** (Treiber aktiv, richtig).
  Steht dort `4d`, antwortet der Chip, aber der Treiber ist nicht geladen (in `/boot/firmware/config.txt` die Zeile `dtoverlay=hifiberry-dacplus-std` prüfen); `--` heißt:
  der Amp2 antwortet nicht.
- Lasttest: Musik laut, Display hell, Lüfter läuft; dabei `watch -n1 vcgencmd get_throttled` – muss `0x0`
  bleiben. Ein anderer Wert heißt Unterspannung: Amp2-5-V-Ausgang reicht nicht, melden.
- Der Hinweis beim Booten, dass USB auf 600 mA begrenzt ist, ist bei Versorgung über Pin 2/4 normal.
  `usb_max_current_enable` nicht setzen.

Einbau: Schlitten mit Pi und Amp2 von hinten bis an die Frontplatte schieben, dann die Rückwand
anschrauben. Die Rückwand hält den Schlitten.

![Schlitten in der Nut](schlitten-abstandshalter.png)

![Einbaulage im Gehäuse](gehaeuse-einbau.png)

![Kabelwege](gehaeuse-kabelwege.png)

**Einbaulage (aus der Einbauprüfung `gehaeuse-einbau.scad`):** Pi längs, GPIO-Kante nach
rechts (Display-Seite), 21 mm nach links versetzt, USB/LAN nach vorne; Amp2 hochkant hinten rechts, Bauteilseite zum
Display. Netzteil über die Einbaubuchse in der Rückwand und den Winkelstecker auf der
Hohlbuchse des Amp2. Die Rückwand (aus `owlbox_bambustudio2.3mf`) sitzt mit der Buchse **unten**
(von hinten gesehen links, von vorn rechts unten); das Kabel läuft rechts neben dem Amp2 hoch zum
Winkelstecker, dessen Abgang zur Display-Seite zeigt.

---

# Ältere Variante: freistehende Halterung (überholt)

> **Nicht mehr verwenden.** Für den Anschluss gilt nur noch der Abschnitt „Pflicht vor dem ersten
> Einschalten“ oben; die Prüfung weiter unten (nur Pin 2 und 6) schützt nicht vor vertauschten Reihen.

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
