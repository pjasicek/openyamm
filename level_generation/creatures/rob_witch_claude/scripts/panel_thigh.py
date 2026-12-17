"""Skirt panels follow the nearer thigh part of the way (coordinator, 2026-12-11; v5/v3 had 26.5 % of the 272
pelvis/Skirt panel triangles bad in the attacks: rig_wi.py gave the panels a leg share rising to 0.5 at the knee and
holding it to the hem, on the calf below the knee, so the panel squashed across the knee line between thigh-led and
calf-led rows when a knee came up).

Part 6 vertices only (the skirt panels; parts from rob_witch_claude/work/head_tris.npz, the witch v5 mesh, which both
models share). Per vertex the leg share s(y), by rest height: 0 at the panels' top (--top), smoothstep up to --peak at
mid-thigh (half way between the hip and knee joints), held to the knee, then smoothstep down to --hem at the hem.
All of it goes to the thighs (no calf), split by side with a smoothstep over x in [-SIDE, SIDE] (the back's centre
follows both); the vertex's other weights (pelvis, spine at the waistband) are scaled to 1 - s. Seam copies share a
position and so get the same weights. Runs before skirt_settle.py, which then hands part of the new pelvis weight to
the Skirt joint for the corpse.
Usage: panel_thigh.py <in glb> <out glb> [--peak 0.5] [--hem 0.2] [--top 0.89] [--side 0.10]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--peak', type=float, default=0.5); ap.add_argument('--hem', type=float, default=0.2)
ap.add_argument('--top', type=float, default=0.89); ap.add_argument('--side', type=float, default=0.10)
ap.add_argument('--parts', default=str(Path(__file__).resolve().parents[2] / 'rob_witch_claude' / 'work' / 'head_tris.npz'))
a = ap.parse_args()
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
skin = doc['skins'][0]; jn = [names[j] for j in skin['joints']]
w0 = m.world({})
hip = w0[ni['Bip01 L Thigh']][1, 3]; knee = w0[ni['Bip01 L Calf']][1, 3]; mid = 0.5 * (hip + knee)
LEG = [jn.index(f'Bip01 {s} {k}') for s in 'LR' for k in ('Thigh', 'Calf', 'Foot', 'Toe0')]
TH = {s: jn.index(f'Bip01 {s} Thigh') for s in 'LR'}
D = np.load(a.parts)
C = D['p'].reshape(-1, 3); C = np.stack([C[:, 0], C[:, 2], -C[:, 1]], 1)     # Blender -> glTF rest
CP = np.repeat(D['part'], 3); tree = cKDTree(C)


def append_u16(values):
    values = np.ascontiguousarray(values, dtype=np.uint16)
    g.bin += b'\0' * (-len(g.bin) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': values.nbytes})
    g.bin += values.tobytes()
    doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5123,
                             'count': len(values), 'type': 'VEC4'})
    doc['buffers'][0]['byteLength'] = len(g.bin)
    return len(doc['accessors']) - 1


def sstep(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def share(y):
    hem_y = 0.0
    up = a.peak * sstep((a.top - y) / (a.top - mid))
    down = a.peak + (a.hem - a.peak) * sstep((knee - y) / (knee - hem_y))
    return np.where(y >= mid, up, np.where(y >= knee, a.peak, down))


done = 0
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        X = g.accessor(at['POSITION']).astype(float); J = g.accessor(at['JOINTS_0']).astype(np.int64)
        Wt = g.accessor(at['WEIGHTS_0']).astype(float); Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        d, k = tree.query(X)
        sel = np.nonzero((d < 1e-4) & (CP[k] == 6))[0]
        if not len(sel): continue
        s = share(X[sel, 1])
        r = sstep((X[sel, 0] + a.side) / (2 * a.side))       # glTF +x is her right (Bip01 R Thigh x > 0)
        for n, i in enumerate(sel):
            keep = {}
            for c in range(4):
                if Wt[i, c] > 0 and J[i, c] not in LEG:
                    keep[int(J[i, c])] = keep.get(int(J[i, c]), 0.0) + Wt[i, c]
            tot = sum(keep.values())
            new = {j: v / tot * (1 - s[n]) for j, v in keep.items()} if tot > 1e-9 else {}
            for side, f in (('L', 1 - r[n]), ('R', r[n])):
                if s[n] * f > 1e-4: new[TH[side]] = new.get(TH[side], 0.0) + s[n] * f
            items = sorted(new.items(), key=lambda kv: -kv[1])[:4]
            z = sum(v for _, v in items)
            J[i] = 0; Wt[i] = 0
            for c, (j, v) in enumerate(items):
                J[i, c] = j; Wt[i, c] = v / z
            done += 1
        at['JOINTS_0'] = append_u16(J)
        at['WEIGHTS_0'] = g.append_accessor(Wt.astype(np.float32), 'VEC4')
g.write(Path(a.dst))
print(f'PANEL thigh share: peak {a.peak} at y {mid:.3f}-{knee:.3f}, hem {a.hem}, top {a.top}; part-6 vertices {done}')
