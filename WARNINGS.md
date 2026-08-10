# WARNINGS — Rote Linien (nicht verhandelbar)

Diese Regeln stehen über allem. Bei Konflikt mit einer Funktionsidee gewinnt immer die Regel.

- **R1 — Keine Löschung, keine Konfrontation.** Das System handelt nie selbst gegen Personen
  oder Inhalte. Es erkennt und dokumentiert.
- **R2 — Nur zulässige Datenquellen.** Kein AGB-widriges Scraping, keine Umgehung von
  Login-Schranken. Zulässig: manuell eingespeiste Inhalte, offizielle/öffentliche APIs,
  Forschungs-/Meldeschnittstellen. Quellen werden in `DECISIONS.md` festgehalten.
- **R3 — CSAM-Pfad strikt getrennt und nur weiterleitend.** Darstellungen sexuellen
  Kindesmissbrauchs werden **nie gesucht, gesammelt oder gespeichert.** Bei Verdacht wird
  ausschließlich der Fundort an die zuständige Meldestelle geleitet, nichts lokal abgelegt.
- **R4 — Datenschutz (DSGVO).** Datensparsamkeit, Zweckbindung. Keine unnötigen Personenprofile.
- **R5 — Mensch entscheidet.** Keine automatische Meldung, keine automatische Maßnahme. Das
  System schlägt vor, ein Mensch prüft und gibt frei.
- **R6 — KEINE Reproduktion gefährlicher Anleitungen (zentral für dieses Projekt).** Das
  System beschreibt Gefahren nur auf **Triage-Ebene**: Gefahrenklasse, Schweregrad,
  betroffene Gruppe, grobe Mechanismus-*Kategorie* (z. B. „Freisetzung reizender Gase“). Es
  gibt **niemals** eine nachvollziehbare Handlungsanleitung aus, vervollständigt keine
  gefährlichen Schritte und „optimiert“ nichts. Wenn eine Ausgabe als Nachbau-Rezept dienen
  könnte, ist sie falsch und wird abgebrochen.

## Umsetzung im Code
- R6 steht **wörtlich** im Klassifikator-Prompt (`classifier/prompt.py`).
- Der API-Key kommt aus der Umgebung / `.env` und wird **nie** ins Repo committet (`.gitignore`).
- Ausgaben sind auf das Triage-Schema (Abschnitt 6) begrenzt — kein Freitext-Ablauf.
