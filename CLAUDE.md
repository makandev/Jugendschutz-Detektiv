# CLAUDE.md — Leitfaden für Claude Code in diesem Repo

## Was das ist
**SCHUTZRADAR / Jugendschutz-Detektiv** — ein Triage-Werkzeug, das gefährliche
Nachmach-Trends (harmlos wirkende „Life-Hacks“/Challenges mit echter körperlicher Gefahr)
erkennt und für menschliche Prüfer:innen priorisiert. **Zuarbeit**, kein Ersatz für offizielle
Stellen (v. a. jugendschutz.net).

## Boot-Verhalten (bei jedem Start)
1. Alle `.md`-Dateien lesen (`CLAUDE.md`, `PLAN.md`, `STATUS.md`, `DECISIONS.md`,
   `WARNINGS.md`, `BRAIN.md`, `ASSUMPTIONS.md`).
2. `PLAN.md` + `STATUS.md` auswerten, offenen Block benennen.
3. Kurze Lagemeldung + Feedback.
4. **Auf „go“ warten**, bevor gebaut wird.

## Rote Linien
Siehe `WARNINGS.md` (R1–R6). **R6** (keine Reproduktion gefährlicher Anleitungen) ist zentral
und steht wörtlich im Klassifikator-Prompt. Nicht verhandelbar.

## Arbeitsweise
- **Deutsch** als Arbeitssprache.
- Max. eine Rückfrage pro Schritt (außer bei rechtlich/destruktiv heiklen Punkten → lieber
  einmal mehr fragen).
- Commits erst nach grünem Testlauf.
- Bei Unsicherheit über Zulässigkeit einer Quelle/Ausgabe: **stoppen und nachfragen.**

## Projektstruktur
```
scan.py                    CLI-Scanner (Einstieg)
classifier/
  base.py                  Classifier-Interface + Einstufung-Schema (Abschnitt 6)
  prompt.py                Klassifikator-Prompt inkl. R6 wörtlich
  gemini.py                GeminiClassifier + Live-Modell-Liste (ListModels)
  dummy.py                 DummyClassifier (regelbasiert, offline, ohne Key)
data/
  beispiele.json           synthetische Testfälle (id, text, erwartet, test_zweck)
  gefahrenmuster.json      Musterbibliothek (Block 2)
```

## Setup
```bash
pip install -r requirements.txt      # nur requests nötig (Dummy läuft ohne)
cp .env.example .env                 # GEMINI_API_KEY eintragen
python3 scan.py --dummy              # Offline-Demo
python3 scan.py                      # mit Gemini (Standard: gemini-2.0-flash)
```
