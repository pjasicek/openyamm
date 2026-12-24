"""Samples the installed model's clips (MM9 donor, accepted by the user) at 60 fps as world matrices in Blender axes -> work/donor.npz. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
from scipy.spatial.transform import Rotation as Ro, Slerp
P = Path(__file__).resolve().parents[1]; R_ = P.parents[2]; sys.path.insert(0, str(P.parent / 'mm6_gua_rebuild_claude/scripts')); sys.argv = sys.argv[:1]
import clips_mm9 as cm
g = GLTF2().load(str(R_ / 'assets_source/worlds/mm6/models/mm6_thf.glb')); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); allj = list(g.skins[0].joints); order = []
def visit(i):
    order.append(i); [visit(c) for c in N[i].children or []]
visit(next(i for i in range(len(N)) if i not in par)); js = [i for i in order if i in allj and not N[i].name.startswith(('Cloak', 'Skirt')) and not N[i].name.endswith('_h')]; names = [N[j].name for j in js]
ibm = cm.read(g, g.skins[0].inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1); bind = {j: np.linalg.inv(ibm[k]) for k, j in enumerate(allj)}
def par_in(j):
    p = par.get(j)
    while p is not None and p not in js: p = par.get(p)
    return js.index(p) if p is not None else -1
out = {'names': np.array(names), 'parent': np.array([par_in(j) for j in js]), 'bind_R': np.stack([C @ bind[j][:3, :3] / np.linalg.norm(bind[j][:3, :3], axis=0) for j in js]), 'bind_p': np.stack([C @ bind[j][:3, 3] for j in js])}
for a in g.animations:
    ch = {(c.target.node, c.target.path): (cm.read(g, a.samplers[c.sampler].input)[:, 0], cm.read(g, a.samplers[c.sampler].output)) for c in a.channels}
    dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 60) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
    for j in order:
        nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
        if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = np.stack([np.interp(tq, k, v[:, c]) for c in range(3)], 1) if len(k) > 1 else np.repeat(v[:1], n, 0)
        if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = Slerp(k, Ro.from_quat(v))(np.clip(tq, k[0], k[-1])).as_quat() if len(k) > 1 else np.repeat(v[:1], n, 0)
        r = Ro.from_quat(q).as_matrix(); p = par.get(j)
        if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
        else: Rw[j] = r; pw[j] = t
    out[f'{a.name}|R'] = np.stack([C @ Rw[j] for j in js], 1); out[f'{a.name}|p'] = np.stack([pw[j] @ C.T for j in js], 1); out[f'{a.name}|t'] = tq
np.savez_compressed(P / 'work/donor.npz', **out); ix = {n: i for i, n in enumerate(names)}; print(len(js), 'joints')
R, p = out['Standing|R'][0], out['Standing|p'][0]
for a, b in (('Pelvis', 'Spine'), ('Spine', 'Spine1'), ('Spine1', 'Spine2'), ('Spine2', 'Spine3'), ('Spine3', 'Neck'), ('Neck', 'Head'), ('L Clavicle', 'L UpperArm'), ('L UpperArm', 'L Forearm'), ('L Forearm', 'L Hand'), ('L Hand', 'L Middle1'), ('R UpperArm', 'R Forearm'), ('R Forearm', 'R Hand'), ('R Hand', 'R Middle1'), ('L Thigh', 'L Calf'), ('L Calf', 'L Foot'), ('L Foot', 'L Toe0'), ('R Thigh', 'R Calf')):
    i, j = ix['Bip01 ' + a], ix['Bip01 ' + b]; d = p[j] - p[i]; print(f'{a:11} pos {p[i].round(3)} len {np.linalg.norm(d):.3f} child in own axes {(R[i].T @ d / np.linalg.norm(d)).round(2)}  axes x{R[i][:,0].round(2)} y{R[i][:,1].round(2)} z{R[i][:,2].round(2)}')
print('head', p[ix['Bip01 Head']].round(3), R[ix['Bip01 Head']].round(2).tolist()); print({k[:-2]: v.shape[0] for k, v in out.items() if k.endswith('|t')})
