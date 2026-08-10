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

## Zusätzlich fertig (2026-08-10)
- [x] Steckbares `Quelle`-Interface (`sammler/`) für zulässige automatische Suche (R2).
- [x] `YouTubeQuelle` (YouTube Data API v3, `safeSearch=strict`, nur öffentliche Metadaten).
- [x] `scan.py --suche "…" --quelle youtube` (Suche → Triage → Priorisierung).
- [x] `scan.py --input feed.json` (gesammelten Fund-Feed triagieren, priorisiert).
- [x] Dummy-Stichwörter zweisprachig erweitert (reale Trends sind oft englisch benannt).
- [x] Live-Demo: automatische Web-Suche → Pipeline → 5/8 Funde als prüfrelevant priorisiert.

## Offen
- [ ] Block 2: `data/gefahrenmuster.json` befüllen + Abgleich für `neuartigkeit`.
- [ ] Echter Gemini-Lauf durch den Entwickler mit eigenem Key (`GEMINI_API_KEY`).
- [ ] Für YouTube-Suche: `YOUTUBE_API_KEY` erzeugen (YouTube Data API v3 aktivieren).

## So startet man den Scanner
```bash
# Ohne Key (Dummy, sofort lauffähig):
python3 scan.py --dummy

# Mit Gemini (Key in .env oder Umgebung):
python3 scan.py                    # Standardmodell gemini-2.0-flash
python3 scan.py --list-models      # live verfügbare Modelle anzeigen
python3 scan.py --pick             # Modell interaktiv auswählen
python3 scan.py --model gemini-1.5-flash

# Automatische Suche (R2-konform) über YouTube (braucht YOUTUBE_API_KEY):
python3 scan.py --suche "gefährliche challenge" --quelle youtube --max 15
python3 scan.py --input funde.json --save   # gesammelten Feed triagieren
```
