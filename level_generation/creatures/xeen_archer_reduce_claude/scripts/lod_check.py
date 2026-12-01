#!/usr/bin/env python3
"""Every colour LOD and shadow LOD of a body GLB over every clip at 10 Hz: top and lowest point (rest and per clip),
the largest posed/rest area ratio of any face (stretched faces), and for static attachments the bounding box per LOD.
Usage: lod_check.py <glb> [<glb> ...]   (prints one block per file; compare installed and reduced)"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE / 'scripts'))
from glb_pose import Glb, Model  # noqa: E402
import bglbio as gb  # noqa: E402


def area(X, T):
    return np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1) / 2


for path in sys.argv[1:]:
    doc, b = gb.read(path); node = next(n for n in doc['nodes'] if 'mesh' in n)
    m0 = doc['meshes'][node['mesh']]; ex = m0.get('extras', {})
    levels = [('LOD0', node['mesh'])] + [(f'LOD{i + 1}', m) for i, m in enumerate(ex.get('openyamm_lods', []))] + \
             [(f'SH{i}', m) for i, m in enumerate(ex.get('openyamm_shadow_lods', []))]
    print('FILE', Path(path).name)
    if 'skin' not in node:
        for name, mi in levels:
            P = np.concatenate([gb.prims(doc, b, mi)[k]['POSITION'] for k in range(len(doc['meshes'][mi]['primitives']))]).astype(float)
            T = sum(len(p['T']) for p in gb.prims(doc, b, mi))
            print(f'  {name}: tris {T} bbox min {P.min(0).round(4).tolist()} max {P.max(0).round(4).tolist()}')
        continue
    model = Model(Glb(path)); skin = doc['skins'][0]
    jn = skin['joints']
    ibm = gb.acc(doc, b, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    poses = []
    for clip in model.clips:
        t1 = model.clip_times(clip)[-1]
        for t in np.append(np.arange(0, t1, 0.1), t1):
            w = model.world(model.sample(clip, t)); poses.append((clip, w[jn] @ ibm))
    for name, mi in levels:
        prims = gb.prims(doc, b, mi)
        P = np.concatenate([p['POSITION'] for p in prims]).astype(float)
        off = np.cumsum([0] + [len(p['POSITION']) for p in prims])
        T = np.concatenate([p['T'] + o for p, o in zip(prims, off)])
        J = np.concatenate([p['JOINTS_0'] for p in prims]).astype(int)
        W = np.concatenate([p['WEIGHTS_0'] for p in prims]).astype(float); W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
        H = np.c_[P, np.ones(len(P))]; a0 = np.maximum(area(P, T), 1e-12)
        low = {}; ratio = 0.0; worst = None
        for clip, pal in poses:
            M = np.einsum('vk,vkij->vij', W, pal[J]); X = np.einsum('vij,vj->vi', M, H)[:, :3]
            low[clip] = min(low.get(clip, 9), float(X[:, 1].min()))
            r = area(X, T) / a0; k = int(r.argmax())
            if r[k] > ratio and a0[k] > 1e-7:
                ratio, worst = float(r[k]), clip
        print(f'  {name}: tris {len(T)} top {P[:, 1].max():.4f} rest low {P[:, 1].min():.4f} max area ratio {ratio:.2f} ({worst}) '
              f'lowest cm ' + ' '.join(f'{c}:{v * 100:.1f}' for c, v in low.items()))
