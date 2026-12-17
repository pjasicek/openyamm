#!/usr/bin/env python3
"""One-off edit of rob_review_viewer.py (lane L8, batch 3; worker W2's findings on the roc and drake):
- an upright body with no points in the head column (the roc's spread wings) falls back to the front quarter of the
  body near the middle, instead of failing in np.percentile;
- a row may name "head_lift": [clip, root node], the clip's first root translation key minus the node's rest
  translation is added to the head focus (Fly clips lift the body above its bind pose: roc 0.26, drake 0.32).
Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'rob_review_viewer.py'
t = p.read_text()
old = """        col = pts[(np.abs(pts[:, 0] - c[0]) < 0.08 * size) & (pts[:, 2] > c[2]) & (pts[:, 1] > lo[1] + 0.6 * h)]
        head = col[col[:, 1] > np.percentile(col[:, 1], 60)].mean(0)
        head_distance = size * 0.8
"""
new = """        col = pts[(np.abs(pts[:, 0] - c[0]) < 0.08 * size) & (pts[:, 2] > c[2]) & (pts[:, 1] > lo[1] + 0.6 * h)]
        if len(col):
            head = col[col[:, 1] > np.percentile(col[:, 1], 60)].mean(0)
            head_distance = size * 0.8
        else:  # nothing above the middle in the centre column (a bird with spread wings): the body's front quarter
            head = pts[(pts[:, 2] > hi[2] - 0.25 * (hi[2] - lo[2])) & (np.abs(pts[:, 0] - c[0]) < 0.08 * size)].mean(0)
            head_distance = size * 0.45
    if head_lift:
        clip = next((a for a in doc.get('animations', []) if a.get('name') == head_lift[0]), None)
        for ch in (clip or {}).get('channels', []):
            node = doc['nodes'][ch['target']['node']]
            if ch['target']['path'] == 'translation' and node.get('name') == head_lift[1]:
                key0 = accessor(doc, binary, clip['samplers'][ch['sampler']]['output'])[0]
                head = head + (np.asarray(key0) - np.asarray(node.get('translation', [0, 0, 0])))
"""
assert old in t
t = t.replace(old, new, 1)
t = t.replace('def focuses(doc, binary):\n    """Camera focuses [x, y, z, distance] from the bind-pose bounds of the scene\'s skinned mesh (LOD0)."""',
              'def focuses(doc, binary, head_lift=None):\n    """Camera focuses [x, y, z, distance] from the bind-pose bounds of the scene\'s skinned mesh (LOD0); '
              'head_lift\n    [clip, root node] adds that clip\'s first root offset to the head (a hovering Fly clip)."""', 1)
assert 'head_lift=None' in t
old = "    fx = focuses(doc, binary)\n"
assert old in t
t = t.replace(old, "    fx = focuses(doc, binary, row.get('head_lift'))\n", 1)
tmp = p.with_name('.rob_review_viewer.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
