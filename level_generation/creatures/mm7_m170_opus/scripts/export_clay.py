"""Step 2e: export_clay.py [out.glb]: the game mesh, rig and clips as an untextured GLB (one flat colour per material) for the shared checks
(see_through.py, gait_gate.py, look_check.py). Plain glTF writing, run with claude_shared/gltf_venv."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m170_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
def view(b):
    blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):                                               # (n,3,3) -> xyzw, sign-continuous along n
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
R0 = C @ g['R']; p0 = g['pos'] @ C.T                        # joint frames keep their own axes, the world turns to y up
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()))
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
doc['skins'].append(dict(name='ClericRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
V, F, W = g['v'], g['f'], g['w']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N_ = np.zeros_like(V)
for q in range(3): np.add.at(N_, F[:, q], fn)
N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-12)[:, None]; N_[np.linalg.norm(N_, axis=1) < .5] = [0, 0, 1]; COL = dict(robe=(.03, .16, .04), gold=(.55, .33, .07), skin=(.32, .30, .32), hair=(.01, .01, .012), banner=(.09, .09, .05), cap=(.55, .24, .03), rope=(.45, .22, .05), teal=(.01, .25, .25), black=(.012, .012, .016), collar=(.012, .012, .016), shoe=(.02, .02, .02), eye=(.6, .7, .7), nail=(.02, .02, .025))
prims = []; top = np.argsort(-W, axis=1)[:, :4]; w4 = np.take_along_axis(W, top, 1); w4[w4 < .004] = 0; w4 /= w4.sum(1)[:, None]; top[w4 == 0] = 0
for m, mn in enumerate(str(x) for x in g['mats']):
    f = F[g['mat'] == m]; vid, inv = np.unique(f, return_inverse=True)
    if not len(f): continue
    at = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(N_[vid] @ C.T, 'VEC3'), JOINTS_0=acc(top[vid], 'VEC4', 'u1'), WEIGHTS_0=acc(w4[vid], 'VEC4')); doc['materials'].append(dict(name=mn, pbrMetallicRoughness=dict(baseColorFactor=[*COL.get(mn, (.3, .3, .3)), 1], metallicFactor=0, roughnessFactor=.7))); prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims)))
print('materials', [str(x) for x in g['mats']], len(F), 'tris')
doc['meshes'].append(dict(name='M170', primitives=prims)); doc['nodes'].append(dict(name='M170', mesh=0, skin=0)); doc['nodes'].append(dict(name='ClericRoot', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
