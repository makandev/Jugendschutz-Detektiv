"""Quelle-Interface und Fund-Datentyp für zulässige Sammler (R2)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Fund:
    """Ein gesammeltes, öffentlich zugängliches Text-Fundstück (kein Medium).

    `text` ist das, was der Classifier bewertet (z. B. Titel + Kurzbeschreibung).
    `quelle`/`url` dienen der menschlichen Nachprüfung (R5) — Fundort, nicht Inhalt.
    """

    id: str
    text: str
    quelle: str = ""
    url: str = ""
    meta: dict = field(default_factory=dict)

    def to_beispiel(self) -> dict:
        """In das Scanner-Eingabeformat (ohne `erwartet`) überführen."""
        return {"id": self.id, "text": self.text, "quelle": self.quelle, "url": self.url}


class Quelle:
    """Basis-Interface für eine zulässige Sammel-Quelle."""

    name: str = "basis"

    def suche(self, stichwort: str, max_treffer: int = 15) -> list[Fund]:
        raise NotImplementedError
