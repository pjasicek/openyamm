"""Step 2b: donor.py <lib/RIG> ...: a donor's clips at 30 fps as world matrices in Blender axes -> work/donor_<lib>_<RIG>.npz (monotone cubic
resampling, clips_mm9.pchip). Rigs without thighs (robes) get them from hip and knee. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
HERE = Path(__file__).resolve(); P = HERE.parents[1]; R0 = HERE.parents[4]; rigs = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(R0 / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
for rig in rigs:
    g = GLTF2().load(str(R0 / f'anim_library/rigs/{rig}.glb')); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}; js = [j for j in g.skins[0].joints if N[j].name.startswith('Bip01') and not any(x in N[j].name for x in ('Ponytail',))]; names = [N[j].name for j in js]; out = {}
    anc = {}                                               # every ancestor is needed for the world matrices
    order = []
    def visit(i):
        if i in anc: return
        if i in par: visit(par[i])
        anc[i] = 1; order.append(i)
    for j in js: visit(j)
    noth = 'Bip01 L Thigh' not in names; nm = names + (['Bip01 L Thigh', 'Bip01 R Thigh'] if noth else []); out['names'] = np.array(nm)
    for a in g.animations:
        ch = {(c.target.node, c.target.path): (cm.read(g, a.samplers[c.sampler].input)[:, 0], cm.read(g, a.samplers[c.sampler].output)) for c in a.channels}
        dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 30) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
        for j in order:
            nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
            if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = cm.pchip(k, v, tq)
            if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq))
            r = rot(q); p = par.get(j)
            if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
            else: Rw[j] = r; pw[j] = t
        Rn = [C @ Rw[j] for j in js]; pn = [pw[j] @ C.T for j in js]; ix = {n_: i for i, n_ in enumerate(names)}
        if noth:
            for s, k in (('L', 1), ('R', -1)):
                b = Rn[ix['Bip01 Spine']]; H = np.linalg.norm(pn[ix['Bip01 Spine']][0] - pn[ix[f'Bip01 {s} Calf']][0]); hip = pn[ix['Bip01 Spine']] + b[:, :, 1] * k * .19 * H + b[:, :, 0] * .05 * H; d = pn[ix[f'Bip01 {s} Calf']] - hip; x = -unit(d); y = Rn[ix[f'Bip01 {s} Calf']][:, :, 1]; y = unit(y - x * (x * y).sum(1)[:, None]); Rn.append(np.stack([x, y, np.cross(x, y)], -1)); pn.append(hip)
        out[f'{a.name}|R'] = np.stack(Rn, 1); out[f'{a.name}|p'] = np.stack(pn, 1); out[f'{a.name}|t'] = tq
    f = P / f"work/donor_{rig.replace('/', '_')}.npz"; np.savez_compressed(f, **out); s = next(k for k in out if k.lower().startswith('stand')); i = nm.index; R = out[s][0]
    print(rig, 'thigh made' if noth else '', 'stand axes: spine x,y', R[i('Bip01 Spine')][:, 0].round(2), R[i('Bip01 Spine')][:, 1].round(2), 'L calf x,y', R[i('Bip01 L Calf')][:, 0].round(2), R[i('Bip01 L Calf')][:, 1].round(2), 'L forearm x', R[i('Bip01 L Forearm')][:, 0].round(2), 'L hand y,z', R[i('Bip01 L Hand')][:, 1].round(2) if 'Bip01 L Hand' in nm else '', 'height', out[s.replace('|R', '|p')][0, i('Bip01 Head'), 2].round(3), 'pelvis', out[s.replace('|R', '|p')][0, i('Bip01 Spine')].round(3))
