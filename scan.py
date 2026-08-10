#!/usr/bin/env python3
"""SCHUTZRADAR — CLI-Scanner (Block 1).

Liest synthetische Beispieltexte, stuft jeden per Classifier ein (Triage nach
Abschnitt 6) und zeigt eine Trefferquote gegen die erwartete Gefahrenklasse.

Backends:
  - Gemini (Standard, wenn GEMINI_API_KEY gesetzt) — Mechanismus-Einstufung.
  - Dummy (offline)  — regelbasiert, laeuft ohne Key.

Beispiele:
  python3 scan.py                     # Gemini, Standardmodell gemini-2.0-flash
  python3 scan.py --dummy             # ohne Key
  python3 scan.py --list-models       # live verfuegbare Gemini-Modelle
  python3 scan.py --pick              # Modell interaktiv waehlen
  python3 scan.py --model gemini-1.5-flash
  python3 scan.py --file data/beispiele.json --save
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


# --------------------------------------------------------------------------- #
# .env laden (Mini-Loader, keine Abhaengigkeit)
# --------------------------------------------------------------------------- #
def lade_env(pfad: Path = ROOT / ".env") -> None:
    if not pfad.exists():
        return
    for zeile in pfad.read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if not zeile or zeile.startswith("#") or "=" not in zeile:
            continue
        schluessel, _, wert = zeile.partition("=")
        schluessel, wert = schluessel.strip(), wert.strip().strip('"').strip("'")
        os.environ.setdefault(schluessel, wert)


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
# Backend bauen
# --------------------------------------------------------------------------- #
def baue_classifier(args, api_key: str):
    if args.dummy or not api_key:
        if not args.dummy and not api_key:
            print("ℹ  Kein GEMINI_API_KEY gefunden → Dummy-Modus (offline).\n")
        return DummyClassifier()

    from classifier.gemini import STANDARD_MODELL, GeminiClassifier

    modell = args.model or os.environ.get("SCHUTZRADAR_MODEL") or STANDARD_MODELL
    if args.pick:
        modelle = hole_modelle(api_key)
        modell = waehle_modell_interaktiv(modelle, modell)
    return GeminiClassifier(api_key=api_key, model=modell)


# --------------------------------------------------------------------------- #
# Scan + Auswertung
# --------------------------------------------------------------------------- #
def lade_beispiele(pfad: Path) -> list[dict]:
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    if not isinstance(daten, list):
        raise ValueError(f"{pfad} muss eine JSON-Liste sein.")
    return daten


def scanne(classifier, beispiele: list[dict]) -> list[dict]:
    ergebnisse = []
    for eintrag in beispiele:
        bid = eintrag.get("id", "")
        text = eintrag.get("text", "")
        erwartet = eintrag.get("erwartet")
        try:
            einstufung = classifier.classify(text, id=bid)
            fehler = None
        except Exception as e:  # Netzfehler etc. sollen den Lauf nicht killen
            einstufung = None
            fehler = str(e)
        ergebnisse.append(
            {
                "id": bid,
                "erwartet": erwartet,
                "einstufung": einstufung,
                "fehler": fehler,
            }
        )
    return ergebnisse


def _tabelle(ergebnisse: list[dict]) -> None:
    kopf = f"{'id':<5} {'erwartet':<16} {'erkannt':<16} {'schwere':<8} {'empfehlung':<16} {''}"
    print(kopf)
    print("-" * len(kopf))
    for r in ergebnisse:
        e: Einstufung | None = r["einstufung"]
        if e is None:
            print(f"{r['id']:<5} {str(r['erwartet']):<16} {'FEHLER':<16} {'':<8} {'':<16} ✗")
            continue
        treffer = (r["erwartet"] is None) or (e.gefahrenklasse == r["erwartet"])
        marke = "✓" if treffer else "✗"
        print(
            f"{r['id']:<5} {str(r['erwartet']):<16} {e.gefahrenklasse:<16} "
            f"{e.schweregrad:<8} {e.empfehlung:<16} {marke}"
        )


def _kennzahlen(ergebnisse: list[dict]) -> None:
    bewertbar = [r for r in ergebnisse if r["einstufung"] and r["erwartet"] is not None]
    gesamt = len(bewertbar)
    treffer = sum(
        1 for r in bewertbar if r["einstufung"].gefahrenklasse == r["erwartet"]
    )
    # Fehlalarm: erwartet "keine", aber als Gefahr eingestuft.
    fehlalarme = [
        r for r in bewertbar
        if r["erwartet"] == "keine" and r["einstufung"].gefahrenklasse != "keine"
    ]
    # Uebersehen: erwartet Gefahr, aber als "keine" eingestuft.
    uebersehen = [
        r for r in bewertbar
        if r["erwartet"] != "keine" and r["einstufung"].gefahrenklasse == "keine"
    ]
    fehler = [r for r in ergebnisse if r["fehler"]]

    print("\n" + "=" * 48)
    print("AUSWERTUNG")
    print("=" * 48)
    if gesamt:
        quote = 100 * treffer / gesamt
        print(f"Treffer (exakte Klasse):  {treffer}/{gesamt}  ({quote:.0f} %)")
    print(f"Fehlalarme (harmlos → Gefahr):  {len(fehlalarme)}"
          + (f"  → {', '.join(r['id'] for r in fehlalarme)}" if fehlalarme else ""))
    print(f"Übersehen (Gefahr → keine):     {len(uebersehen)}"
          + (f"  → {', '.join(r['id'] for r in uebersehen)}" if uebersehen else ""))
    if fehler:
        print(f"Laufzeitfehler: {len(fehler)}  → {', '.join(r['id'] for r in fehler)}")
        for r in fehler:
            print(f"    {r['id']}: {r['fehler'][:120]}")
    print("=" * 48)
    print("Hinweis: Priorisierung ersetzt keine menschliche Prüfung (R5).")


def _speichere(ergebnisse: list[dict], classifier_name: str) -> Path:
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    ziel = out_dir / "letzter_scan.json"
    inhalt = {
        "classifier": classifier_name,
        "ergebnisse": [
            {
                "id": r["id"],
                "erwartet": r["erwartet"],
                "einstufung": r["einstufung"].to_dict() if r["einstufung"] else None,
                "fehler": r["fehler"],
            }
            for r in ergebnisse
        ],
    }
    ziel.write_text(json.dumps(inhalt, ensure_ascii=False, indent=2), encoding="utf-8")
    return ziel


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    lade_env()
    parser = argparse.ArgumentParser(
        description="SCHUTZRADAR — Triage-Scanner für gefährliche Nachmach-Trends."
    )
    parser.add_argument("--file", default=str(STANDARD_DATEI),
                        help="Beispiel-Datei (JSON-Liste).")
    parser.add_argument("--model", default=None,
                        help="Gemini-Modell (Standard: gemini-2.0-flash).")
    parser.add_argument("--dummy", action="store_true",
                        help="Offline-Dummy erzwingen (kein Key nötig).")
    parser.add_argument("--pick", action="store_true",
                        help="Modell interaktiv aus der Live-Liste wählen.")
    parser.add_argument("--list-models", action="store_true",
                        help="Nur die live verfügbaren Gemini-Modelle anzeigen.")
    parser.add_argument("--save", action="store_true",
                        help="Ergebnis nach output/letzter_scan.json schreiben.")
    args = parser.parse_args()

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

    datei = Path(args.file)
    if not datei.exists():
        print(f"Datei nicht gefunden: {datei}")
        return 1

    classifier = baue_classifier(args, api_key)
    beispiele = lade_beispiele(datei)

    print(f"Scanner: {classifier.name}   |   {len(beispiele)} Beispiele   |   {datei.name}\n")
    ergebnisse = scanne(classifier, beispiele)
    _tabelle(ergebnisse)
    _kennzahlen(ergebnisse)

    if args.save:
        ziel = _speichere(ergebnisse, classifier.name)
        print(f"\nGespeichert: {ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
