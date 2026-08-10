# DECISIONS — Entscheidungslog

Chronologisch. Jede bewusste Weichenstellung mit kurzer Begründung.

## 2026-08-10 — Start / Block 0 + 1

- **D1: Austauschbares Classifier-Interface (Weg C).** Statt fest auf LLM zu setzen, ein
  `Classifier`-Interface mit zwei Backends. Grund: Demo läuft sofort auch **ohne** API-Key
  (Dummy), und der LLM-Teil ist steckbar — passt zum „austauschbaren Classifier-Baustein“
  aus dem Brief.
- **D2: LLM-Anbieter = Google Gemini.** Grund: Entwickler hat einen Gemini-Free-Key.
  Standardmodell `gemini-2.0-flash`.
- **D3: Modell-Auswahl dynamisch/live.** Verfügbare Modelle werden zur Laufzeit über den
  offiziellen `ListModels`-Endpoint abgefragt (nur solche mit `generateContent`) und sind
  auswählbar. Grund: zeigt genau das, was der Key freischaltet; kein Nachpflegen von Listen.
- **D4: Gemini-Zugriff über REST (kein SDK).** Grund: volle Kontrolle über den exakten
  Request/Prompt (wichtig für R6), weniger Abhängigkeiten, stabiler gegen SDK-Änderungen.
- **D5: `responseMimeType: application/json` + `temperature: 0`.** Grund: erzwingt
  maschinenlesbare, reproduzierbare JSON-Ausgabe nach Abschnitt-6-Schema.
- **D6: Eigener Mini-`.env`-Loader.** Grund: keine zusätzliche Abhängigkeit nötig; der
  Dummy-Pfad läuft komplett ohne Drittpakete.

## Datenquellen (R2)
- Bisher **nur synthetische, erfundene Beispieltexte** (`data/beispiele.json`). Keine echten
  Quellen angebunden. Block 5 (echte Quellen) erst nach Blöcken 1–4.
