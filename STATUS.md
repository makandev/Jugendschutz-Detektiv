# STATUS — aktueller Stand

**Datum:** 2026-08-10
**Aktueller Block:** Block 1 abgeschlossen → als Nächstes Block 2.

## Fertig
- [x] Block 0: Sieben-Dateien-Standard, `data/`, `classifier/`, `.gitignore`, `.env.example`.
- [x] `data/beispiele.json` übernommen (11 synthetische Testfälle).
- [x] Block 1: `Classifier`-Interface + `GeminiClassifier` + `DummyClassifier`.
- [x] R6 wörtlich im Gemini-Prompt.
- [x] Live-Modell-Abfrage (`ListModels`) + Auswahl (`--list-models`, `--pick`, `--model`).
- [x] CLI-Scanner `scan.py` mit Trefferquoten-Auswertung (inkl. Fehlalarm-/Übersehen-Zählung).
- [x] Testlauf im Dummy-Modus grün (ohne Key lauffähig).

## Offen
- [ ] Block 2: `data/gefahrenmuster.json` befüllen + Abgleich für `neuartigkeit`.
- [ ] Echter Gemini-Lauf durch den Entwickler mit eigenem Key (`GEMINI_API_KEY` setzen).

## So startet man den Scanner
```bash
# Ohne Key (Dummy, sofort lauffähig):
python3 scan.py --dummy

# Mit Gemini (Key in .env oder Umgebung):
python3 scan.py                    # Standardmodell gemini-2.0-flash
python3 scan.py --list-models      # live verfügbare Modelle anzeigen
python3 scan.py --pick             # Modell interaktiv auswählen
python3 scan.py --model gemini-1.5-flash
```
