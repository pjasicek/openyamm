#!/usr/bin/env python3
"""Removal takes must die away (the user's note on prompt C, 2026-11-26): on the finished take the loudest 50 ms
starts in the first 40 % of it, nothing after that 40 % comes within 3 dB of it, the 100 ms before the 80 ms fade-out sits at least 20 dB under that peak, and the
processed take (before trimming) does not end on a loud frame (its last 50 ms at least 20 dB under the peak).
`python3 decay_gate.py <job/vN.wav>...` prints the curve (50 ms RMS, dB under the peak) and the verdict."""
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RATE = 48000


def read(path):
    with wave.open(str(path)) as stream:
        return np.frombuffer(stream.readframes(stream.getnframes()), dtype='<i2').astype(np.float64) / 32768.0


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def gate(key):
    job, take = key.split('/')
    finished = read(HERE / 'finished' / f'{job}_{Path(take).stem}.wav')
    processed = read(HERE / 'out' / job / take)
    step = int(0.05 * RATE)
    curve = np.array([rms_db(finished[i:i + step]) for i in range(0, len(finished) - step + 1, step // 2)])
    peak_index = int(np.argmax(curve))
    peak = curve[peak_index]
    peak_at = peak_index * (step // 2) / len(finished)
    fade = int(0.08 * RATE)
    tail = rms_db(finished[-fade - int(0.1 * RATE):-fade]) - peak
    processed_peak = max(rms_db(processed[i:i + step]) for i in range(0, len(processed) - step + 1, step // 2))
    end = rms_db(processed[-step:]) - processed_peak
    late = curve[int(np.ceil(0.40 * len(finished) / (step // 2))):]
    late_db = (late.max() - peak) if len(late) else -99.0
    passed = peak_at <= 0.40 and late_db <= -3 and tail <= -20 and end <= -20
    print(f"{key}: {len(finished) / RATE:.2f} s, peak at {peak_at:.0%}, tail {tail:.1f} dB, processed end "
          f"{end:.1f} dB, loudest after 40 % {late_db:.1f} dB -> {'PASS' if passed else 'FAIL'}")
    print('   ' + ' '.join(f'{value - peak:4.0f}' for value in curve[::2]))
    return passed


if __name__ == '__main__':
    results = [gate(key) for key in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
