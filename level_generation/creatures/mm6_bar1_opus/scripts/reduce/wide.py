"""wide.py <glb>: the frames of each clip with the widest and the highest reach (hands included), to choose the frames for film.py"""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb
g = Glb(sys.argv[1]); p = next(m for m in g.d['meshes'] if m['name'] == 'Barbarian_LOD3')['primitives'][0]; a = p['attributes']; X = np.c_[g.acc(a['POSITION']).astype(float), np.ones(g.acc(a['POSITION']).shape[0])]; J = g.acc(a['JOINTS_0']).astype(int); W = g.acc(a['WEIGHTS_0']).astype(float); W /= W.sum(1, keepdims=True)
for an in g.d['animations']:
    r = []
    for f in range(int(round(g.end(an['name']) * 30)) + 1): V = np.einsum('vk,vkab,vb->va', W, g.pose(g.frame(an['name'], f / 30))[0][J][:, :, :3], X); r.append(np.ptp(V, axis=0))
    r = np.array(r); print(an['name'], len(r), 'widest x', [int(i) for i in np.argsort(-r[:, 0])[:3]], 'z', [int(i) for i in np.argsort(-r[:, 2])[:3]], 'high', [int(i) for i in np.argsort(-r[:, 1])[:3]], r.max(0).round(2))
