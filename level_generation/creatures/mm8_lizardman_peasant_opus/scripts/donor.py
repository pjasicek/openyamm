"""Samples the clips of a GLB at 30 fps as world matrices in Blender axes: donor.py <glb> <out.npz> [clip,clip]. The installed GLB also gives mesh and weights.
Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
R = Path(__file__).resolve().parents[4]; a = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(R / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
g = GLTF2().load(a[0]); only = a[2].split(',') if len(a) > 2 and a[2] else None; N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); js = list(g.skins[0].joints); names = [N[j].name for j in js]
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
ib = cm.read(g, g.skins[0].inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); bind = np.linalg.inv(ib)
out = {'names': np.array(names), 'bind_R': np.einsum('ij,njk->nik', C, bind[:, :3, :3]), 'bind_p': bind[:, :3, 3] @ C.T, 'parent': np.array([js.index(par[j]) if par.get(j) in js else -1 for j in js])}
order = []; todo = [j for j in js if par.get(j) not in js]
while todo: j = todo.pop(0); order.append(j); todo += [c for c in N[j].children or [] if c in js]
for an in g.animations:
    if only and an.name not in only: continue
    ch = {(c.target.node, c.target.path): (cm.read(g, an.samplers[c.sampler].input)[:, 0], cm.read(g, an.samplers[c.sampler].output)) for c in an.channels}
    dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 30) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
    for j in order:
        nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
        if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = cm.pchip(k, v, tq) if len(k) > 1 else np.repeat(v[:1], n, 0)
        if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq)) if len(k) > 1 else np.repeat(v[:1], n, 0)
        r = rot(q); p = par.get(j)
        if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
        else: Rw[j] = r; pw[j] = t
    out[f'{an.name}|R'] = np.stack([C @ Rw[j] for j in js], 1); out[f'{an.name}|p'] = np.stack([pw[j] @ C.T for j in js], 1); out[f'{an.name}|t'] = tq
def ints(i):
    a_ = g.accessors[i]; bv = g.bufferViews[a_.bufferView]; dt = {5121: 'u1', 5123: 'u2', 5125: 'u4'}[a_.componentType]; k = {'SCALAR': 1, 'VEC4': 4}[a_.type]
    return np.ndarray((a_.count, k), dt, g.binary_blob(), (bv.byteOffset or 0) + (a_.byteOffset or 0), (bv.byteStride or k * np.dtype(dt).itemsize, np.dtype(dt).itemsize))
V, F, W, b = [], [], [], 0
for p in g.meshes[next((n.mesh for n in N if n.mesh is not None and n.skin is not None and 'LOD' not in (n.name or '') and 'Shadow' not in (n.name or '')), 0)].primitives:
    if p.attributes.JOINTS_0 is None: continue
    v = cm.read(g, p.attributes.POSITION) @ C.T; w = np.zeros((len(v), len(js))); k = 0
    while getattr(p.attributes, f'JOINTS_{k}', None) is not None:
        ji = ints(getattr(p.attributes, f'JOINTS_{k}')); wi = cm.read(g, getattr(p.attributes, f'WEIGHTS_{k}')).astype(float); wi = wi / (255 if wi.max() > 1.5 and wi.max() < 256 else 1)
        for c in range(4): np.add.at(w, (np.arange(len(v)), ji[:, c]), wi[:, c])
        k += 1
    V.append(v); W.append(w / w.sum(1)[:, None]); F.append(ints(p.indices)[:, 0].astype(int).reshape(-1, 3) + b); b += len(v)
if V: out.update(v=np.concatenate(V), f=np.concatenate(F), w=np.concatenate(W))
np.savez_compressed(a[1], **out); print('donor', a[1], sum('|R' in k for k in out), 'clips', len(js), 'joints')
