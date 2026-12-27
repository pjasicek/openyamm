"""The clips of the installed model as a donor (accepted by the user): work/donor_OLD.npz, world rotations carried over to our joints; limbs by the direction of their bones at rest."""
import numpy as np, rt, keysamp as cm
from glblib import Glb
from scipy.spatial.transform import Rotation as Ro
P = rt.P; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); g = Glb(P.parents[2] / 'assets_source/worlds/mm6/models/mm6_natm.glb'); N = g.d['nodes']; js = g.d['skins'][0]['joints']; nm = [N[j]['name'] for j in js]; ix = {n: i for i, n in enumerate(nm)}; B = np.linalg.inv(g.acc(g.d['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)); bR, bp = C @ B[:, :3, :3], B[:, :3, 3] @ C.T
print(nm); r = rt.Rig('work/rig.npz'); par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; order = []
def walk(i): order.append(i); [walk(c) for c in N[i].get('children', [])]
[walk(i) for i in g.d['scenes'][0]['nodes']]; un = lambda v: v / np.linalg.norm(v)
NEXT = {'UpperArm': 'Forearm', 'Forearm': 'Hand', 'Thigh': 'Calf', 'Calf': 'Foot', 'Foot': 'Toe0'}; out = {}; names, src, off = [], [], []
for i, n in enumerate(r.NM):
    d = r.dj[i]; q = {'B_Pelvis': 'B_Pelvis', 'B_Spine': 'B_Spine1', 'B_Spine1': 'B_Spine2'}.get(n, n); q = q if q in ix else {'B_Spine': 'B_Spine', 'B_Spine1': 'B_Spine1'}.get(n)
    if not d or q not in ix: continue
    A = np.eye(3); k = n.split('_')[-1]
    if k in NEXT and n[2] in 'LR':
        m = n[:4] + NEXT[k]; a, b = un(r.Bp[r.ix[m]] - r.Bp[i]), un(bp[ix[m]] - bp[ix[q]]); c = np.cross(a, b); A = Ro.from_rotvec(un(c + 1e-12) * np.arcsin(min(1, np.linalg.norm(c)))).as_matrix() if np.linalg.norm(c) > 1e-6 else A
    if k == 'Hand': A = last
    last = A; names.append(d); src.append(ix[q]); off.append(bR[ix[q]].T @ A @ r.BR[i])
names.append('Bip01 Pelvis'); src.append(ix['B_Pelvis']); off.append(bR[ix['B_Pelvis']].T @ r.BR[0]); out['names'] = np.array(names)
for a in g.d['animations']:
    ch = {(c['target']['node'], c['target']['path']): (g.acc(a['samplers'][c['sampler']]['input'])[:, 0].astype(float), g.acc(a['samplers'][c['sampler']]['output']).astype(float)) for c in a['channels']}; T = max(t[-1] for t, _ in ch.values()); n = round(T * 30) + 1; tq = np.linspace(0, T, n); Rw, pw = {}, {}
    for j in order:
        nd = N[j]; t = np.repeat(np.array(nd.get('translation', [0, 0, 0.]))[None], n, 0); q = np.repeat(np.array(nd.get('rotation', [0, 0, 0, 1.]))[None], n, 0)
        if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = np.stack([np.interp(tq, k, v[:, c]) for c in range(3)], 1)
        if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq)) if len(k) > 2 else np.repeat(v[:1], n, 0)
        R = Ro.from_quat(q).as_matrix(); p = par.get(j)
        if p in Rw: Rw[j] = Rw[p] @ R; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
        else: Rw[j] = R; pw[j] = t
    key = 'stand' if a['name'] == 'Standing' else a['name']; out[f'{key}|R'] = np.stack([C @ Rw[js[s]] @ o for s, o in zip(src, off)], 1); out[f'{key}|p'] = np.stack([pw[js[s]] @ C.T for s in src], 1); out[f'{key}|t'] = tq; print(a['name'], round(T, 3), n)
np.savez_compressed(P / 'work/donor_OLD.npz', **out)
