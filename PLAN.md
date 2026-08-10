# PLAN — Blöcke (streng nacheinander)

Jeder Block hat einen Haltepunkt. Erst weiter, wenn der vorige grün ist.

- **Block 0 — Struktur.** ✅ Sieben-Dateien-Standard, `data/`, `classifier/`, Config-Dateien.
- **Block 1 — Mechanismus-Triage (Show-Kern).** ✅ Klassifikator nach Abschnitt 6, getestet an
  `data/beispiele.json`. Zwei Backends (Gemini + Dummy), CLI-Scanner mit Trefferquote.
- **Block 2 — Musterbibliothek.** `data/gefahrenmuster.json` + Abgleich, `neuartigkeit`-Erkennung
  (Wiederkehr trotz neuem Namen, z. B. b07 „Glut-Test“).
- **Block 3 — Meldedatensatz + Prüf-Freigabe.** Aus Einstufung wird nach menschlicher Freigabe
  ein Export (JSON, später PDF).
- **Block 4 — Trend-Dossier.** Häufungen über Zeit nach `muster_id` sichtbar machen.
- **Block 5 (später) — Zulässige Quellen anbinden.** Nur nach R2, erst planen wenn 1–4 stehen.

**Qualitäts-Check (quer):** gelabeltes Synthetik-Set → Fehlalarm-Rate (harmloses fälschlich
hochgestuft) und Übersehen-Rate messen. Ziel: Prüfer entlasten, nicht mit Fehlalarmen fluten.

## Nächster offener Block
→ **Block 2** (Musterbibliothek). Block 0 + 1 stehen.
