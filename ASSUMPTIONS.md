# ASSUMPTIONS — bestätigte Annahmen

- **Sprache:** Python 3.11+.
- **Klassifikation:** austauschbarer `Classifier`-Baustein. Zwei Backends:
  - `GeminiClassifier` — echter Mechanismus-Classifier über Google Gemini (LLM-API).
  - `DummyClassifier` — regel-/keywordbasiert, offline, damit die Demo **ohne Key** läuft.
- **Standardmodell:** `gemini-2.0-flash` (Free-Tier). Andere Gemini-Modelle werden **live**
  von Google abgefragt (`ListModels`) und sind auswählbar — nichts hartkodiert.
- **CLI zuerst, UI später.**
- **Speicherung:** lokale JSON-Dateien.
- **API-Key:** aus `.env` / Umgebungsvariable `GEMINI_API_KEY`, niemals im Repo.

Bestätigt vom Entwickler am 2026-08-10.
Anderer Stack nur mit Begründung in `DECISIONS.md`.
