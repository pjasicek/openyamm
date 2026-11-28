#!/usr/bin/env python3
"""Hesper implants (hh_implant_fit, hh_implant_remove): finish every processed take for the game and the review page.

Run after `tools/run_elevenlabs.sh process level_generation/sounds/hh_implants/jobs.yml`. Per take (out/<job>/vN.wav):
trim the lead-in below -45 dB under the peak, cut the tail where it stays 42 dB under the peak, cap the length (fit
1.5 s, remove 1.2 s), 3 ms fade in and 80 ms fade out, then level the loudest 400 ms (K-weighted, measure.py) to
TARGET_LUFS with the tool's look-ahead limiter holding the peak at -1 dBFS. Writes finished/<job>_vN.wav,
finished.yml (metrics) and the two picks as final/<name>.wav (install.yml points at those)."""
import importlib.util
import wave
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location('elevenlabs_gen', REPO / 'tools/audio/elevenlabs_gen.py')
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
spec = importlib.util.spec_from_file_location('measure', HERE / 'measure.py')
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)

RATE = gen.SAMPLE_RATE
# The game's UI and item sounds play at -17.5 (error) to -24.7 (pickup) LUFS over their loudest 400 ms, the evolve
# sound hh_implant_evolve at -13.7: the implant sounds sit at the loud end of the UI sounds, under the rarer evolve.
TARGET_LUFS = -17.5
CEILING_DB = -1.0
MAX_SECONDS = {'hh_implant_fit': 1.5, 'hh_implant_remove': 1.2}
# The installed takes (see the review page, output/hesper_hive/review/implant_sounds/).
PICKS = {'hh_implant_fit': 'hh_implant_fit_c/v2.wav', 'hh_implant_remove': 'hh_implant_remove_a/v1.wav'}


def read(path):
    with wave.open(str(path)) as stream:
        data = np.frombuffer(stream.readframes(stream.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
        return data.reshape(-1, stream.getnchannels()).mean(axis=1)


def envelope_db(x, window):
    frames = len(x) // window
    blocks = x[:frames * window].reshape(frames, window)
    return 20 * np.log10(np.sqrt((blocks ** 2).mean(axis=1)) + 1e-12)


def shape(x, max_seconds):
    window = int(0.01 * RATE)
    env = envelope_db(x, window)
    top = env.max()
    loud = np.nonzero(env > top - 45)[0]
    start = max(0, loud[0] * window - int(0.003 * RATE))
    held = np.nonzero(env > top - 42)[0]
    end = min(len(x), (held[-1] + 1) * window + int(0.03 * RATE), start + int(max_seconds * RATE))
    x = x[start:end].copy()
    fade_in, fade_out = int(0.003 * RATE), min(len(x) // 3, int(0.08 * RATE))
    x[:fade_in] *= np.linspace(0, 1, fade_in)
    x[-fade_out:] *= np.cos(np.linspace(0, np.pi / 2, fade_out)) ** 2
    return x


def level(x):
    ceiling = 10 ** (CEILING_DB / 20)
    x = x / (np.max(np.abs(x)) or 1.0) * ceiling
    for _ in range(8):
        loudness = momentary(x)
        if abs(loudness - TARGET_LUFS) < 0.1:
            break
        x = x * 10 ** ((TARGET_LUFS - loudness) / 20)
        if np.max(np.abs(x)) > ceiling:
            limited, _ = gen.limit(x[:, None], ceiling)
            x = limited[:, 0]
    return x


def momentary(x):
    return -0.691 + 10 * np.log10(measure.windowed_max(measure.k_weight(x) ** 2, 0.4) + 1e-12)


def write(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    with wave.open(str(temporary), 'wb') as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(RATE)
        stream.writeframes((np.clip(x, -1, 1) * 32767).round().astype('<i2').tobytes())
    temporary.replace(path)


def main():
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']
    report = {}
    for job in jobs:
        sound = job['id'].rsplit('_', 1)[0]
        for take in sorted((HERE / 'out' / job['id']).glob('v*.wav')):
            raw = read(take)
            finished = level(shape(raw, MAX_SECONDS[sound]))
            target = HERE / 'finished' / f"{job['id']}_{take.stem}.wav"
            write(target, finished)
            key = f"{job['id']}/{take.name}"
            report[key] = {'raw': measure.measure(take), 'finished': measure.measure(target)}
            for name, pick in PICKS.items():
                if pick == key:
                    write(HERE / 'final' / f'{name}.wav', finished)
    (HERE / 'finished.yml').write_text(
        '# Written by finish.py: every take before (raw) and after trimming, fading and levelling (finished).\n'
        + yaml.safe_dump({'target_lufs': TARGET_LUFS, 'picks': PICKS, 'takes': report}, sort_keys=False))
    for key, row in report.items():
        f = row['finished']
        print(f"{key:<30} {row['raw']['seconds']:5.2f} -> {f['seconds']:5.2f} s  peak {f['peak_db']:5.1f}  "
              f"M-max {f['momentary_lufs']:5.1f}")


if __name__ == '__main__':
    main()
