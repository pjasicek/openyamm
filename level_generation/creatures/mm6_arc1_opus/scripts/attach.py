"""Bow and arrow as triangles in their own node frame (they are attachments on the nodes Bow and Arrow) -> work/bow.npz, work/arrow.npz. Args: name=glb"""
import sys, numpy as np
from pathlib import Path
from pygltflib import GLTF2
P = Path(__file__).resolve().parents[1]
def acc(g, i):
    a = g.accessors[i]; b = g.bufferViews[a.bufferView]; dt = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a.componentType]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a.type]; s = b.byteStride or n * np.dtype(dt).itemsize
    return np.ndarray((a.count, n), dt, g.binary_blob(), (b.byteOffset or 0) + (a.byteOffset or 0), (s, np.dtype(dt).itemsize)).copy()
for a in sys.argv[1:]:
    k, f = a.split('='); g = GLTF2().load(f); print(k, [(n.name, n.mesh, n.translation, n.rotation, n.scale) for n in g.nodes][:6]); m = g.meshes[0]; V, F = [], []; b = 0
    for p in m.primitives: v = acc(g, p.attributes.POSITION); V.append(v); F.append(acc(g, p.indices).reshape(-1, 3).astype(int) + b); b += len(v)
    V, F = np.concatenate(V), np.concatenate(F); print(V.min(0), V.max(0), len(F))
    for z in np.linspace(V[:, 2].min(), V[:, 2].max(), 15): q = V[np.abs(V[:, 2] - z) < .02]; print(round(z, 3), q.min(0)[:2].round(3), q.max(0)[:2].round(3)) if len(q) else None
    np.savez(P / f'work/{k}.npz', v=V, f=F)
