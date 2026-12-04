"""Parser for Linktivity .lrec recording files.

Container: 8-byte zero preamble, then records. Each record is
  u64 LE timestamp (ms) | 16-byte header | body (size - 11 bytes)
Header: 10 04 | u24 size | u16 control | u16 flags | u16 route | u16 request | u24 uncompressed
Chat headers and bodies are obfuscated; see decode_chat.
Connection strings are read but never returned to callers.
"""
import re
import struct
import zlib
from dataclasses import dataclass, field

CHAT_KEY = b'tmgbxdjfqavnrhewczksypluio'
CTRL_CHAT, CTRL_VOICE, CTRL_VIEWPORT, CTRL_SUMMARY = 1, 2, 3, 8
FLAG_ZLIB = 0x002
TRUESPEECH_FRAME = 256
TS_SAMPLE_RATE = 8000
TS_SAMPLES_PER_FRAME = 240 * 8

_IP_RE = re.compile(rb'(?<![\w.])\d{1,3}(?:\.\d{1,3}){3}(?![\w.])')


@dataclass
class Record:
    index: int
    offset: int
    ts: int
    control: int
    flags: int
    request: int
    uncompressed: int
    body: bytes


@dataclass
class ChatMessage:
    ts: int
    sender: str
    text: str
    date_text: str


@dataclass
class VoicePacket:
    ts: int
    frame: bytes


@dataclass
class ViewportRecord:
    index: int
    ts: int
    keyframe: bool
    ops: list


@dataclass
class Lecture:
    path: str
    name: str
    size: int
    duration_ms: int
    chats: list = field(default_factory=list)
    voices: list = field(default_factory=list)
    viewports: list = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    width: int = 0
    height: int = 0


def iter_records(data):
    """Yield Record objects. Stops at the first malformed record."""
    p = 0
    idx = 0
    n = len(data)
    while p + 24 <= n:
        ts = struct.unpack_from('<Q', data, p)[0]
        h = p + 8
        if data[h] != 0x10 or data[h + 1] != 0x04:
            return
        size = data[h + 2] | data[h + 3] << 8 | data[h + 4] << 16
        blen = size - 11
        end = h + 16 + blen
        if blen < 0 or end > n:
            return
        yield Record(
            index=idx, offset=p, ts=ts,
            control=struct.unpack_from('<H', data, h + 5)[0],
            flags=struct.unpack_from('<H', data, h + 7)[0],
            request=struct.unpack_from('<H', data, h + 11)[0],
            uncompressed=data[h + 13] | data[h + 14] << 8 | data[h + 15] << 16,
            body=data[h + 16:end],
        )
        p = end
        idx += 1


def decode_chat(rec):
    """Return ChatMessage or None. Body XOR with a 26-byte key starting at offset 5."""
    plain = bytes(x ^ CHAT_KEY[(5 + j) % 26] for j, x in enumerate(rec.body))
    if len(plain) < 2:
        return None
    count = struct.unpack_from('<H', plain, 0)[0]
    parts = plain[2:].split(b'\x00')
    if count < 4 or len(parts) < 4:
        return None
    date_text = parts[0].decode('utf-8', 'replace')
    sender = parts[1].decode('utf-8', 'replace')
    text = parts[3].decode('utf-8', 'replace')
    return ChatMessage(ts=rec.ts, sender=sender, text=text, date_text=date_text)


def decode_voice_frame(rec):
    """Return the 256-byte TrueSpeech frame of an audio voice record, or None."""
    b = rec.body
    if len(b) < 4 or b[0] != 0x01 or b[1] != 0x00:
        return None
    ln = struct.unpack_from('<H', b, 2)[0]
    payload = b[4 + ln:]
    if len(payload) != 17 + TRUESPEECH_FRAME:
        return None
    if payload[0] != 0x00 or payload[1] != 0x02:
        return None
    return payload[17:]


def parse_viewport_ops(body):
    """Yield viewport operation tuples from an uncompressed body."""
    p = 0
    n = len(body)
    while p < n:
        op = body[p]
        if op == 0:
            if p + 21 > n:
                return
            x, y, w, h, cnt = struct.unpack_from('<5I', body, p + 1)
            pix = body[p + 21:p + 21 + cnt]
            if len(pix) != cnt:
                return
            yield ('buffer', x, y, w, h, pix)
            p += 21 + cnt
        elif op == 2:
            if p + 1025 > n:
                return
            yield ('palette', body[p + 1:p + 1025])
            p += 1025
        elif op == 11:
            if p + 33 > n:
                return
            w, h, _, _, bpp = struct.unpack_from('<5I', body, p + 1)
            yield ('viewport', w, h, bpp)
            p += 33
        else:
            return


def viewport_body(rec):
    body = rec.body
    if rec.flags & FLAG_ZLIB:
        try:
            body = zlib.decompressobj().decompress(body)
        except zlib.error:
            return b''
    return body


def load_lecture(path):
    """Parse a whole .lrec file into a Lecture. Viewport ops are decoded lazily later."""
    import os
    with open(path, 'rb') as f:
        data = f.read()
    lec = Lecture(path=path, name=os.path.basename(path), size=len(data), duration_ms=0)
    last_ts = 0
    for rec in iter_records(data):
        last_ts = max(last_ts, rec.ts)
        if rec.control == CTRL_CHAT:
            msg = decode_chat(rec)
            if msg:
                lec.chats.append(msg)
        elif rec.control == CTRL_VOICE:
            fr = decode_voice_frame(rec)
            if fr is not None:
                lec.voices.append(VoicePacket(ts=rec.ts, frame=fr))
        elif rec.control == CTRL_VIEWPORT:
            lec.viewports.append(rec)
        elif rec.control == CTRL_SUMMARY:
            lec.summary = _parse_summary(rec.body)
    lec.duration_ms = last_ts
    for vrec in lec.viewports[:50]:
        for op in parse_viewport_ops(viewport_body(vrec)):
            if op[0] == 'viewport':
                lec.width, lec.height = op[1], op[2]
                break
        if lec.width:
            break
    return lec


def _parse_summary(body):
    if len(body) < 2:
        return {}
    count = struct.unpack_from('<H', body, 0)[0]
    parts = body[2:].split(b'\x00')
    vals = [p.decode('utf-8', 'replace') for p in parts[:count]]
    return {
        'records': vals[0] if len(vals) > 0 else '',
        'product': vals[2] if len(vals) > 2 else '',
        'version': vals[9] if len(vals) > 9 else '',
    }
