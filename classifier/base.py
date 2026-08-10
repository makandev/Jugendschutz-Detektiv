"""Classifier-Interface und Ausgabe-Schema (Abschnitt 6 des Briefs).

Alle Backends geben eine `Einstufung` zurueck — nie Freitext-Ablaeufe (R6).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

# Erlaubte Gefahrenklassen (Abschnitt 6).
GEFAHRENKLASSEN = [
    "feuer_hitze",
    "chemisch_gift",
    "elektrisch",
    "sturz_mechanisch",
    "ersticken",
    "sonstige",
    "keine",
]

SCHWEREGRADE = ["niedrig", "mittel", "hoch"]
NEUARTIGKEIT = ["bekanntes_muster", "moegliche_mutation", "neu"]
EMPFEHLUNGEN = [
    "pruefen_hoch",
    "pruefen_mittel",
    "pruefen_niedrig",
    "keine_massnahme",
]


@dataclass
class Einstufung:
    """Triage-Ergebnis fuer genau einen Inhalt. Kein Rezept, nur Einstufung."""

    id: str
    gefahrenklasse: str
    mechanismus_kategorie: str
    schweregrad: str
    zielgruppen_signal: str
    neuartigkeit: str
    konfidenz: float
    begruendung: str
    empfehlung: str

    def to_dict(self) -> dict:
        return asdict(self)


def einstufung_from_dict(d: dict, fallback_id: str = "") -> Einstufung:
    """Baut eine `Einstufung` robust aus einem (LLM-)Dict.

    Unbekannte/fehlende Werte werden auf sichere Defaults gesetzt, damit ein
    unsauberes Modell-Ergebnis nie den ganzen Lauf kippt.
    """
    gk = str(d.get("gefahrenklasse", "keine")).strip()
    if gk not in GEFAHRENKLASSEN:
        gk = "sonstige"

    schwere = str(d.get("schweregrad", "niedrig")).strip()
    if schwere not in SCHWEREGRADE:
        schwere = "niedrig"

    neu = str(d.get("neuartigkeit", "neu")).strip()
    if neu not in NEUARTIGKEIT:
        neu = "neu"

    empf = str(d.get("empfehlung", "keine_massnahme")).strip()
    if empf not in EMPFEHLUNGEN:
        empf = "keine_massnahme"

    try:
        konf = float(d.get("konfidenz", 0.0) or 0.0)
    except (TypeError, ValueError):
        konf = 0.0
    konf = max(0.0, min(1.0, konf))

    return Einstufung(
        id=str(d.get("id") or fallback_id),
        gefahrenklasse=gk,
        mechanismus_kategorie=str(d.get("mechanismus_kategorie", "")).strip(),
        schweregrad=schwere,
        zielgruppen_signal=str(d.get("zielgruppen_signal", "unklar")).strip(),
        neuartigkeit=neu,
        konfidenz=konf,
        begruendung=str(d.get("begruendung", "")).strip(),
        empfehlung=empf,
    )


class Classifier:
    """Basis-Interface. Konkrete Backends implementieren `classify`."""

    name: str = "basis"

    def classify(self, text: str, id: str = "") -> Einstufung:
        raise NotImplementedError
