"""SCHUTZRADAR Sammler-Paket — zulässige Quellen (R2).

Steckbares `Quelle`-Interface (analog zum Classifier). Jede Quelle liefert
`Fund`-Objekte (öffentliche Metadaten), die dann getriggert werden. Es werden
NIE Login-Schranken umgangen und keine Medien heruntergeladen — nur öffentlich
zugängliche Text-Metadaten zur Triage (R2/R3/R6).
"""
from .base import Fund, Quelle

__all__ = ["Fund", "Quelle"]
