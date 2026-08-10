# BRAIN — Kernideen & Denkweise (das „Warum“)

Kurzgedächtnis für die Leitgedanken, damit spätere Erweiterungen nicht am Kern vorbeilaufen.

## Die drei scharfen Ideen
1. **Gefahren-Mechanismus statt Stichwort.** Nicht Challenge-Namen matchen, sondern den
   *physikalischen Grund* der Gefahr erkennen (Feuer, Verätzung, Gas, Strom, Sturz, Ersticken).
   → Fängt auch neue, unbenannte, harmlos formulierte Trends.
2. **Lebende Muster-Bibliothek gegen Mutation.** Gleicher Gefahrenkern, ständig neuer Name.
   Muster auf Mechanismus-Ebene erkennen die Wiederkehr (`data/gefahrenmuster.json`, Block 2).
3. **Priorisierung statt Vollständigkeit.** Sortiert für menschliche Prüfer:innen nach
   plausiblem Schweregrad — entlastet, entscheidet nicht.

## Warum Dummy + Gemini
Der **Dummy** ist bewusst „nur Keywords“ — also genau das, was wir eigentlich überwinden
wollen. Er dient als (a) Offline-Demo ohne Key und (b) Kontrast: Am Unterschied Dummy↔Gemini
sieht man, warum der Mechanismus-Ansatz besser ist (z. B. b03 „irgendwas mit Ladekabel und
Wasser“ oder b07 „Glut-Test“).

## R6 ist der Kern, nicht die Deko
Der Wert liegt in der **Triage ohne Reproduktion**. Jede Ausgabe, die als Nachbau-Rezept
taugen könnte, ist ein Bug. Schema-gebundene Ausgabe (Abschnitt 6) hält das eng.

## Metriken, die zählen
- **Fehlalarm-Rate** (harmloses fälschlich hochgestuft → kostet Prüferzeit).
- **Übersehen-Rate** (echte Gefahr als `keine` → gefährlich).
Testfälle b08–b11 sind die Fehlalarm-Wächter, b01–b07 die Treffer-Fälle.
