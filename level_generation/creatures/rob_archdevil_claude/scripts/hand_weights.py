#!/usr/bin/env python3
"""Thumb-web fold: the MPFB hand graft left vertex pairs 1-3 mm apart with unlike weights (e.g. Hand 0.67 against
Thumb2 0.70 at the left thumb base); MM9's thumb curl then stretches that edge 6-9x (run_gates hand_stretch_max,
Fidget/Taunt/Block). Every hand vertex (Hand, Thumb..Pinky, Finger weights >= 0.5) closer than RADIUS to a hand
vertex at another position gets the mean skin of its cluster (top four influences, renormalised). Coincident copies
(UV seams) already agree. Writes the GLB with only the skinned primitives' JOINTS_0/WEIGHTS_0 bytes changed.
Args: <in glb> <out glb> [radius m, default 0.003]"""
import sys
import numpy as np
from pygltflib import GLTF2
from scipy.spatial import cKDTree
IN, OUT = sys.argv[1], sys.argv[2]; RADIUS = float(sys.argv[3]) if len(sys.argv) > 3 else 0.003
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())
names = [n.name or '' for n in g.nodes]
DT = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}


def view(ai):
    a = g.accessors[ai]; bv = g.bufferViews[a.bufferView]; dt = np.dtype(DT[a.componentType])
    n = {'VEC4': 4, 'VEC3': 3}[a.type]; off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    stride = bv.byteStride or n * dt.itemsize
    assert stride == n * dt.itemsize, 'interleaved accessor'
    arr = np.frombuffer(bytes(blob[off:off + a.count * stride]), dt).reshape(a.count, n).copy()
    return arr, off, a


done = set(); report = []
for mi, mesh in enumerate(g.meshes):
    for prim in mesh.primitives:
        at = prim.attributes
        if at.JOINTS_0 is None or at.WEIGHTS_0 is None or at.JOINTS_0 in done: continue
        done.add(at.JOINTS_0)
        skin = next(s for n, s in ((n, g.skins[n.skin]) for n in g.nodes if n.mesh == mi and n.skin is not None))
        jn = [names[j] for j in skin.joints]
        P, _, _ = view(at.POSITION); J, jo, ja = view(at.JOINTS_0); Wr, wo, wa = view(at.WEIGHTS_0)
        W = Wr.astype(float) / (255.0 if wa.componentType == 5121 else 65535.0 if wa.componentType == 5123 else 1.0)
        handj = np.array([any(k in nm for k in (' Hand', ' Thumb', ' Index', ' Middle', ' Ring', ' Pinky', ' Finger')) for nm in jn])
        hw = (W * handj[J]).sum(1); hand = np.nonzero(hw >= 0.5)[0]
        if not len(hand): continue
        tree = cKDTree(P[hand]); changed = 0; J0, W0 = J.copy(), W.copy()
        for i, nb in enumerate(tree.query_ball_point(P[hand], RADIUS)):
            v = hand[i]; grp = hand[nb]
            if len(np.unique(np.round(P[grp], 5), axis=0)) < 2: continue
            acc = {}
            for u in grp:
                for j, w in zip(J0[u], W0[u]):
                    if w > 0: acc[int(j)] = acc.get(int(j), 0) + w / len(grp)
            top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; s = sum(w for _, w in top)
            J[v] = [j for j, _ in top] + [0] * (4 - len(top)); W[v] = [w / s for _, w in top] + [0] * (4 - len(top))
            changed += 1
        blob[jo:jo + J.nbytes] = J.astype(J.dtype).tobytes()
        scale = 255.0 if wa.componentType == 5121 else 65535.0 if wa.componentType == 5123 else 1.0
        Wout = (np.round(W * scale) if scale > 1 else W).astype(Wr.dtype)
        blob[wo:wo + Wout.nbytes] = Wout.tobytes()
        report.append((mesh.name, len(hand), changed))
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('HANDWEIGHTS', report)
