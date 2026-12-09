#!/usr/bin/env python3
"""Find the Time Stop sync moments in the installed files (for lane V's visuals): the sharpest rise of the 5 ms
envelope (the onset of the creation's impact, of the shatter) and the loudest 20 ms after it.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/moments.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402

AUDIO = HERE.parents[2] / 'assets_dev/engine/audio'


def main():
    for name in ('time_stop_cast', 'time_stop_end'):
        audio = al.read(AUDIO / f'{name}.wav')
        env = np.array([al.db(v) for v in al.envelope(audio, 0.005)])
        rise = env[4:] - env[:-4]                       # over 20 ms
        onset = (int(np.argmax(rise)) + 2) * 0.005
        peak = onset + al.peak_at(audio[al.seconds(onset):al.seconds(onset + 0.3)], 0.02)
        print(f'{name}: onset {onset:.3f} s (a {rise.max():.1f} dB jump in 20 ms), loudest 20 ms at {peak:.2f} s, '
              f'length {len(audio) / al.RATE:.2f} s')


if __name__ == '__main__':
    main()
