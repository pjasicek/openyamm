#!/usr/bin/env python3
"""Print a sound's timeline (the listen proxy for its shape): per 100 ms window the RMS level (dBFS), the share below
200 Hz, the power-weighted centroid and the share above 3 kHz.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/timeline.py <file.wav> [window_s]
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402


def main():
    audio = al.read(sys.argv[1])
    window = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
    size = al.seconds(window)
    m = audio.mean(axis=1).astype(np.float64)
    freqs = np.fft.rfftfreq(size, 1.0 / al.RATE)
    for begin in range(0, len(m) - size + 1, size):
        part = m[begin:begin + size]
        power = np.abs(np.fft.rfft(part * np.hanning(size))) ** 2
        total = float(power.sum()) or 1e-18
        rms = al.db(float(np.sqrt(np.mean(part ** 2))))
        bar = '#' * max(0, int((rms + 50) / 1.5))
        print(f'{begin / al.RATE:5.2f}s {rms:6.1f} dB  <200 {power[freqs < 200].sum() / total:4.2f}  '
              f'>3k {power[freqs > 3000].sum() / total:4.2f}  cen {float((freqs * power).sum() / total):6.0f}  {bar}')


if __name__ == '__main__':
    main()
