#!/usr/bin/env python3
"""Lane B3: where a layout's fragment surface sits (orchestrator's check, 2026-12-12). Fragments = UV islands under 8
triangles (texture_quality.py's definition). A triangle is "on a fold" when a welded-edge neighbour's normal turns more
than 90 deg from its own (thin sharp parts: teeth, horns, spikes, crest tips). Reports, for fragment triangles and for
the rest: count, area and the share on folds; plus fragment area by dominant joint and by the piece's size.
Usage: b3_fragment_folds.py <family> <texpass json> <layout npz>"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import texture_quality as TQ  # noqa: E402

fam, cfg_name, lay_path = sys.argv[1:4]
P = CREATURES / f'rob_{fam}_claude'
cfg = json.loads((P / cfg_name).read_text())
d = np.load(P / cfg.get('before', 'work/lod0_before.npz'), allow_pickle=True)
lay = np.load(lay_path)
tri, pos, weld = d['tri'], d['pos'], d['weld']
assert (lay['tri'] == tri).all()
uv, xyz = lay['uv'], lay['xyz']
isl = TQ.islands(uv, xyz)
_, inv, cnt = np.unique(isl, return_inverse=True, return_counts=True)
frag = cnt[inv.ravel()] < 8
n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
area = np.linalg.norm(n, axis=1) / 2
n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
wt = weld[tri]
e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
e.sort(1)
f = np.tile(np.arange(len(wt)), 3)
order = np.lexsort((e[:, 1], e[:, 0]))
e, f = e[order], f[order]
same = (e[1:] == e[:-1]).all(1)
a, b = f[:-1][same], f[1:][same]
sharp = (n[a] * n[b]).sum(1) < 0.0          # normals more than 90 deg apart
fold = np.zeros(len(tri), bool)
fold[a[sharp]] = True
fold[b[sharp]] = True
names = [str(x) for x in d['joint_names']]
dom = d['joints'][np.arange(len(pos)), np.argmax(d['weights'], 1)]
tri_joint = np.array([Counter(dom[t]).most_common(1)[0][0] for t in tri])
out = {}
for label, sel in (('fragments', frag), ('rest', ~frag)):
    out[label] = {'tris': int(sel.sum()), 'area_share_pct': round(100 * area[sel].sum() / area.sum(), 2),
                  'on_fold_pct_of_tris': round(100 * (fold & sel).sum() / max(sel.sum(), 1), 1),
                  'on_fold_pct_of_area': round(100 * area[fold & sel].sum() / max(area[sel].sum(), 1e-12), 1)}
by_joint = Counter()
for j, ar in zip(tri_joint[frag], area[frag]):
    by_joint[names[j]] += ar
out['fragment_area_by_joint_pct'] = {k: round(100 * v / area[frag].sum(), 1) for k, v in by_joint.most_common(8)}
# fragment triangles: broad (not on a fold, and its 8-tri island lies flat: island normal spread < 45 deg)
broad = []
for i in np.unique(inv.ravel()[frag]):
    faces = np.nonzero(inv.ravel() == i)[0]
    mean_n = (n[faces] * area[faces, None]).sum(0)
    mean_n /= max(np.linalg.norm(mean_n), 1e-15)
    if not fold[faces].any() and (n[faces] @ mean_n).min() > np.cos(np.radians(45)):
        broad.extend(faces.tolist())
broad = np.array(broad, int)
out['broad_fragment_area_pct_of_surface'] = round(100 * area[broad].sum() / area.sum(), 2) if len(broad) else 0.0
out['broad_fragment_centroid_y_range'] = (np.percentile(xyz[broad].mean(1)[:, 1], [5, 50, 95]).round(3).tolist()
                                          if len(broad) else [])
print(json.dumps(out, indent=1))
