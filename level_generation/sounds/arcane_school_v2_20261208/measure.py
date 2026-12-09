#!/usr/bin/env python3
"""The listen proxy: measure the old Arcane set (as the game played it), the engine's strongest spell sounds and
the new mixes, and write review/metrics.json and a text table (review/metrics.txt).

    python3 -I level_generation/sounds/arcane_school_v2_20261208/measure.py [--refs-only]

Measures per file: peak, punch (loudest 100 ms RMS), BS.1770 loudness (momentary max and gated integrated, LUFS),
crest factor (peak over the RMS of the part within 40 dB of the loudest), the energy below 60 / 200 Hz, seven band
shares, spectral centroid, tonality (the share of 150-6000 Hz energy in spectral peaks), key (the share of that
peak energy on the family's pitch classes D E G# A C#), chime (the same peak share at 1-8 kHz: bells and
chimes read high), attack (ms from 30 dB under the loudest to 3 dB under it), the tail (time from the loudest window
until it stays 40 dB down), stereo width (side over mid) and where the hit lands.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402

REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
# The engine's strongest spell sounds (spells.txt sound ids -> sounds.txt names -> files) and Magic Arrow's old pair.
REFERENCES = {
    'Meteor Shower (10080)': 'Meteor shower 1.wav',
    'Meteor Shower impact (10081)': '09metoershower03.wav',
    'Inferno (10090)': 'Inferno.wav',
    'Starburst (11100)': 'Starburst.wav',
    'Starburst impact (11101)': '22Starburst03.wav',
    'Armageddon (18090)': '9armageddon02.wav',
    'Incinerate (10100)': 'Incinerate.wav',
    'Sunray (17090)': 'sunray.wav',
    'Fireball (10050)': '06fireball01.wav',
    'Magic Arrow old cast (42775)': '35magicarrow01.wav',
    'Magic Arrow old impact (42776)': '35magicarrow03.wav',
}


def row(label, m):
    b = m['bands']
    return (f"{label:<34} {m['seconds']:5.2f}s {m['channels']}ch pk {m['peak_db']:5.1f} punch {m['punch_db']:5.1f} "
            f"Mmax {m['lufs_max_m']:5.1f} I {m['lufs_i']:5.1f} crest {m['crest_db']:4.1f} "
            f"<60 {m['sub_share']:.2f} <200 {m['low_share']:.2f} lm {b['lowmid']:.2f} mid {b['mid']:.2f} "
            f"pr {b['presence']:.2f} hi {b['high'] + b['air']:.3f} cen {m['centroid_hz']:5d} ton {m['tonality']:.2f} "
            f"key {m['key_share']:.2f} chime {m['chime']:.2f} att {m['attack_ms']:4d}ms tail {m['tail_s']:4.2f} "
            f"w {m['width']:.2f} hit {m['hit_s']:.2f}")


def main():
    refs_only = '--refs-only' in sys.argv
    result = {'references': {}, 'old': {}, 'new': {}}
    lines = ['# references (the engine\'s strongest spells, as installed)']
    for label, name in REFERENCES.items():
        m = al.measure(al.read(AUDIO / name))
        m['file'] = name
        result['references'][label] = m
        lines.append(row(label, m))
    old_dir = HERE / 'old_installed'
    new_dir = HERE / 'mix'
    names = sorted(p.stem for p in old_dir.glob('*.wav') if not p.stem.startswith('35'))
    names += [n for n in ('arcane_arrow_cast', 'arcane_arrow_impact') if n not in names]
    lines.append('')
    lines.append('# old (v1 as played: 22 050 Hz mono ADPCM) / new (mix/, 48 kHz)')
    for name in names:
        if (old_dir / f'{name}.wav').exists():
            m = al.measure(al.read(old_dir / f'{name}.wav'))
            result['old'][name] = m
            lines.append(row('old ' + name, m))
        if not refs_only and (new_dir / f'{name}.wav').exists():
            m = al.measure(al.read(new_dir / f'{name}.wav'))
            result['new'][name] = m
            lines.append(row('NEW ' + name, m))
    out = HERE / 'review'
    out.mkdir(exist_ok=True)
    (out / 'metrics.json').write_text(json.dumps(result, indent=1) + '\n')
    (out / 'metrics.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
