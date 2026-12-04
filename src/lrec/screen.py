"""Reconstructs the shared screen (8-bit indexed framebuffer + palette) at any time."""
import bisect

import numpy as np

from .parser import parse_viewport_ops, viewport_body


class ScreenIndex:
    """Pre-scans viewport records so any moment can be rebuilt from its keyframe."""

    def __init__(self, lec):
        self.lec = lec
        self.recs = lec.viewports
        self.ts = [r.ts for r in self.recs]
        self.keyframes = []
        self.palettes = []
        self.width = lec.width
        self.height = lec.height
        self._scan()
        self.reset()

    def _scan(self):
        for pos, rec in enumerate(self.recs):
            body = viewport_body(rec)
            for op in parse_viewport_ops(body):
                if op[0] == 'palette':
                    self.palettes.append((pos, op[1]))
                elif op[0] == 'viewport':
                    if op[1] and op[2]:
                        self.width, self.height = op[1], op[2]
                elif op[0] == 'buffer':
                    _, x, y, w, h, _ = op
                    if x == 0 and y == 0 and w == self.width and h == self.height and w > 0:
                        if not self.keyframes or self.keyframes[-1] != pos:
                            self.keyframes.append(pos)
        self._palette_keys = [p for p, _ in self.palettes]

    def reset(self):
        self.fb = np.zeros((max(self.height, 1), max(self.width, 1)), dtype=np.uint8)
        self.palette = np.zeros((256, 3), dtype=np.uint8)
        self.cursor = -1
        self.version = 0

    def position_for_time(self, ms):
        """Viewport list position of the last update at or before ms (-1 if none)."""
        return bisect.bisect_right(self.ts, ms) - 1

    def _apply(self, pos):
        rec = self.recs[pos]
        for op in parse_viewport_ops(viewport_body(rec)):
            if op[0] == 'buffer':
                _, x, y, w, h, pix = op
                if w <= 0 or h <= 0:
                    continue
                H, W = self.fb.shape
                if x + w > W or y + h > H:
                    nh, nw = max(H, y + h), max(W, x + w)
                    grown = np.zeros((nh, nw), dtype=np.uint8)
                    grown[:H, :W] = self.fb
                    self.fb = grown
                arr = np.frombuffer(pix, dtype=np.uint8)
                if arr.size == w * h:
                    self.fb[y:y + h, x:x + w] = arr.reshape(h, w)
            elif op[0] == 'palette':
                raw = np.frombuffer(op[1], dtype=np.uint8).reshape(256, 4)
                self.palette = raw[:, [2, 1, 0]].copy()
        self.version += 1

    def _palette_at(self, pos):
        i = bisect.bisect_right(self._palette_keys, pos) - 1
        if i < 0:
            return None
        return self.palettes[i][1]

    def seek_position(self, pos):
        """Make the framebuffer show the state after viewport update `pos`."""
        if pos < 0:
            self.reset()
            return
        if pos < self.cursor or self.cursor < 0:
            self.reset()
            k = bisect.bisect_right(self.keyframes, pos) - 1
            start = self.keyframes[k] if k >= 0 else 0
            pal = self._palette_at(pos)
            if pal is not None:
                raw = np.frombuffer(pal, dtype=np.uint8).reshape(256, 4)
                self.palette = raw[:, [2, 1, 0]].copy()
            self.cursor = start - 1
            pos_from = start
        else:
            pos_from = self.cursor + 1
        for p in range(pos_from, pos + 1):
            self._apply(p)
        self.cursor = pos

    def seek_time(self, ms):
        self.seek_position(self.position_for_time(ms))

    def indexed_image(self):
        """Return image indices and a copied RGB palette."""
        return self.fb.copy(), self.palette.copy()
