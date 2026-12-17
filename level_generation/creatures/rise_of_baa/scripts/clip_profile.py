#!/usr/bin/env python3
"""Print a clip's key layout and the height of its root/pelvis node over time (read only): interpolations, key times,
and per 0.1 s the pelvis translation, to judge a clip before reversing it (the zombies' and ghouls' rising clip).

    clip_profile.py <model.glb> <clip> [--node B_Pelvis]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('clip')
    ap.add_argument('--node', default='B_Pelvis')
    a = ap.parse_args()
    doc, binary = xt.read(a.glb)
    anim = next(x for x in doc['animations'] if x['name'] == a.clip)
    interps = {}
    inputs = set()
    for ch in anim['channels']:
        sm = anim['samplers'][ch['sampler']]
        interps[sm.get('interpolation', 'LINEAR')] = interps.get(sm.get('interpolation', 'LINEAR'), 0) + 1
        inputs.add(sm['input'])
    print(f'{a.clip}: {len(anim["channels"])} channels, interpolations {interps}, {len(inputs)} distinct key inputs')
    names = [n.get('name') for n in doc['nodes']]
    for ch in anim['channels']:
        if names[ch['target']['node']] == a.node and ch['target']['path'] == 'translation':
            sm = anim['samplers'][ch['sampler']]
            t = ar.accessor(doc, binary, sm['input']).reshape(-1)
            v = ar.accessor(doc, binary, sm['output']).reshape(len(t), -1)
            print(f'{a.node} translation: {len(t)} keys, {t[0]:.3f}..{t[-1]:.3f} s')
            for s in np.arange(0, t[-1] + 1e-6, 0.1):
                i = int(np.searchsorted(t, s))
                i = min(i, len(t) - 1)
                print(f'  {s:4.1f} s  {np.round(v[i], 3)}')


if __name__ == '__main__':
    main()
