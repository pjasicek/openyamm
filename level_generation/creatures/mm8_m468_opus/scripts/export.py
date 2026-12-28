"""Step 13, the game model: export.py [out.glb]: LOD0 body and head on the frozen UVs with their maps (work/maps), rig, sockets and clips. Reads work/frozen only. The tufts of the vest lie on the hide's own UVs (tuftuv.py). Second clip names: Walking = Walk2, Running = Jog."""
import json, os, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/frozen/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); PN = [str(x) for x in g['parts']]
K = 1.; V, F, W = g['v'] * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m468_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], skins=[], animations=[]); MAPS = P / 'work/maps'
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((MAPS / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
def mtl(name, stem): doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
def corners(q, V_):
    key, inv = np.unique(np.c_[q['f'].ravel(), np.round(q['n'].reshape(-1, 3), 4), np.round(q['uv'].reshape(-1, 2) * [1, -1] + [0, 1], 6)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; return vi, V_[vi], n, key[:, 4:], inv.reshape(-1, 3)
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
R0 = C @ g['R']; p0 = g['pos'] * K @ C.T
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
def socket(n, bone, at):
    j = names.index(bone); doc['nodes'].append(dict(name=n, translation=(R0[j].T @ (np.asarray(at, float) * K @ C.T - p0[j])).tolist())); doc['nodes'][j].setdefault('children', []).append(len(doc['nodes']) - 1)
[socket('Socket_Eye_' + m, 'B_Head', g['v'][g['part'] == PN.index('Eye.' + k)].mean(0)) for k, m in (('L', 'Left'), ('R', 'Right'))]
for k, n in (('L', 'Left'), ('R', 'Right')): j = names.index(f'B_{k}_Hand'); h, m = (g['pos'][names.index(f'B_{k}_{x}')] for x in ('Hand', 'Finger31')); socket(f'Socket_Palm_{n}', f'B_{k}_Hand', h * .35 + m * .65 + g['R'][j][:, 2] * .035)      # a little out of the palm
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
NV = len(np.load(P / 'work/frozen/rig.npz')['v'])
for which, mat, stem in (('Body', 'M468', 'm468'), ('Head', 'M468Head', 'm468_head')):
    q = {k: x for k, x in np.load(P / f'work/frozen/geo_{which}.npz').items()}; q['n'] = q['n'].reshape(-1, 3, 3); q['uv'] = q['uv'].reshape(-1, 3, 2)
    vi, v, n, uv, f = corners(q, V)
    if which == 'Body': z = np.load(P / 'work/frozen/tuftuv.npz'); a_ = corners(dict(f=z['f'], uv=z['uv'], n=z['n']), V); f = np.vstack([f, a_[4] + len(v)]); vi, v, n, uv = (np.concatenate(x) for x in zip((vi, v, n, uv), a_[:4]))      # the tufts, after the others
    top = np.argsort(-W[vi], 1)[:, :4]; w = np.take_along_axis(W[vi], top, 1).astype(float); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; mtl(mat, stem)
    which == 'Head' and (doc['materials'][-1].update(emissiveTexture=tex(f'{stem}_emissive.png'), emissiveFactor=[.32, .32, .32]), doc['materials'][-1]['extras'].update(openyamm_bloom=False)); prims.append(dict(attributes=dict(POSITION=acc(v @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(uv, 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(f.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(f), 'tris', len(vi), 'verts')
doc['meshes'].append(dict(name='M468', primitives=prims)); doc['nodes'].append(dict(name='M468', mesh=0, skin=0)); doc['nodes'].append(dict(name='Root', children=[0, len(doc['nodes']) - 1])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
ALIAS = {'Walking': 'Walk2', 'Running': 'Jog'}
for title in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')} | set(ALIAS)):
    clip = ALIAS.get(title, title); RA, pA = c[clip + '|R'].copy(), c[clip + '|p'].copy(); R = np.einsum('ab,fjbc->fjac', C, RA); r, t = local(R, pA * K @ C.T); ts = np.asarray(c[clip + '|s'], float) if clip + '|s' in c.files else np.arange(len(R)) / 30; T = acc(ts, 'SCALAR', mm=True); a = dict(name=title, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            tm = T
            a['samplers'].append(dict(input=tm, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, round(float(ts[-1]), 4), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('scale', round(K, 5), 'tris', len(F), 'WROTE', out, out.stat().st_size)
