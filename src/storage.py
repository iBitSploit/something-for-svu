"""Small per-user preferences stored through Flet SharedPreferences."""

import json
import logging

import flet as ft

log = logging.getLogger(f"app.{__name__}")
PREFIX = "lecture_studio."


class Storage:
    def __init__(self):
        self.prefs = ft.SharedPreferences()

    async def load(self) -> dict:
        raw = await self.prefs.get(PREFIX + "state")
        if not raw:
            return {}
        try:
            value = json.loads(raw)
            return value if isinstance(value, dict) else {}
        except (TypeError, ValueError):
            log.warning("Saved preferences could not be decoded")
            return {}

    async def save(self, value: dict) -> None:
        await self.prefs.set(PREFIX + "state", json.dumps(value, ensure_ascii=False))
