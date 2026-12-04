"""Folder library: finds .lrec files and reads cheap metadata (duration) without decoding media."""
import os
import re

from .parser import iter_records


def find_lectures(folder):
    """Return sorted absolute paths of .lrec files directly inside folder."""
    if not folder or not os.path.isdir(folder):
        return []
    names = [n for n in os.listdir(folder) if n.lower().endswith('.lrec')]
    return [os.path.join(folder, n) for n in sorted(names, key=str.lower)]


def quick_duration_ms(path):
    """Duration from the last record timestamp (reads the file once, no decoding)."""
    with open(path, 'rb') as f:
        data = f.read()
    last = 0
    for rec in iter_records(data):
        if rec.ts > last:
            last = rec.ts
    return last


_CODE_RE = re.compile(r'_([A-Z]{3}\d{3})_')
_STAMP_RE = re.compile(r'_(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})\d*')


def display_title(path):
    """Readable name from the file name, e.g. 'GDE101  ·  2026-10-05 15:52'."""
    base = '_' + os.path.splitext(os.path.basename(path))[0] + '_'
    code = _CODE_RE.search(base)
    stamp = _STAMP_RE.search(base)
    text = code.group(1) if code else os.path.splitext(os.path.basename(path))[0]
    if stamp:
        y, mo, d, h, mi = stamp.groups()
        text += '  ·  %s-%s-%s %s:%s' % (y, mo, d, h, mi)
    return text


def short_title(path):
    """Header title: recording code and date, e.g. 'GDE101 · 2026-10-05'."""
    full = display_title(path)
    return full.split('  ·  ')[0] + ('  ·  ' + full.split('  ·  ')[1].split(' ')[0] if '  ·  ' in full else '')


def fmt_clock(ms):
    s = max(0, int(ms // 1000))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return '%d:%02d:%02d' % (h, m, sec) if h else '%02d:%02d' % (m, sec)
