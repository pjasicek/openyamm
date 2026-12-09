#!/usr/bin/env python3
"""The listen proxy for v3: the six sounds as v2 installed them (old_installed/), the v3 mixes and their alternatives
(mix/, mix/alt/), the channel loop, the volley previews and a few engine spell sounds for reference; written to
review/metrics.json and review/metrics.txt.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/measure.py

Per file audiolib.measure (loudness as the loudest 400 ms as played, crest, bands, tonality, chime, attack, tail)
plus listen.describe (the envelope contour, the pitch glide, spectral flatness, crackle).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
import listen  # noqa: E402

REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
NAMES = ['arcane_arrow_cast', 'arcane_arrow_impact', 'arcane_missiles_charge', 'arcane_missile_launch',
         'arcane_missile_impact', 'arcane_power_draw', 'time_stop_cast']
REFERENCES = {'Fireball (10050)': '06fireball01.wav', 'Incinerate (10100)': 'Incinerate.wav',
              'Magic Arrow, MM original (35magicarrow01)': '35magicarrow01.wav',
              'Magic Arrow hit, MM original (35magicarrow03)': '35magicarrow03.wav',
              'Armageddon (18090)': '9armageddon02.wav', 'Inferno (10090)': 'Inferno.wav',
              'Time Stop loop, installed v2 (47016)': 'time_stop_loop.wav'}


def main():
    result = {'references': {}, 'old': {}, 'new': {}, 'alt': {}, 'extra': {}}
    lines = ['# references (engine sounds as installed)']
    for label, file in REFERENCES.items():
        m = listen.describe(al.read(AUDIO / file))
        m['file'] = file
        result['references'][label] = m
        lines.append(listen.line(label[:30], m))
    for name in NAMES:
        lines.append('')
        m = listen.describe(al.read(HERE / 'old_installed' / f'{name}.wav'))
        result['old'][name] = m
        lines.append(listen.line('v2 ' + name, m))
        m = listen.describe(al.read(HERE / 'mix' / f'{name}.wav'))
        result['new'][name] = m
        lines.append(listen.line('V3 ' + name, m))
        for path in sorted((HERE / 'mix' / 'alt').glob(f'{name}__*.wav')):
            m = listen.describe(al.read(path))
            result['alt'][path.stem] = m
            lines.append(listen.line('  alt ' + path.stem.split('__')[1], m))
    lines.append('')
    for stem in ('arcane_missiles_channel', 'volley_v2', 'volley_v3'):
        path = HERE / 'mix' / f'{stem}.wav'
        if path.exists():
            m = listen.describe(al.read(path))
            result['extra'][stem] = m
            lines.append(listen.line(stem, m))
    out = HERE / 'review'
    out.mkdir(exist_ok=True)
    (out / 'metrics.json').write_text(json.dumps(result, indent=1) + '\n')
    (out / 'metrics.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
