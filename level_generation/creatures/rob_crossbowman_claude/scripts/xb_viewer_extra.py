#!/usr/bin/env python3
"""Crossbowman (lane L6b): rob_review_viewer.py attaches one prop per tier (row.json "prop": the crossbow on Bow);
this adds the tier's other attachments (xb_viewer.py TIERS: helmets on B_Head, B's shield on Socket_Shield, or on
B_Spine2 for a body built before the corpse fix, C's plates on
the clavicles) to review/viewer/rob_crossbowman_<t>_<kind>.glb (kind: candidate, or installed when the viewer was
built from the installed copy) with the same attach_prop, and rewrites the manifest's sha256 and cache-busting urls.
Run right after rob_review_viewer.py crossbowman.
Usage: xb_viewer_extra.py [installed]"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
import xb_viewer as xv  # noqa: E402
from glb_pose import Glb  # noqa: E402

V = HERE / 'review' / 'viewer'
KIND = sys.argv[1] if len(sys.argv) > 1 else 'candidate'
man = json.loads((V / 'manifest.json').read_text())
for t in 'abc':
    out = V / f'rob_crossbowman_{t}_{KIND}.glb'
    extra = [(p, j) for p, j in xv.attachments(t) if 'crossbow.glb' not in p.name]
    names = [n.get('name') for n in Glb(out).json['nodes']]
    # a body from before the corpse fix (lane F2) has no Socket_Shield: the shield sits on B_Spine2 there
    extra = [(p, 'B_Spine2' if j == 'Socket_Shield' and j not in names else j) for p, j in extra]
    for p, j in extra:
        xv.rv.attach_prop(out, p, j)
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    for m in man['models']:
        if m['id'] == f'rob_crossbowman_{t}_{KIND}':
            m['sha256'] = h
            m['url'] = f'{out.name}?v={h[:12]}'
            m['attachments'] = ['rob_crossbowman_crossbow.glb'] + [p.name for p, _ in extra]
    print('EXTRA', out.name, [p.name for p, _ in extra], h[:12])
first = man['models'][0]
man['model'], man['model_sha256'] = first['url'], first['sha256']
(V / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
print('MANIFEST updated')
