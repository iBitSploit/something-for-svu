"""Builds the voice timeline: TrueSpeech frames -> 8 kHz int16 PCM placed at their timestamps."""
import struct
import subprocess

import numpy as np

from .parser import TS_SAMPLE_RATE, TS_SAMPLES_PER_FRAME

FRAME_MS = TS_SAMPLES_PER_FRAME * 1000 // TS_SAMPLE_RATE
GAP_TOLERANCE_MS = 400


def _truespeech_wav(frames: bytes) -> bytes:
    """Wrap raw TrueSpeech frames in a WAV container so ffmpeg can demux them."""
    fmt = struct.pack('<HHIIHHHH', 0x22, 1, TS_SAMPLE_RATE, 1067, 32, 0, 2, 240)
    fmt_chunk = b'fmt ' + struct.pack('<I', len(fmt)) + fmt
    data_chunk = b'data' + struct.pack('<I', len(frames)) + frames
    riff = b'WAVE' + fmt_chunk + data_chunk
    return b'RIFF' + struct.pack('<I', len(riff)) + riff


def decode_run(frames: bytes) -> np.ndarray:
    """Decode consecutive TrueSpeech frames to 8 kHz int16 mono."""
    wav = _truespeech_wav(frames)
    proc = subprocess.run(
        ['ffmpeg', '-v', 'error', '-nostdin', '-f', 'wav', '-i', 'pipe:0',
         '-f', 's16le', '-ac', '1', '-ar', str(TS_SAMPLE_RATE), 'pipe:1'],
        input=wav, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0 or not proc.stdout:
        return np.zeros(0, dtype=np.int16)
    return np.frombuffer(proc.stdout, dtype='<i2').copy()


def build_voice_timeline(voices, duration_ms: int, progress=None) -> np.ndarray:
    """Return an 8 kHz int16 array covering the whole recording."""
    total = int(duration_ms * TS_SAMPLE_RATE / 1000) + TS_SAMPLES_PER_FRAME + 1
    out = np.zeros(total, dtype=np.float32)
    if not voices:
        return out.astype(np.int16)
    runs = []
    start = 0
    for i in range(1, len(voices) + 1):
        if i == len(voices) or voices[i].ts - voices[i - 1].ts > GAP_TOLERANCE_MS:
            runs.append((start, i))
            start = i
    for k, (a, b) in enumerate(runs):
        frames = b''.join(v.frame for v in voices[a:b])
        pcm = decode_run(frames).astype(np.float32)
        pos = int(voices[a].ts * TS_SAMPLE_RATE / 1000)
        n = min(len(pcm), total - pos)
        if n > 0:
            out[pos:pos + n] = pcm[:n]
        if progress:
            progress(k + 1, len(runs))
    return _normalize(out)


def _normalize(x: np.ndarray) -> np.ndarray:
    """Peak-normalize to about 0.8 of full scale, with a soft knee above 0.8."""
    peak = float(np.max(np.abs(x))) if x.size else 0.0
    if peak < 1.0:
        return x.astype(np.int16)
    gain = 0.8 * 32767.0 / peak
    y = x * gain
    knee = 0.8 * 32767.0
    over = np.abs(y) > knee
    if over.any():
        y[over] = np.sign(y[over]) * (knee + (32767.0 - knee) * np.tanh((np.abs(y[over]) - knee) / (32767.0 - knee)))
    return np.clip(y, -32767, 32767).astype(np.int16)
