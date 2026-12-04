"""Prepare lecture data for the Flet playback service."""

from dataclasses import dataclass

from .audio import build_voice_timeline
from .parser import Lecture, load_lecture
from .screen import ScreenIndex


@dataclass
class Prepared:
    lec: Lecture
    screen: ScreenIndex
    pcm: object


def prepare(path, progress=None) -> Prepared:
    """Parse a recording, reconstruct its screen index, and decode its voice timeline."""
    lec = load_lecture(path)
    screen = ScreenIndex(lec)
    pcm = build_voice_timeline(lec.voices, lec.duration_ms, progress)
    return Prepared(lec, screen, pcm)
