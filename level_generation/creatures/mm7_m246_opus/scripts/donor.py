"""Step 2b: samples the donor clips (LoMM ORC, GOBLIN) at 30 fps as world matrices in Blender axes -> work/donor.npz.
Keys are resampled with monotone cubic curves (clips_mm9.pchip). Run with claude_shared/gltf_venv."""
import sys, json
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
HERE = Path(__file__).resolve(); P = HERE.parents[1]; R = HERE.parents[4]
WHO = sys.argv[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(R / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
g = GLTF2().load(str(R / 'anim_library/rigs/lomm' / f'{WHO}.glb')); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}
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
np.savez_compressed(P / 'work' / f'donor_{WHO}.npz', **out); print('donor', len(g.animations), 'clips', len(js), 'joints')
st = next(k[:-2] for k in out if k.lower() == 'stand|r'); i = names.index
for h in ('Bip01 R Hand', 'Bip01 L Hand', 'Bip01 R Forearm', 'RHand1'):
    if h in names: print(h, 'bind xyz axes\n', out['bind_R'][i(h)].round(2), '\nstand\n', out[st + '|R'][0, i(h)].round(2), 'pos', out[st + '|p'][0, i(h)].round(3))
print(names); print({k[:-2]: round(float(v[-1]), 3) for k, v in out.items() if k.endswith('|t')})
