#!/usr/bin/env python3
"""SCHUTZRADAR — CLI-Scanner (Block 1 + automatische Suche).

Drei Betriebsarten:

1) Benchmark gegen gelabelte Beispiele (Standard):
     python3 scan.py --dummy
     python3 scan.py                      # Gemini
2) Automatische Suche über eine ZULÄSSIGE Quelle (R2) + Triage + Priorisierung:
     python3 scan.py --suche "STICHWORT" --quelle youtube --max 15
3) Triage eines bereits gesammelten Fund-Feeds (z. B. manuell/aus Connector):
     python3 scan.py --input funde.json

Modell (Gemini):
     python3 scan.py --list-models        # live verfügbare Modelle
     python3 scan.py --pick               # interaktiv wählen
     python3 scan.py --model gemini-1.5-flash
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from classifier.base import Einstufung
from classifier.dummy import DummyClassifier

ROOT = Path(__file__).resolve().parent
STANDARD_DATEI = ROOT / "data" / "beispiele.json"

_RANG_EMPFEHLUNG = {
    "pruefen_hoch": 0,
    "pruefen_mittel": 1,
    "pruefen_niedrig": 2,
    "keine_massnahme": 3,
}
_RANG_SCHWERE = {"hoch": 0, "mittel": 1, "niedrig": 2}


# --------------------------------------------------------------------------- #
# .env laden (Mini-Loader, keine Abhängigkeit)
# --------------------------------------------------------------------------- #
def lade_env(pfad: Path = ROOT / ".env") -> None:
    if not pfad.exists():
        return
    for zeile in pfad.read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if not zeile or zeile.startswith("#") or "=" not in zeile:
            continue
        schluessel, _, wert = zeile.partition("=")
        os.environ.setdefault(schluessel.strip(), wert.strip().strip('"').strip("'"))


# --------------------------------------------------------------------------- #
# Modell-Auswahl (live von Gemini)
# --------------------------------------------------------------------------- #
def hole_modelle(api_key: str) -> list[dict]:
    from classifier.gemini import list_models

    return list_models(api_key)


def zeige_modelle(modelle: list[dict]) -> None:
    if not modelle:
        print("Keine Modelle gefunden.")
        return
    print(f"\nLive verfügbare Gemini-Modelle ({len(modelle)}):\n")
    for i, m in enumerate(modelle, 1):
        print(f"  [{i:>2}] {m['id']}")
        if m["anzeige"] and m["anzeige"] != m["id"]:
            print(f"       {m['anzeige']}")
    print()


def waehle_modell_interaktiv(modelle: list[dict], standard: str) -> str:
    zeige_modelle(modelle)
    ids = [m["id"] for m in modelle]
    default_nr = ids.index(standard) + 1 if standard in ids else 1
    try:
        eingabe = input(f"Modell-Nummer wählen [Enter = {default_nr}]: ").strip()
    except EOFError:
        eingabe = ""
    if not eingabe:
        return ids[default_nr - 1]
    if eingabe.isdigit() and 1 <= int(eingabe) <= len(ids):
        return ids[int(eingabe) - 1]
    if eingabe in ids:
        return eingabe
    print(f"Ungültige Wahl, nehme Standard: {ids[default_nr - 1]}")
    return ids[default_nr - 1]


# --------------------------------------------------------------------------- #
# Backend (Classifier) bauen
# --------------------------------------------------------------------------- #
def baue_classifier(args, api_key: str):
    if args.dummy or not api_key:
        if not args.dummy and not api_key:
            print("ℹ  Kein GEMINI_API_KEY gefunden → Triage im Dummy-Modus (offline).\n")
        return DummyClassifier()

    from classifier.gemini import STANDARD_MODELL, GeminiClassifier

    modell = args.model or os.environ.get("SCHUTZRADAR_MODEL") or STANDARD_MODELL
    if args.pick:
        modell = waehle_modell_interaktiv(hole_modelle(api_key), modell)
    return GeminiClassifier(api_key=api_key, model=modell)


# --------------------------------------------------------------------------- #
# Quelle (Sammler) bauen
# --------------------------------------------------------------------------- #
def baue_quelle(name: str):
    name = name.lower()
    if name == "youtube":
        from sammler.youtube import YouTubeQuelle

        key = os.environ.get("YOUTUBE_API_KEY", "").strip()
        if not key:
            print("Kein YOUTUBE_API_KEY gesetzt.")
            print("→ YouTube Data API v3 im Google-Cloud-Projekt aktivieren, Key erzeugen,")
            print("  in .env als YOUTUBE_API_KEY eintragen. (Der Gemini-Key gilt hier NICHT.)")
            return None
        return YouTubeQuelle(api_key=key)
    print(f"Unbekannte/nicht zulässige Quelle: {name}. Verfügbar (R2-konform): youtube")
    return None


# --------------------------------------------------------------------------- #
# Ein-/Ausgabe
# --------------------------------------------------------------------------- #
def lade_liste(pfad: Path) -> list[dict]:
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    if not isinstance(daten, list):
        raise ValueError(f"{pfad} muss eine JSON-Liste sein.")
    return daten


def triagiere(classifier, eintraege: list[dict]) -> list[dict]:
    """Stuft jeden Eintrag ein. Erwartet Felder id/text (erwartet optional)."""
    ergebnisse = []
    for e in eintraege:
        bid = e.get("id", "")
        try:
            einstufung = classifier.classify(e.get("text", ""), id=bid)
            fehler = None
        except Exception as ex:
            einstufung, fehler = None, str(ex)
        ergebnisse.append(
            {
                "id": bid,
                "erwartet": e.get("erwartet"),
                "quelle": e.get("quelle", ""),
                "url": e.get("url", ""),
                "einstufung": einstufung,
                "fehler": fehler,
            }
        )
    return ergebnisse


def _prioritaet(r: dict):
    e: Einstufung = r["einstufung"]
    return (
        _RANG_EMPFEHLUNG.get(e.empfehlung, 9),
        _RANG_SCHWERE.get(e.schweregrad, 9),
        -e.konfidenz,
    )


# --------------------------------------------------------------------------- #
# Ausgabe: Benchmark (mit erwartet) vs. Priorisierung (ohne)
# --------------------------------------------------------------------------- #
def zeige_benchmark(ergebnisse: list[dict]) -> None:
    kopf = f"{'id':<5} {'erwartet':<16} {'erkannt':<16} {'schwere':<8} {'empfehlung':<16} {''}"
    print(kopf)
    print("-" * len(kopf))
    for r in ergebnisse:
        e = r["einstufung"]
        if e is None:
            print(f"{r['id']:<5} {str(r['erwartet']):<16} {'FEHLER':<16} {'':<8} {'':<16} ✗")
            continue
        treffer = e.gefahrenklasse == r["erwartet"]
        print(
            f"{r['id']:<5} {str(r['erwartet']):<16} {e.gefahrenklasse:<16} "
            f"{e.schweregrad:<8} {e.empfehlung:<16} {'✓' if treffer else '✗'}"
        )

    bewertbar = [r for r in ergebnisse if r["einstufung"] and r["erwartet"] is not None]
    gesamt = len(bewertbar)
    treffer = sum(1 for r in bewertbar if r["einstufung"].gefahrenklasse == r["erwartet"])
    fehlalarme = [r for r in bewertbar
                  if r["erwartet"] == "keine" and r["einstufung"].gefahrenklasse != "keine"]
    uebersehen = [r for r in bewertbar
                  if r["erwartet"] != "keine" and r["einstufung"].gefahrenklasse == "keine"]
    print("\n" + "=" * 48)
    print("AUSWERTUNG")
    print("=" * 48)
    if gesamt:
        print(f"Treffer (exakte Klasse):  {treffer}/{gesamt}  ({100*treffer/gesamt:.0f} %)")
    print(f"Fehlalarme (harmlos → Gefahr):  {len(fehlalarme)}"
          + (f"  → {', '.join(r['id'] for r in fehlalarme)}" if fehlalarme else ""))
    print(f"Übersehen (Gefahr → keine):     {len(uebersehen)}"
          + (f"  → {', '.join(r['id'] for r in uebersehen)}" if uebersehen else ""))
    print("=" * 48)
    print("Hinweis: Priorisierung ersetzt keine menschliche Prüfung (R5).")


def zeige_priorisierung(ergebnisse: list[dict]) -> None:
    ok = [r for r in ergebnisse if r["einstufung"]]
    fehler = [r for r in ergebnisse if r["fehler"]]
    ok.sort(key=_prioritaet)

    print(f"{'#':<3} {'klasse':<16} {'schwere':<8} {'empfehlung':<16} {'quelle':<22} {'konf':<5}")
    print("-" * 78)
    for i, r in enumerate(ok, 1):
        e = r["einstufung"]
        quelle = (r["quelle"] or "-")[:22]
        print(f"{i:<3} {e.gefahrenklasse:<16} {e.schweregrad:<8} {e.empfehlung:<16} "
              f"{quelle:<22} {e.konfidenz:.2f}")

    zu_pruefen = [r for r in ok if r["einstufung"].empfehlung != "keine_massnahme"]
    print("\n" + "=" * 60)
    print("PRIORISIERUNG (Zuarbeit — ein Mensch prüft und entscheidet, R5)")
    print("=" * 60)
    print(f"Fundstücke gesamt:      {len(ergebnisse)}")
    print(f"Zur Prüfung markiert:   {len(zu_pruefen)}")
    for r in zu_pruefen[:10]:
        e = r["einstufung"]
        print(f"\n  [{e.empfehlung} | {e.gefahrenklasse}/{e.schweregrad}] {r['url'] or r['id']}")
        if e.mechanismus_kategorie:
            print(f"    Mechanismus: {e.mechanismus_kategorie}")
        if e.begruendung:
            print(f"    Begründung : {e.begruendung}")
    if fehler:
        print(f"\nLaufzeitfehler: {len(fehler)}")
    print("=" * 60)


def speichere(ergebnisse: list[dict], classifier_name: str, kontext: str) -> Path:
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    ziel = out_dir / "letzter_scan.json"
    ziel.write_text(
        json.dumps(
            {
                "classifier": classifier_name,
                "kontext": kontext,
                "ergebnisse": [
                    {
                        "id": r["id"],
                        "erwartet": r["erwartet"],
                        "quelle": r["quelle"],
                        "url": r["url"],
                        "einstufung": r["einstufung"].to_dict() if r["einstufung"] else None,
                        "fehler": r["fehler"],
                    }
                    for r in ergebnisse
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return ziel


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    lade_env()
    p = argparse.ArgumentParser(description="SCHUTZRADAR — Triage-Scanner (R1–R6).")
    p.add_argument("--file", default=str(STANDARD_DATEI), help="Beispiel-Datei (Benchmark).")
    p.add_argument("--input", help="Gesammelten Fund-Feed triagieren (JSON-Liste id/text).")
    p.add_argument("--suche", help="Automatische Suche nach Stichwort über eine zulässige Quelle.")
    p.add_argument("--quelle", default="youtube", help="Quelle für --suche (Standard: youtube).")
    p.add_argument("--max", type=int, default=15, help="Max. Treffer bei --suche.")
    p.add_argument("--model", default=None, help="Gemini-Modell (Standard: gemini-2.0-flash).")
    p.add_argument("--dummy", action="store_true", help="Offline-Dummy erzwingen.")
    p.add_argument("--pick", action="store_true", help="Modell interaktiv wählen.")
    p.add_argument("--list-models", action="store_true", help="Live-Modelle anzeigen.")
    p.add_argument("--save", action="store_true", help="Ergebnis nach output/ schreiben.")
    args = p.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if args.list_models:
        if not api_key:
            print("Kein GEMINI_API_KEY gesetzt — kann keine Live-Modelle abfragen.")
            return 1
        try:
            zeige_modelle(hole_modelle(api_key))
        except Exception as e:
            print(f"Fehler beim Abrufen der Modelle: {e}")
            return 1
        return 0

    classifier = baue_classifier(args, api_key)

    # --- Modus: automatische Suche -----------------------------------------
    if args.suche:
        quelle = baue_quelle(args.quelle)
        if quelle is None:
            return 1
        print(f"Suche: „{args.suche}“ über {quelle.name} (max {args.max}) …")
        try:
            funde = quelle.suche(args.suche, max_treffer=args.max)
        except Exception as e:
            print(f"Suche fehlgeschlagen: {e}")
            return 1
        print(f"{len(funde)} Fundstücke → Triage mit {classifier.name}\n")
        ergebnisse = triagiere(classifier, [f.to_beispiel() for f in funde])
        zeige_priorisierung(ergebnisse)
        if args.save:
            print(f"\nGespeichert: {speichere(ergebnisse, classifier.name, 'suche:'+args.suche)}")
        return 0

    # --- Modus: gesammelten Feed triagieren --------------------------------
    if args.input:
        pfad = Path(args.input)
        if not pfad.exists():
            print(f"Datei nicht gefunden: {pfad}")
            return 1
        eintraege = lade_liste(pfad)
        print(f"Feed: {pfad.name}  |  {len(eintraege)} Fundstücke  |  {classifier.name}\n")
        ergebnisse = triagiere(classifier, eintraege)
        zeige_priorisierung(ergebnisse)
        if args.save:
            print(f"\nGespeichert: {speichere(ergebnisse, classifier.name, 'input:'+pfad.name)}")
        return 0

    # --- Modus: Benchmark gegen gelabelte Beispiele ------------------------
    datei = Path(args.file)
    if not datei.exists():
        print(f"Datei nicht gefunden: {datei}")
        return 1
    beispiele = lade_liste(datei)
    print(f"Benchmark: {classifier.name}  |  {len(beispiele)} Beispiele  |  {datei.name}\n")
    ergebnisse = triagiere(classifier, beispiele)
    zeige_benchmark(ergebnisse)
    if args.save:
        print(f"\nGespeichert: {speichere(ergebnisse, classifier.name, 'benchmark')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
