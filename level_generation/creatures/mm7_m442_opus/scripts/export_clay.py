"""Clay GLB for the tests before the UV freeze: export_clay.py [out.glb]: game mesh by material colour, rig, clips, the sickle. claude_shared/gltf_venv."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m442_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
doc['skins'].append(dict(name='M442Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []; COL = json.loads((P / 'work/colours.json').read_text()); V, F, W0 = g['v'], g['f'], g['w']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N_ = np.zeros_like(V); [np.add.at(N_, F[:, k], fn) for k in range(3)]; N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-12; MT = [str(x) for x in g['mats']]
sk_ = np.load(P / 'work/sickle_low.npz'); sw = names.index('Sword'); sv = sk_['v'] @ g['R'][sw].T + g['pos'][sw]; sf = sk_['f']; sn = np.cross(sv[sf[:, 1]] - sv[sf[:, 0]], sv[sf[:, 2]] - sv[sf[:, 0]]); sn /= np.linalg.norm(sn, axis=1)[:, None] + 1e-12
def prim(v, n, w, f, name, col):
    top = np.argsort(-w, axis=1)[:, :4]; q = np.take_along_axis(w, top, 1); q /= q.sum(1)[:, None]; top[q == 0] = 0; n = np.where(np.linalg.norm(n, axis=1)[:, None] > .5, n, [0, 0, 1.]); doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[*col, 1], metallicFactor=0, roughnessFactor=.7)))
    prims.append(dict(attributes=dict(POSITION=acc(v @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(q, 'VEC4')), indices=acc(f.reshape(-1), 'SCALAR', 'u2'), material=len(prims)))
for k, m in enumerate(MT):
    f = F[g['mat'] == k]
    if len(f): u, inv = np.unique(f, return_inverse=True); prim(V[u], N_[u], W0[u], inv, m, COL.get(m, [.5, .5, .5]))
w = np.zeros((len(sf) * 3, J)); w[:, sw] = 1; prim(sv[sf.ravel()], np.repeat(sn, 3, 0), w, np.arange(len(sf) * 3), 'Sickle', COL['steel'])
doc['meshes'].append(dict(name='M442', primitives=prims)); doc['nodes'].append(dict(name='M442', mesh=0, skin=0)); doc['nodes'].append(dict(name='M442Root', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if not doc['images']: del doc['images'], doc['textures']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
