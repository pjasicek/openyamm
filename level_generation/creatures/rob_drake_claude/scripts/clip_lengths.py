"""Print each animation's length (max sampler input time) of a GLB.

    clip_lengths.py <model.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
for anim in doc.get('animations', []):
    t = max(doc['accessors'][s['input']].get('max', [0])[0] for s in anim['samplers'])
    print(f"{anim.get('name')}: {t:.3f} s")
