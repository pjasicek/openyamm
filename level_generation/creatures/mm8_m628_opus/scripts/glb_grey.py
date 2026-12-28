"""GLB of the grey body for gates, films and stills: glb_grey.py [out.glb]: flat colours, normals split at hard edges, the final rig, every work/fin_<name>.npz and the arrow's scale track (STEP). No Blender."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/body.glb'
g = dict(np.load(P / 'work/final.npz')); c = {f'{x.stem[4:]}|{k}': v for x in sorted((P / __import__('os').environ.get('FIN', 'work')).glob('fin_*.npz')) for k, v in np.load(x).items()}; names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m628_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
doc['skins'].append(dict(name='M628Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
COL = dict(steeldark=(.10, .10, .11), steel=(.36, .37, .39), redwood=(.26, .05, .015), brass=(.42, .24, .06), plate=(.40, .40, .39), limb=(.42, .10, .025), wrap=(.02, .02, .022), string=(.30, .20, .10), shaft=(.45, .30, .16), feather=(.70, .64, .50), point=(.30, .30, .32), bone=(.60, .56, .43), mail=(.20, .15, .11), coat=(.12, .065, .04), belt=(.03, .03, .035), cloth=(.10, .24, .11), glove=(.018, .018, .02), boot=(.018, .018, .02), sinew=(.16, .06, .04), lining=(.02, .015, .013), dark=(.012, .010, .009)); prims = []; V, F = g['v'].astype(float), g['f']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / (ar[:, None] + 1e-15); at_ = {}; CNR = np.zeros((len(F), 3, 3)); MN = [str(x) for x in g['mats']]; key = np.unique(np.round(np.c_[V, g['w'].argmax(1)], 6), axis=0, return_inverse=True)[1].reshape(-1)
for i, q in enumerate(F):
    for x in q: at_.setdefault((key[x], g['part'][i]), []).append(i)
for i, q in enumerate(F):
    thr = -.1 if MN[g['m'][i]] in ('sinew', 'string', 'glove', 'shaft') else .5
    for k in range(3): j = at_[key[q[k]], g['part'][i]]; j = [a for a in j if fu[a] @ fu[i] > thr] or [i]; n_ = (fu[j] * ar[j][:, None]).sum(0); CNR[i, k] = n_ / (np.linalg.norm(n_) + 1e-12)
CNR[np.linalg.norm(CNR, axis=2) < .5] = [0, 0, 1]; U, inv = np.unique(np.c_[F.reshape(-1), np.round(CNR.reshape(-1, 3), 4)], axis=0, return_inverse=True); src = U[:, 0].astype(int); N = U[:, 1:] / np.linalg.norm(U[:, 1:], axis=1)[:, None]; g['w'] = g['w'][src]; V = V[src]; F = inv.reshape(-1, 3); print('materials', [str(x) for x in g['mats']])
for mi, mn in enumerate(str(x) for x in g['mats']):
    f = F[g['m'] == mi]
    if not len(f): continue
    vid, inv = np.unique(f, return_inverse=True); W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w /= w.sum(1)[:, None]; top[w == 0] = 0; n = N[vid].copy(); n[np.linalg.norm(n, axis=1) < .5] = [0, 0, 1]
    at = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')); col = COL.get(mn, (.3, .3, .3))
    doc['materials'].append(dict(name=mn, pbrMetallicRoughness=dict(baseColorFactor=[*col, 1], metallicFactor=0, roughnessFactor=.8))); prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims)))
doc['meshes'].append(dict(name='M628', primitives=prims, extras=dict(openyamm_lods=True))); doc['nodes'].append(dict(name='M628', mesh=0, skin=0)); doc['nodes'].append(dict(name='M628Root', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in sorted({k.split('|')[0] for k in c if k[0] != '_'}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    if (clip + '|s') in c: q_ = np.repeat(np.maximum(c[clip + '|s'], 0)[:, None], 3, 1); a['samplers'].append(dict(input=T, output=acc(q_, 'VEC3'), interpolation='STEP')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=names.index('Arrow'), path='scale')))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if not doc['images']: del doc['images'], doc['textures']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
