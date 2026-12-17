#!/usr/bin/env python3
"""Build a family's review viewer from its pending row (work/row.json), with rise_of_baa/scripts/rob_review_viewer.py's
own build(). Two local differences:

- The shared script prefers the published row in viewer/families.json, which for a re-based family still names the
  base (`viewer_source`, from the flag); this passes the pending row instead.
- The shared focuses() lifts only the head focus by the row's head_lift ([clip, root node]: a hovering body's root
  offset). MM9's dragonfly hovers 0.85 above its bind pose in every clip, so the body shots framed only the tail; here
  every other focus (body, arms, shoulders, skirt, feet) is lifted by the same offset.

    viewer.py <family id>"""
import json
import sys
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'rise_of_baa' / 'scripts'))
import rob_review_viewer as rrv  # noqa: E402

shared_focuses = rrv.focuses


def lifted_focuses(doc, binary, head_lift=None):
    fx = shared_focuses(doc, binary, head_lift)
    if head_lift:
        plain = shared_focuses(doc, binary, None)
        offset = [a - b for a, b in zip(fx['head'][:3], plain['head'][:3])]
        for key, value in fx.items():
            if key != 'head':
                fx[key] = [round(v + o, 4) for v, o in zip(value[:3], offset)] + value[3:]
        print('focuses lifted by', [round(o, 4) for o in offset])
    return fx


rrv.focuses = lifted_focuses
for fid in sys.argv[1:]:
    row = json.loads((CREATURES / f'rob_{fid}_claude' / 'work' / 'row.json').read_text())
    if row.get('viewer_source'):
        raise SystemExit(f'{fid}: the pending row names a viewer_source')
    rrv.build(row)
