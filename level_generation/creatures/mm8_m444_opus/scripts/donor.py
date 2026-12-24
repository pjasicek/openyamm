"""Step 2b: samples the donor's clips (LoMM BANDIT) at 30 fps as world matrices in Blender axes -> work/donor.npz.
Keys are resampled with monotone cubic curves (clips_mm9.pchip). Run with claude_shared/gltf_venv."""
import sys, json
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
HERE = Path(__file__).resolve(); P = HERE.parents[1]; R = HERE.parents[4]
sys.argv = sys.argv[:1]; sys.path.insert(0, str(R / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
g = GLTF2().load(str(R / 'anim_library/rigs/lomm/BANDIT.glb')); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); js = list(g.skins[0].joints); names = [N[j].name for j in js]
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
ib = cm.read(g, g.skins[0].inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1); bind = np.linalg.inv(ib); out = {'names': np.array(names), 'bind_R': np.einsum('ij,njk->nik', C, bind[:, :3, :3]), 'bind_p': bind[:, :3, 3] @ C.T, 'parent': np.array([js.index(par[j]) if par.get(j) in js else -1 for j in js])}
for a in g.animations:
    ch = {(c.target.node, c.target.path): (cm.read(g, a.samplers[c.sampler].input)[:, 0], cm.read(g, a.samplers[c.sampler].output)) for c in a.channels}
    dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 30) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
    for i, j in enumerate(js):
        nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
        if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = cm.pchip(k, v, tq)
        if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq))
        r = rot(q); p = par.get(j)
        if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
        else: Rw[j] = r; pw[j] = t
    out[f'{a.name}|R'] = np.stack([C @ Rw[j] for j in js], 1); out[f'{a.name}|p'] = np.stack([pw[j] @ C.T for j in js], 1); out[f'{a.name}|t'] = tq
np.savez_compressed(P / 'work/donor.npz', **out); print('donor', len(g.animations), 'clips', len(js), 'joints')
if __name__ == '__main__':                                 # which side is the thumb? hand vertices in the hand's own axes
    for mi, m in enumerate(g.meshes):
        for p in m.primitives:
            if p.attributes.JOINTS_0 is None: continue
            v = cm.read(g, p.attributes.POSITION); a = g.accessors[p.attributes.JOINTS_0]; bv = g.bufferViews[a.bufferView]; dt = {5121: 'u1', 5123: 'u2'}[a.componentType]
            jn = np.ndarray((a.count, 4), dt, g.binary_blob(), (bv.byteOffset or 0) + (a.byteOffset or 0), (bv.byteStride or 4 * np.dtype(dt).itemsize, np.dtype(dt).itemsize)); w = cm.read(g, p.attributes.WEIGHTS_0); d = jn[np.arange(len(v)), w.argmax(1)]
            for h in ('Bip01 R Hand', 'Bip01 L Hand'):
                k = names.index(h); q = v[d == k]
                if len(q) > 3: l = (np.c_[q, np.ones(len(q))] @ ib[k].T)[:, :3] * 1000; l = np.unique(l.round(0), axis=0); print(m.name, h, len(l), 'extent xyz mm', l.min(0), l.max(0)); print(l[l[:, 0].argsort()].astype(int).tolist())
    i = names.index('Bip01 R Hand'); s = names.index('RHand1'); print('stand hand axes x y z (columns)\n', out['stand|R'][0, i].round(2), '\nsocket y', out['stand|R'][0, s][:, 1].round(2), 'forearm y', out['stand|R'][0, names.index('Bip01 R Forearm')][:, 1].round(2))
