#!/usr/bin/env python3
"""Print every clip's length in seconds (largest sampler input time). Read only.

    clip_lengths.py <model.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402

doc, _ = xt.read(sys.argv[1])
for anim in doc.get('animations', []):
    end = max(doc['accessors'][s['input']].get('max', [0])[0] for s in anim['samplers'])
    print(f'{anim.get("name")}: {end:.3f} s')
