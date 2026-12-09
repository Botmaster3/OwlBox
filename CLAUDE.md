# OwlBox – Arbeitsregeln für Claude

- Mit dem Nutzer auf Deutsch kommunizieren.
- **Bei allen Änderungen immer alle Agenten aus `.claude/agents/` laufen lassen**
  (aenderungs-waechter, assistent, automatisierer, code-reviewer, datenanalyst, debugger,
  doku-schreiber, hardware-spezialist, modell-waehler, pinnible-peter, rechercheur, test-writer, texter), bevor eine Änderung als
  fertig gilt. Jeder Agent prüft die Änderung aus seiner Sicht; was er findet, wird behoben oder
  dem Nutzer berichtet.
- Hardware (Steckerbelegung, Einbaurichtung, Spannungen) besonders streng: pinnible-peter und
  hardware-spezialist prüfen jede solche Änderung, bevor sie in Anleitung, Modell oder Druckdateien geht,
  und die Anleitung enthält immer eine Prüfung mit dem Multimeter vor dem ersten Einschalten.
- Neue Funktionen und Korrekturen immer auch in den Standardzweig `claude/owlbox-raspberry-pi-ja4klh`
  pushen (ausdrückliche, dauerhafte Erlaubnis des Nutzers): nach dem Push auf den Arbeitszweig per
  Vorspulen `git push origin HEAD:claude/owlbox-raspberry-pi-ja4klh` (nie force-push). Der Pi holt
  Updates mit `sudo owlbox-install` von diesem Zweig.
