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

## 2026-08-10 — Automatische Suche (vorgezogener Teil von Block 5)

- **D7: Automatische Suche NUR über zulässige Quellen (R2).** X, Facebook, TikTok, Instagram
  werden **nicht** angezapft — dort gibt es keinen ToS-konformen freien Sucheinstieg, und
  aktives Absuchen „dunkler Ecken“ verletzt zusätzlich R3. Umgesetzt wird ein steckbares
  `Quelle`-Interface (`sammler/`), erste Quelle **YouTube Data API v3** (offiziell, eigener
  Key, `safeSearch=strict`, nur öffentliche Metadaten, keine Medien/Kommentare).
- **D8: Netzwerk-Befund der Ausführungsumgebung.** Die Policy erlaubt `googleapis.com`,
  blockt aber `mastodon.social` und `reddit.com` (403 CONNECT). Deshalb ist YouTube der
  hier technisch nutzbare, konforme Connector.
- **D9: YouTube braucht eigenen Key** (`YOUTUBE_API_KEY`). Der Gemini-Key gilt dafür nicht;
  YouTube Data API v3 muss im Google-Cloud-Projekt aktiviert werden.
- **D10: Live-Demo ohne eigenen Key** lief über eine allgemeine Web-Suche auf
  Awareness-/Warnungs-Ebene (Nachrichten über Trends), NICHT über Anleitungen (R6). Nur zur
  Veranschaulichung der Pipeline; kein dauerhafter Bestandteil des Scanners.

## Datenquellen (R2)
- Synthetische, erfundene Beispieltexte (`data/beispiele.json`) für den Benchmark.
- Zulässige automatische Suche: YouTube Data API v3 (mit eigenem Key).
- Manuell/über Connector gesammelte Feeds via `--input` (Fundort wird für die menschliche
  Prüfung mitgeführt, R5).
