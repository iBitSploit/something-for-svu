"""Observable application state and actions for the lecture library/player."""

import asyncio
import io
import logging
import os

import flet as ft
import numpy as np
from PIL import Image

from lrec.library import display_title, find_lectures, fmt_clock, quick_duration_ms, short_title
from lrec.player import prepare
from services.files import LectureFiles
from services.playback import Playback
from storage import Storage

log = logging.getLogger(f"app.{__name__}")
StateContext = ft.create_context(None)


@ft.observable
class AppState:
    def __init__(self):
        self._storage = Storage()
        self._files = LectureFiles()
        self._playback = Playback(self._on_audio_position)
        self._duration_cache: dict[str, int] = {}
        self._last_screen_update = 0
        self._last_saved_position = 0
        self._positions: dict[str, int] = {}
        self.folder = ""
        self.volume = 80
        self.theme_mode = "system"
        self._unmuted_volume = 80
        self.recordings: list[dict] = []
        self.imported_paths: list[str] = []
        self.current_path: str | None = None
        self.current_title = "Select a lecture"
        self.position_ms = 0
        self.duration_ms = 0
        self.screen_image: bytes | None = None
        self.chats = []
        self.current_chat = -1
        self.completed: dict[str, bool] = {}
        self.playing = False
        self.show_chat = True
        self.fullscreen = False
        self.loading = False
        self.status = ""
        self.error = ""

    @property
    def audio_control(self):
        return self._playback.audio

    async def initialize(self) -> None:
        saved = await self._storage.load()
        self.folder = str(saved.get("folder", ""))
        saved_theme = saved.get("theme_mode", "system")
        self.theme_mode = saved_theme if saved_theme in ("system", "light", "dark") else "system"
        self.volume = max(0, min(100, int(saved.get("volume", 80))))
        self._unmuted_volume = self.volume or 80
        self.completed = saved.get("completed", {}) if isinstance(saved.get("completed", {}), dict) else {}
        self._positions = saved.get("positions", {}) if isinstance(saved.get("positions", {}), dict) else {}
        self.imported_paths = self._files.existing(saved.get("imported_paths", []))
        self._playback.set_volume(self.volume / 100)
        self.refresh_library()

    async def choose_folder(self) -> None:
        folder = await self._files.choose_folder(self.folder or None)
        if not folder:
            return
        self.folder = folder
        self.status = "Folder selected. Choose a recording to load."
        self.refresh_library()
        await self._save()

    async def import_recordings(self) -> None:
        try:
            picked = await self._files.choose_recordings()
        except Exception as exc:
            log.exception("recording file selection failed")
            self.error = str(exc)
            self.status = "Could not import recordings."
            return
        if not picked:
            return
        self.imported_paths = list(dict.fromkeys(self.imported_paths + picked))
        self.refresh_library()
        self.status = f"Imported {len(picked)} recording{'s' if len(picked) != 1 else ''}."
        await self._save()

    def refresh_library(self) -> None:
        paths = list(self.imported_paths)
        for path in find_lectures(self.folder):
            if path not in paths:
                paths.append(path)
        recordings = []
        for path in paths:
            if not os.path.isfile(path):
                continue
            if path not in self._duration_cache:
                try:
                    self._duration_cache[path] = quick_duration_ms(path)
                except (OSError, ValueError):
                    self._duration_cache[path] = 0
            duration = self._duration_cache[path]
            is_done = bool(self.completed.get(path))
            saved_position = int(self._saved_positions().get(path, 0))
            percent = 100 if is_done else min(99, int(saved_position * 100 / duration)) if duration else 0
            recordings.append({
                "path": path,
                "title": display_title(path),
                "duration": duration,
                "subtitle": f"{fmt_clock(duration) if duration else '--:--'} · "
                            f"{'fully played' if is_done else (str(percent) + '%' if percent else 'new')}",
            })
        self.recordings = recordings

    async def load_recording(self, path: str) -> None:
        if path == self.current_path or self.loading:
            return
        self.loading = True
        self.error = ""
        self.status = f"Preparing {os.path.basename(path)}…"
        self.playing = False
        try:
            await self._playback.pause()
            prepared = await asyncio.to_thread(prepare, path)
            self.current_path = path
            self.current_title = short_title(path)
            self.duration_ms = int(prepared.lec.duration_ms)
            self.chats = list(prepared.lec.chats)
            self.current_chat = -1
            self.position_ms = min(self._saved_positions().get(path, 0), self.duration_ms)
            self._last_saved_position = self.position_ms
            await self._playback.install(prepared, self.position_ms)
            self._playback.set_volume(self.volume / 100)
            self._render_screen(self.position_ms, force=True)
            self.status = f"Loaded · {len(self.chats)} chat messages"
        except Exception as exc:
            log.exception("could not prepare lecture %s", path)
            self.current_path = None
            self.current_title = "Could not open recording"
            self.screen_image = None
            self.error = str(exc)
            self.status = "Check the recording and audio decoder, then try again."
        finally:
            self.loading = False

    async def toggle_play(self) -> None:
        if not self.current_path or self.loading:
            return
        try:
            if self.playing:
                await self._playback.pause()
                self.playing = False
                await self._save_position()
            else:
                await self._playback.play(self.position_ms)
                self.playing = True
        except Exception as exc:
            log.exception("audio playback failed")
            self.error = str(exc)
            self.status = "Audio playback could not start."

    async def seek(self, position: int) -> None:
        if not self.current_path:
            return
        position = max(0, min(int(position), self.duration_ms))
        was_playing = self.playing
        try:
            self.position_ms = position
            self._last_saved_position = position
            self._update_current_chat(position)
            self._render_screen(position, force=True)
            await self._playback.seek(position, resume=was_playing)
            await self._save_position()
        except Exception as exc:
            log.exception("seek failed")
            self.error = str(exc)

    async def seek_to_chat(self, position: int) -> None:
        await self.seek(position)
        if self.current_path and not self.playing:
            await self.toggle_play()

    async def set_theme_mode(self, mode: str) -> None:
        if mode not in ("system", "light", "dark"):
            return
        self.theme_mode = mode
        await self._save()

    def set_volume(self, value: int) -> None:
        self.volume = max(0, min(100, int(value)))
        if self.volume:
            self._unmuted_volume = self.volume
        self._playback.set_volume(self.volume / 100)
        asyncio.create_task(self._save())

    def toggle_mute(self) -> None:
        self.set_volume(self._unmuted_volume if self.volume == 0 else 0)

    async def toggle_completed(self) -> None:
        if not self.current_path:
            return
        done = not bool(self.completed.get(self.current_path))
        updated = dict(self.completed)
        if done:
            updated[self.current_path] = True
        else:
            updated.pop(self.current_path, None)
        self.completed = updated
        self.status = "Marked fully played." if done else "Completion mark removed."
        self.refresh_library()
        await self._save()

    def toggle_chat(self) -> None:
        self.show_chat = not self.show_chat

    def set_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
    
    def _on_audio_position(self, position: int) -> None:
        self.position_ms = min(max(0, int(position)), self.duration_ms)
        self._update_current_chat(self.position_ms)
        self._render_screen(self.position_ms)
        if self.current_path and abs(self.position_ms - self._last_saved_position) >= 3000:
            self._last_saved_position = self.position_ms
            asyncio.create_task(self._save_position())
        if self.duration_ms and self.position_ms >= self.duration_ms - 100 and self.playing:
            self.playing = False
            self.status = "End of recording."

    def _update_current_chat(self, position: int) -> None:
        lo, hi = 0, len(self.chats)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.chats[mid].ts <= position:
                lo = mid + 1
            else:
                hi = mid
        self.current_chat = lo - 1

    def _render_screen(self, position: int, force: bool = False) -> None:
        prepared = self._playback.prepared
        if not prepared:
            return
        if not force and position - self._last_screen_update < 120:
            return
        prepared.screen.seek_time(position)
        framebuffer, palette = prepared.screen.indexed_image()
        image = Image.fromarray(framebuffer, mode="P")
        image.putpalette(np.asarray(palette, dtype=np.uint8).reshape(-1).tolist())
        output = io.BytesIO()
        image.save(output, format="PNG", optimize=False)
        self.screen_image = output.getvalue()
        self._last_screen_update = position

    async def _save_position(self) -> None:
        if self.current_path:
            positions = self._saved_positions()
            positions[self.current_path] = int(self.position_ms)
            await self._save(positions=positions)
            self.refresh_library()

    def _saved_positions(self) -> dict:
        return getattr(self, "_positions", {})

    async def _save(self, positions: dict | None = None) -> None:
        if positions is not None:
            self._positions = positions
        await self._storage.save({
            "folder": self.folder,
            "imported_paths": self.imported_paths,
            "completed": self.completed,
            "positions": self._saved_positions(),
            "volume": self.volume,
            "theme_mode": self.theme_mode,
        })
