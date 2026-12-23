"""Step 2b: samples the donor's clips (LoMM DWARF, DWARFKING and the installed model) at 30 fps as world matrices in Blender axes -> work/donor_<name>.npz.
Keys are resampled with monotone cubic curves (clips_mm9.pchip). Run with claude_shared/gltf_venv."""
import sys, json
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
HERE = Path(__file__).resolve(); P = HERE.parents[1]; R = HERE.parents[4]
sys.argv = sys.argv[:1]; sys.path.insert(0, str(R / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def run(src, dst):
    g = GLTF2().load(str(src)); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}; js = list(g.skins[0].joints); names = [N[j].name for j in js]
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
    np.savez_compressed(P / f'work/donor_{dst}.npz', **out); print(dst, len(g.animations), 'clips', len(js), 'joints')

    bp = out['bind_p']; bR = out['bind_R']; pr = out['parent']
    for i, n in enumerate(names):
        ch = [k for k in range(len(names)) if pr[k] == i]
        if ch and i < 40: d_ = bp[ch[0]] - bp[i]; d_ /= np.linalg.norm(d_) + 1e-9; print(f"  {n:22s} <- {names[pr[i]] if pr[i] >= 0 else '-':16s} pos {bp[i].round(3)} child dir in own axes {(d_ @ bR[i]).round(2)} y {bR[i][:, 1].round(2)} z {bR[i][:, 2].round(2)}")
    print('  clips', {k[:-2]: round(float(out[k][-1]), 3) for k in out if k.endswith('|t')})
run(R / 'anim_library/rigs/lomm/DWARF.glb', 'dwarf'); run(R / 'anim_library/rigs/lomm/DWARFKING.glb', 'king'); run(P / 'work/before_install/assets_dev/worlds/mm7/models/mm7_m190.glb', 'old')      # the model before the install, from the backup
