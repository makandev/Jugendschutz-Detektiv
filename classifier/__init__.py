"""SCHUTZRADAR Classifier-Paket.

Austauschbarer Triage-Klassifikator. Backends: Gemini (LLM) und Dummy (offline).
"""
from .base import Classifier, Einstufung, GEFAHRENKLASSEN, einstufung_from_dict

__all__ = [
    "Classifier",
    "Einstufung",
    "GEFAHRENKLASSEN",
    "einstufung_from_dict",
]
