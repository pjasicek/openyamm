#!/usr/bin/env python3
"""Loudness of short one-shots: duration, sample peak, loudest 400 ms (BS.1770 K-weighted momentary maximum, LUFS)
and the loudest 100 ms RMS (dBFS, the tool's punch). `python3 measure.py <wav>...` prints a row per file."""
import subprocess
import sys

import numpy as np
from scipy.signal import lfilter

RATE = 48000


def read(path):
    # ffmpeg decodes any WAV (the engine's MM recordings are IMA ADPCM) to mono float at 48 kHz.
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


def k_weight(x):
    # BS.1770 pre-filter (high shelf) and RLB high-pass at 48 kHz.
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x)
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], x)


def windowed_max(power, seconds):
    size = int(seconds * RATE)
    padded = np.concatenate([[0.0], power, np.zeros(size)])
    total = np.cumsum(padded)
    return float((total[size:] - total[:-size]).max() / size)


def measure(path):
    x = read(path)
    peak = float(np.max(np.abs(x))) or 1e-9
    momentary = -0.691 + 10 * np.log10(windowed_max(k_weight(x) ** 2, 0.4) + 1e-12)
    punch = 10 * np.log10(windowed_max(x ** 2, 0.1) + 1e-12)
    return {'seconds': round(len(x) / RATE, 3), 'peak_db': round(float(20 * np.log10(peak)), 1),
            'momentary_lufs': round(float(momentary), 1), 'punch_db': round(float(punch), 1)}


if __name__ == '__main__':
    for name in sys.argv[1:]:
        m = measure(name)
        print(f"{m['seconds']:6.3f} s  peak {m['peak_db']:6.1f}  M-max {m['momentary_lufs']:6.1f} LUFS  "
              f"punch {m['punch_db']:6.1f}  {name}")
