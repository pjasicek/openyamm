"""Paint, step 8: export.py [out.glb]: LOD0 (body, head and bow on the frozen UVs with the maps of work/maps), the rig and every clip of work/fin_<name>.npz as plain glTF -> work/lod0_base.glb. Clips may be newer than the frozen mesh, the rig may not."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; maps = P / 'work/maps'; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; fz = P / 'work/frozen'
g = dict(np.load(fz / 'rig.npz', allow_pickle=True)); now = np.load(P / 'work/final.npz'); assert np.allclose(now['pos'], g['pos']) and np.allclose(now['R'], g['R']) and list(now['names']) == list(g['names']), 'the clips were made for another rig'
c = {f'{x.stem[4:]}|{k}': v for x in sorted((P / 'work').glob('fin_*.npz')) for k, v in np.load(x).items()}; names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m628_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b):
    blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):                                               # (n,3,3) -> xyzw, sign-continuous along n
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
doc['skins'].append(dict(name='M628Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []; tot = 0
def tex(f): b = (maps / f).read_bytes(); doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view(b))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in (('Body', 'M628', 'm628'), ('Head', 'M628Head', 'm628_head'), ('Bow', 'M628Bow', 'm628_bow')):
    q = np.load(fz / f'geo_{which}.npz'); assert np.array_equal(q['v'], g['v']); vi, uv, n = q['f'].ravel(), q['uv'].reshape(-1, 2) * [1, -1] + [0, 1], q['n'].reshape(-1, 3); key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    at = dict(POSITION=acc(g['v'][vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
    prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); tot += len(q['f']); print(which, len(q['f']), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='M628', primitives=prims)); doc['nodes'].append(dict(name='M628', mesh=0, skin=0)); doc['nodes'].append(dict(name='M628Root', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1])); print('triangles', tot)
# Cords and bow arm (panel 3, 25): bow, cords and the hand on the grip are a closed loop, so the cords can only change the side of the forearm through it. Extra keys half a frame on, .2 ms apart: up to the first the bow turns (in the hand, round its own axis) until the cords lie beside the bones,
# from the second on it goes on from their other side. Degrees against the pose the game would show there. No picture falls between the two keys. Gate: armcords.py
SWAP = json.loads(__import__('os').environ.get('SWAP', '{"Attack": [[3, -14.5, 14.5], [33, 13.5, -14.5]]}')); EPS, MIDF = 1e-4, .53
OPEN = {'Attack': (26, .012)}                              # panel 3, 11: the hook opens at once at the release, before the cords have gone 4 mm: one key 1/80 of a frame after f26 with the right fingers open as at f27, their first joints 20 degrees further in (work/tmp/hook11.py: of 36 postures one of the few the cords clear)
def more(clip, a, j=-1):                                   # inserts the keys behind each frame named in SWAP and OPEN
    todo = [(f, MIDF, (d0, d1)) for f, d0, d1 in SWAP.get(clip, [])] + ([(*OPEN[clip], None)] if clip in OPEN else [])
    for f, u, d in sorted(todo, reverse=True):
        if a.ndim == 1: mid = np.array([a[f] + (a[f + 1] - a[f]) * u]) if j != 'T' else np.array([(f + u) / 30]); mid = mid if d is None else np.r_[mid, mid] if j != 'T' else np.array([mid[0] - EPS, mid[0] + EPS])
        else:
            m = a[f] * (1 - u) + a[f + 1] * u; m = m if a.shape[1] == 3 else m / np.linalg.norm(m); mid = np.array([m] if d is None else [m, m])
            if d is None and a.shape[1] == 4 and names[j].startswith('B_R_Finger'): mid = (Rotation.from_quat(a[f + 1:f + 2]) * Rotation.from_rotvec([0, np.radians(20) * (names[j] in ('B_R_Finger1', 'B_R_Finger2', 'B_R_Finger3')), 0])).as_quat(); mid *= np.sign(mid[0] @ a[f])
            if d is not None and j == names.index('Bow') and a.shape[1] == 4: mid = np.array([(Rotation.from_quat(m) * Rotation.from_rotvec([0, 0, np.radians(x)])).as_quat() for x in d]); mid *= np.sign((mid * m).sum(1))[:, None]
        a = np.concatenate([a[:f + 1], mid, a[f + 1:]])
    return a
for clip in sorted({k.split('|')[0] for k in c if k[0] != '_'}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(more(clip, np.arange(len(R)) / 30, 'T'), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(more(clip, val, j), typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    if (clip + '|s') in c: s_ = np.maximum(c[clip + '|s'], 0); t_ = more(clip, np.arange(len(s_)) / 30, 'T'); s_ = more(clip, s_); k_ = [i for i in range(1, len(s_)) if s_[i] == 0 and s_[i - 1] > 0]; t_, s_ = np.insert(t_, k_, t_[k_] - 2e-4), np.insert(s_, k_, s_[[i - 1 for i in k_]]); q_ = np.repeat(s_[:, None], 3, 1); a['samplers'].append(dict(input=T if not k_ else acc(t_, 'SCALAR', mm=True), output=acc(q_, 'VEC3'), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=names.index('Arrow'), path='scale')))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
