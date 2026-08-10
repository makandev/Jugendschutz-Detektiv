"""GeminiClassifier — echter Mechanismus-Classifier über Google Gemini (REST).

Zusätzlich: `list_models()` fragt die LIVE verfügbaren Modelle vom Key ab.
`requests` wird bewusst erst innerhalb der Funktionen importiert, damit der
Dummy-Pfad komplett ohne Drittpakete läuft.
"""
from __future__ import annotations

import json

from .base import Classifier, Einstufung, einstufung_from_dict
from .prompt import build_prompt

API_ROOT = "https://generativelanguage.googleapis.com/v1beta"
STANDARD_MODELL = "gemini-2.0-flash"


class GeminiError(RuntimeError):
    """Fehler beim Gemini-Zugriff (Netz, Key, Antwortstruktur)."""


def list_models(api_key: str) -> list[dict]:
    """Fragt LIVE die Modelle ab, die dieser Key nutzen darf.

    Liefert nur Gemini-Modelle mit `generateContent`. Jedes Element:
    {id, anzeige, beschreibung}. Nichts ist hartkodiert.
    """
    import requests

    modelle: list[dict] = []
    page_token = None
    while True:
        params = {"key": api_key, "pageSize": 200}
        if page_token:
            params["pageToken"] = page_token
        resp = requests.get(f"{API_ROOT}/models", params=params, timeout=30)
        if resp.status_code != 200:
            raise GeminiError(
                f"Modell-Liste fehlgeschlagen ({resp.status_code}): {resp.text[:200]}"
            )
        data = resp.json()
        for m in data.get("models", []):
            if "generateContent" not in m.get("supportedGenerationMethods", []):
                continue
            name = m.get("name", "").replace("models/", "")
            if not name.startswith("gemini"):
                continue
            modelle.append(
                {
                    "id": name,
                    "anzeige": m.get("displayName", name),
                    "beschreibung": (m.get("description", "") or "").strip(),
                }
            )
        page_token = data.get("nextPageToken")
        if not page_token:
            break

    modelle.sort(key=lambda x: x["id"])
    return modelle


class GeminiClassifier(Classifier):
    def __init__(self, api_key: str, model: str = STANDARD_MODELL):
        if not api_key:
            raise GeminiError("Kein GEMINI_API_KEY gesetzt.")
        self.api_key = api_key
        self.model = model
        self.name = f"gemini:{model}"

    def classify(self, text: str, id: str = "") -> Einstufung:
        import requests

        prompt = build_prompt(text, id)
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.0,
                "responseMimeType": "application/json",
            },
        }
        url = f"{API_ROOT}/models/{self.model}:generateContent"
        resp = requests.post(
            url, params={"key": self.api_key}, json=payload, timeout=60
        )
        if resp.status_code != 200:
            raise GeminiError(
                f"Gemini-Fehler ({resp.status_code}) für Modell '{self.model}': "
                f"{resp.text[:300]}"
            )
        data = resp.json()
        try:
            roh = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            raise GeminiError(
                f"Unerwartete Antwortstruktur: {json.dumps(data)[:300]}"
            )

        try:
            obj = json.loads(roh)
        except json.JSONDecodeError as e:
            raise GeminiError(f"Antwort war kein gültiges JSON: {e} | {roh[:200]}")

        return einstufung_from_dict(obj, fallback_id=id)
