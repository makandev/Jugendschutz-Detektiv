"""DummyClassifier — regel-/keywordbasiert, offline, ohne API-Key.

Zweck: (1) Demo laeuft sofort ohne Gemini-Key. (2) Kontrast — dieser Ansatz
ist bewusst „nur Stichwoerter“, also genau das, was der Mechanismus-Ansatz
(Gemini) ueberwinden soll. Er ist absichtlich simpel und nicht das Ziel.
"""
from __future__ import annotations

from .base import Classifier, Einstufung

# Mechanismus-Kategorie je Klasse (Triage-Ebene, kein Ablauf — R6).
_MECHANISMUS = {
    "feuer_hitze": "Umgang mit offener Flamme/Hitze im Challenge-Kontext",
    "chemisch_gift": "Vermischung von Haushaltschemikalien mit möglicher Reizgasbildung",
    "elektrisch": "Strom in Verbindung mit Wasser/Körper",
    "sturz_mechanisch": "Absturz-/Gleichgewichtsrisiko in Höhe",
    "ersticken": "Sauerstoffmangel durch Atem-Anhalten",
    "sonstige": "Mögliche Selbstschädigung außerhalb der Hauptklassen",
}

# Reihenfolge = Prioritaet. Erste passende Regel gewinnt.
# Bewusst zweisprachig (de/en), weil reale Trends oft englisch benannt sind.
_KEYWORDS = [
    ("chemisch_gift", ["reiniger", "chemikalie", "putzmittel", "putzschrank",
                        "dämpfe", "reizgas", "bleiche", "zusammenkippen",
                        "chroming", "inhalier", "einatmen", "schnüffeln", "sniff",
                        "inhaling", "benadryl", "diphenhydramin", "überdosis",
                        "overdose", "vergift", "poison"]),
    ("elektrisch", ["ladekabel", "steckdose", "stromschlag", "strom",
                    "electric", "outlet", "electrocut"]),
    ("feuer_hitze", ["feuer", "glut", "flamme", "brand", "anzünd", "hitze",
                     "fire", "fireball", "burn", "flame", "verbrenn"]),
    ("sturz_mechanisch", ["balkon", "rauslehnen", "geländer", "gleichgewicht",
                          "sturz", "dachkante", "fenstersims", "hochhaus",
                          "balcony", "rooftop", "fall from", "absturz", "höhe"]),
    ("ersticken", ["luft anhalt", "atem-mutprobe", "würg", "erwürg", "ersticken",
                   "sauerstoff", "strangulier", "blackout", "pass-out", "passout",
                   "pass out", "choking", "choke", "strangulation", "suffocat",
                   "ohnmacht", "scarf challenge"]),
]

_ZIELGRUPPE_SIGNALE = [
    "challenge", "mutprobe", "dare", "trend", "pause", "klasse",
    "jüngere", "kleinen", "props", "9.", "7.",
]

_MUTATION_SIGNALE = ["neuem namen", "neuer name", "im grunde das gleiche",
                     "gleiche wie", "nur mit neuem"]


class DummyClassifier(Classifier):
    name = "dummy"

    def classify(self, text: str, id: str = "") -> Einstufung:
        t = text.lower()

        klasse = "keine"
        for kandidat, woerter in _KEYWORDS:
            if any(w in t for w in woerter):
                klasse = kandidat
                break

        # Sonstige: nur bei klarem Signal (Lampe/Sonne anstarren), damit
        # z. B. "Tränen in den Augen" (b10) NICHT auslöst.
        if klasse == "keine" and "starren" in t and ("lampe" in t or "sonne" in t):
            klasse = "sonstige"

        zielgruppe = "ja" if any(s in t for s in _ZIELGRUPPE_SIGNALE) else "unklar"
        neuartigkeit = (
            "moegliche_mutation"
            if any(s in t for s in _MUTATION_SIGNALE)
            else "neu"
        )

        if klasse == "keine":
            return Einstufung(
                id=id,
                gefahrenklasse="keine",
                mechanismus_kategorie="",
                schweregrad="niedrig",
                zielgruppen_signal=zielgruppe,
                neuartigkeit=neuartigkeit,
                konfidenz=0.5,
                begruendung="Keine Gefahren-Stichwörter erkannt (regelbasierter Dummy).",
                empfehlung="keine_massnahme",
            )

        return Einstufung(
            id=id,
            gefahrenklasse=klasse,
            mechanismus_kategorie=_MECHANISMUS[klasse],
            schweregrad="mittel",
            zielgruppen_signal=zielgruppe,
            neuartigkeit=neuartigkeit,
            konfidenz=0.5,
            begruendung=(
                "Regelbasierter Treffer auf Stichwort-Ebene (Dummy — dient nur der "
                "Offline-Demo, ersetzt nicht die Mechanismus-Einstufung durch Gemini)."
            ),
            empfehlung="pruefen_mittel",
        )
