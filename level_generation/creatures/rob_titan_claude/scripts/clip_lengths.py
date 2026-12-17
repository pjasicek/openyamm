"""Print each animation's length in seconds (max sampler input). Read only.

    clip_lengths.py <model.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402

doc, _ = xt.read(sys.argv[1])
for anim in doc.get('animations', []):
    t = max(float(doc['accessors'][s['input']]['max'][0]) for s in anim['samplers'])
    print(f'{anim["name"]}: {t:.3f} s')
