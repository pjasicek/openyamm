"""Untextured candidate for the GLB checks before the UVs exist: LOD0 with one plain material per cloth, the rig and all clips. Both daggers belong to the mesh; their joints carry
a stepped scale (.001 = put away). The cloak's joints turn and move. export_plain.py [out.glb]. Run with claude_shared/gltf_venv."""
import json, struct, sys, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm6_thf_plain.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); parts = [str(x) for x in g['parts']]; mats = [str(x) for x in g['mats']]
COL = eval(re.search(r'COL = (\{.*?\})', (P / 'scripts/helpers.py').read_text(), re.S).group(1)); blob = bytearray()
doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_thf_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes())
    d = dict(bufferView=len(doc['bufferViews']) - 1, componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
R0 = C @ g['R']; p0 = g['pos'] @ C.T
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]; doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist(), **({'children': ch} if ch else {})))
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
doc['skins'].append(dict(name='ThfRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
V, F, part = g['v'], g['f'], g['part']; fm = g['mat']; fp = part[F[:, 0]]
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-14)[:, None]
_, pid = np.unique(np.c_[np.round(V * 2e4), part[:, None]], axis=0, return_inverse=True); pid = pid.reshape(-1); at_ = [[] for _ in range(pid.max() + 1)]
for i, f in enumerate(F):
    for v in f: at_[pid[v]].append(i)
hard = np.array([parts[k].startswith(('Belt', 'Buckle', 'Bracer', 'Boot', 'Pouch', 'Sheath', 'Guard', 'Hilt', 'Dagger', 'Eye', 'Strap', 'Tongue')) for k in range(len(parts))]); prims = []
N = np.empty((len(F), 3, 3))
for i, f in enumerate(F):
    for k, v in enumerate(f):
        q = np.array(at_[pid[v]]); q = q[fu[q] @ fu[i] > (.47 if hard[fp[i]] else -.2)]; n = fn[q].sum(0); l = np.linalg.norm(n); N[i, k] = n / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
for m in range(len(mats)):
    s = fm == m
    if not s.any(): continue
    key, inv = np.unique(np.c_[F[s].ravel(), np.round(N[s].reshape(-1, 3), 3)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:] / np.linalg.norm(key[:, 1:], axis=1)[:, None]; W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w /= w.sum(1)[:, None]; top[w == 0] = 0
    doc['materials'].append(dict(name=mats[m], pbrMetallicRoughness=dict(baseColorFactor=[*COL.get(mats[m], (.5, .5, .5)), 1], metallicFactor=0, roughnessFactor=.75)))
    prims.append(dict(attributes=dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims)))
doc['meshes'].append(dict(name='Thf', primitives=prims)); doc['nodes'] += [dict(name='Thf', mesh=0, skin=0), dict(name='ThfRoot', children=[0, J])]; doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files if '|' in k}):
    r, t = local(np.einsum('ab,fjbc->fjac', C, c[clip + '|R']), c[clip + '|p'] @ C.T); T = acc(np.linspace(0, float(c[clip + '|s']) if clip + '|s' in c.files else (len(r) - 1) / 30, len(r)), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[]); moved = []
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j:
                if np.abs(val - lp[0, j]).max() < 2e-5: continue
                moved.append(names[j])
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    if clip + '|S' in c.files:
        for j in range(J):
            sc = c[clip + '|S'][:, j]
            if np.abs(sc - 1).max() < 1e-6: continue
            k = np.r_[0, np.flatnonzero(np.diff(sc)) + 1]; tt = np.linspace(0, float(c[clip + '|s']), len(sc))[k]; a['samplers'].append(dict(input=acc(tt, 'SCALAR', mm=True), output=acc(np.repeat(sc[k][:, None], 3, 1), 'VEC3'), interpolation='STEP')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path='scale')))
    doc['animations'].append(a); print(clip, len(r), 'frames,', float(c[clip + '|s']), 's; moving joints:', sum(x[:5] == 'Cloak' for x in moved), 'of the cloak,', [x for x in moved if x[:5] != 'Cloak'])
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size, 'triangles', len(F), 'joints', J)
