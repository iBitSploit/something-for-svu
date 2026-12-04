"""Flet audio output with source rebasing to avoid unreliable native seeks."""

import asyncio
import io
import wave

import flet as ft
import numpy as np
from flet_audio import Audio

from lrec.player import Prepared

AUDIO_RATE = 8000


class Playback:
    def __init__(self, on_position):
        self._command_lock = asyncio.Lock()
        self._on_position = on_position
        self.audio: Audio | None = None
        self.prepared: Prepared | None = None
        self._wav: bytes | None = None
        self._source_offset_ms = 0
        self.position_ms = 0
        self._paused_at_current_position = False
        self._volume = 0.8

    def _position_changed(self, event) -> None:
        local_ms = max(0, int(event.position))
        self.position_ms = self._source_offset_ms + local_ms
        self._on_position(self.position_ms)

    @staticmethod
    def _make_wav(pcm: np.ndarray) -> bytes:
        output = io.BytesIO()
        with wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(AUDIO_RATE)
            wav.writeframes(np.asarray(pcm, dtype="<i2").tobytes())
        return output.getvalue()

    def _set_source(self, position_ms: int) -> None:
        if self.prepared is None:
            return
        duration_ms = int(self.prepared.lec.duration_ms)
        position_ms = max(0, min(int(position_ms), duration_ms))
        if duration_ms and position_ms >= duration_ms:
            position_ms = 0
        first_sample = int(position_ms * AUDIO_RATE / 1000)
        self._source_offset_ms = position_ms
        self.position_ms = position_ms
        self._wav = self._make_wav(self.prepared.pcm[first_sample:])
        self._paused_at_current_position = False

    async def _replace_audio(self) -> None:
        old_audio = self.audio
        self.audio = None
        if old_audio is not None:
            await old_audio.release()
        if self._wav is not None:
            self.audio = Audio(
                src=self._wav,
                volume=self._volume,
                on_position_change=self._position_changed,
            )

    async def install(self, prepared: Prepared, start_position_ms: int = 0) -> None:
        self.prepared = prepared
        self._set_source(start_position_ms)
        await self._replace_audio()

    async def play(self, position_ms: int | None = None) -> None:
        if self._wav is None:
            return
        position = self.position_ms if position_ms is None else max(0, int(position_ms))
        async with self._command_lock:
            if self._paused_at_current_position and self.audio is not None:
                await self.audio.resume()
            else:
                if position != self._source_offset_ms:
                    if self.audio is not None:
                        await self.audio.pause()
                    self._set_source(position)
                    await self._replace_audio()
                if self.audio is None:
                    raise RuntimeError("The audio source could not be registered.")
                await self.audio.play()
        self.position_ms = position
        self._paused_at_current_position = False

    async def pause(self) -> None:
        if self.audio is not None:
            async with self._command_lock:
                await self.audio.pause()
            self._paused_at_current_position = True

    async def seek(self, position_ms: int, resume: bool = False) -> None:
        if self.prepared is None:
            return
        async with self._command_lock:
            if resume and self.audio is not None:
                await self.audio.pause()
            self._set_source(position_ms)
            await self._replace_audio()
            if resume and self.audio is not None:
                await self.audio.play()

    def set_volume(self, volume: float) -> None:
        self._volume = min(1.0, max(0.0, volume))
        if self.audio is not None:
            self.audio.volume = self._volume

    async def release(self) -> None:
        if self.audio is not None:
            await self.audio.release()
            self.audio = None
        self._wav = None
        self.prepared = None
        self._paused_at_current_position = False
