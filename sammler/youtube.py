"""YouTubeQuelle — zulässige automatische Suche über die offizielle YouTube Data API v3.

Warum diese Quelle (R2): offizielle, dokumentierte API mit eigenem Key; keine
Umgehung von Login-Schranken, kein AGB-widriges Scraping. Es werden nur
öffentliche Metadaten (Titel + Kurzbeschreibung) geholt — KEINE Medien, keine
Kommentare, nichts über einzelne Nutzer:innen (R3/R4).

`safeSearch=strict` reduziert zusätzlich das Risiko, in problematische Bereiche
zu geraten. Gefunden wird auf Triage-Ebene; ein Mensch prüft (R5).

Key: Umgebungsvariable `YOUTUBE_API_KEY`. Der Gemini-Key funktioniert hier NICHT
automatisch — die YouTube Data API v3 muss im Google-Cloud-Projekt aktiviert und
ein eigener API-Key erzeugt werden.
"""
from __future__ import annotations

from .base import Fund, Quelle

API_ROOT = "https://www.googleapis.com/youtube/v3"


class YouTubeError(RuntimeError):
    pass


class YouTubeQuelle(Quelle):
    name = "youtube"

    def __init__(self, api_key: str, region: str = "DE", sprache: str = "de"):
        if not api_key:
            raise YouTubeError("Kein YOUTUBE_API_KEY gesetzt.")
        self.api_key = api_key
        self.region = region
        self.sprache = sprache

    def suche(self, stichwort: str, max_treffer: int = 15) -> list[Fund]:
        import requests

        params = {
            "key": self.api_key,
            "part": "snippet",
            "q": stichwort,
            "type": "video",
            "maxResults": max(1, min(50, max_treffer)),
            "safeSearch": "strict",
            "regionCode": self.region,
            "relevanceLanguage": self.sprache,
        }
        resp = requests.get(f"{API_ROOT}/search", params=params, timeout=30)
        if resp.status_code != 200:
            raise YouTubeError(
                f"YouTube-Fehler ({resp.status_code}): {resp.text[:300]}"
            )
        data = resp.json()

        funde: list[Fund] = []
        for item in data.get("items", []):
            vid = item.get("id", {}).get("videoId", "")
            snip = item.get("snippet", {})
            titel = (snip.get("title", "") or "").strip()
            beschr = (snip.get("description", "") or "").strip()
            kanal = (snip.get("channelTitle", "") or "").strip()
            if not vid or not titel:
                continue
            # Nur öffentliche Metadaten in den Triage-Text.
            text = titel if not beschr else f"{titel}\n{beschr}"
            funde.append(
                Fund(
                    id=f"yt_{vid}",
                    text=text,
                    quelle=f"youtube/{kanal}" if kanal else "youtube",
                    url=f"https://www.youtube.com/watch?v={vid}",
                    meta={"titel": titel, "kanal": kanal},
                )
            )
        return funde
