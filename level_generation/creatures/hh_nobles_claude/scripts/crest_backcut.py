#!/usr/bin/env python3
"""V-C2b-court9 (lead ruling 20): Lord Xith's crest without the back arc of its ring. Every triangle of every LOD of
the fitted crest export with a corner more than CUT m behind the head centre (rest pose, Z-up world, +y = back; head
centre = mean of the body's B_Head-dominant vertices, as output/hesper_hive/V-C2/court/tools/crestcut.py measured it:
cut 0.0 keeps 64 % of LOD0, the side and front spikes) is dropped and the
primitive compacted (only the vertices the kept triangles use stay; every attribute and the indices rewritten; the gate
reads every POSITION, so dropped triangles' vertices must go too). Materials, textures and nodes are unchanged.

    crest_backcut.py <body glb> <crest glb> <out glb> [cut m, default 0.0]
"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_lancer_claude/scripts'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_noble_bosses_claude/scripts'))
from fistkit import Body, CI, rg  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

body_p, crest_p, out_p = sys.argv[1:4]
cut = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
b = Body(body_p); m = b.mesh
W0 = b.pose(None, [0.0])[0]; rest = b.skin(W0)
dom = m.joints[np.arange(len(m.joints)), m.weights.argmax(1)]
bone_of = np.array([b.glb.nodes[m.skin_nodes[j]].get('name', '') for j in range(len(m.skin_nodes))])[dom]
hc = rest[bone_of == 'B_Head'].mean(0)
Wh = W0[b.names['B_Head']] @ CI
cg = rg.Glb(crest_p)
g = Glb(crest_p)
seen = set()
for mm in [mm for mm in rg.load_meshes(cg) if '/colour' in mm.label]:
    qw = rg.transform(Wh, mm.rest)
    far = (qw[:, 1] - hc[1]) > cut
    mesh = g.doc['meshes'][mm.index]; off = 0
    for pi, p in enumerate(mesh['primitives']):
        idx = g.accessor(p['indices']).reshape(-1, 3).astype(np.int64)
        n_v = g.doc['accessors'][p['attributes']['POSITION']]['count']
        keep = ~far[off:off + n_v][idx].any(1); off += n_v
        kept = idx[keep]; used = np.unique(kept); remap = np.full(n_v, -1, np.int64); remap[used] = np.arange(len(used))
        for k, ai in list(p['attributes'].items()) + [('indices', p['indices'])]:
            assert ai not in seen, ('shared accessor', k, ai); seen.add(ai)
        for k, ai in p['attributes'].items():
            g.set_accessor(ai, g.accessor(ai)[used])
        g.set_accessor(p['indices'], remap[kept].reshape(-1))
        print(f'{mm.label} mesh {mm.index} prim {pi}: triangles {len(idx)} -> {len(kept)} '
              f'({100 * len(kept) / len(idx):.0f} % kept), vertices {n_v} -> {len(used)}')
g.save(out_p)
print('WROTE', out_p, 'cut', cut, 'head centre y', round(float(hc[1]), 3))
