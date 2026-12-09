#!/usr/bin/env python3
"""Measure Time Stop's sync moments in the installed files (assets_dev/engine/audio), or in the files given: the
impact's onset (the sharpest rise of the 1 ms envelope over 5 ms, and the first millisecond within 15 dB of the
loudest), the loudest 5 ms and the loudest 20 ms after it.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/moments.py [file.wav...]

The cast's impact must start at 0.12 s (game/fx/TimeStopScreenEffect.h, TimeStopCastImpactSeconds); the end's
shatter stays at 0.55 s (TimeStopEndShatterSeconds).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402

AUDIO = HERE.parents[2] / 'assets_dev/engine/audio'


def moments(audio):
    env = np.array([al.db(v) for v in al.envelope(audio, 0.001)])
    rise = env[5:] - env[:-5]
    sharpest = (int(np.argmax(rise)) + 5) * 0.001
    first = float(np.argmax(env >= env.max() - 15.0)) * 0.001
    peak5 = float(np.argmax(al.envelope(audio, 0.005))) * 0.005
    begin = al.seconds(max(0.0, first - 0.005))
    peak20 = begin / al.RATE + al.peak_at(audio[begin:begin + al.seconds(0.3)], 0.02)
    return {'rise_end_s': round(sharpest, 3), 'rise_db': round(float(rise.max()), 1), 'onset_s': round(first, 3),
            'loudest_5ms_s': round(peak5, 3), 'loudest_20ms_s': round(peak20, 3),
            'seconds': round(len(audio) / al.RATE, 3)}


def main():
    paths = [Path(p) for p in sys.argv[1:]] or [AUDIO / 'time_stop_cast.wav', AUDIO / 'time_stop_end.wav']
    for path in paths:
        m = moments(al.read(path))
        print(f"{path.name}: onset {m['onset_s']:.3f} s (first ms within 15 dB of the loudest), sharpest rise ends "
              f"{m['rise_end_s']:.3f} s ({m['rise_db']} dB in 5 ms), loudest 5 ms at {m['loudest_5ms_s']:.3f} s, "
              f"loudest 20 ms at {m['loudest_20ms_s']:.2f} s, length {m['seconds']:.2f} s")


if __name__ == '__main__':
    main()
