"""The rigged game mesh, the sword and all clips as one GLB in flat clay colours, for the checks at STOP A (gait gates, check_glb, stride and floor audits): clay_glb.py [out.glb] [nosword]. nosword: the figure alone, for the sword as an attachment (sword_glb.py). Plain glTF writing, no Blender. Metres, y up, facing +z; clips at their own seconds.
Here the workshop's right-handed figure is mirrored (x -> -x, B_L_ <-> B_R_, faces turned round), so in the game the sword is in his LEFT hand. Every joint keeps a proper rotation: its z axis is flipped once more."""
import json, struct, sys
from motion import *
from nb import normals, W as WK
import shot
bare = 'nosword' in sys.argv; a_ = [x for x in sys.argv[1:] if x != 'nosword']; out = Path(a_[0]) if a_ else P / 'export/clay.glb'; c = dict(np.load(P / 'work/clips.npz')); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); assert NJ <= 110; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m456_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
# ---- the mirror
MX, DZ = np.diag([-1., 1, 1]), np.diag([1., 1, -1]); NM[:] = [sw(n) for n in NM]; BR = MX @ BR @ DZ; Bp = Bp @ MX; V = V @ MX; FC = FC[:, ::-1]; g['n'] = g['n'] @ MX
for k in list(c):
    if k.endswith('|R'): c[k] = MX @ c[k] @ DZ
    elif k.endswith('|p'): c[k] = c[k] @ MX
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); ix = {n: i for i, n in enumerate(NM)}
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes()); d = dict(bufferView=len(doc['bufferViews']) - 1, componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M): q = Ro.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(NJ):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
R0, p0 = C @ BR, Bp @ C.T; lr, lp = local(R0[None], p0[None]); doc['nodes'] = [dict(name=NM[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()) for j in range(NJ)]
for j in range(NJ):
    ch = [k for k in range(NJ) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
ib = np.zeros((NJ, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='DragonHunterRig', joints=list(range(NJ)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(NJ, 16), 'MAT4')))
MAT = np.array([str(x) for x in g['mat']]); prims = []; NV = g['n']; sets = [(V, NV, W, FC, MAT)]
for n in () if bare else ('Sword',):
    d = np.load(WK / f'props/parts/{n}.npz'); v, f, m = d['lv'], d['lf'], d['lm']; j = ix[n]; T, mm_ = [], []
    for q, k in zip(f, m): t = [q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]]; T += t; mm_ += [str(k)] * len(t)
    T = np.array(T)[:, ::-1]; v = v @ DZ; w = np.zeros((len(v), NJ)); w[:, j] = 1; vv = v @ BR[j].T + Bp[j]; sets.append((vv, normals(vv, T), w, T, np.array(mm_)))
for v, n, w, F, M in sets:
    for m in np.unique(M):
        u, i = np.unique(F[M == m], return_inverse=True); top = np.argsort(-w[u], axis=1)[:, :4]; ww = np.take_along_axis(w[u], top, 1); ww /= ww.sum(1)[:, None]; top[ww == 0] = 0; col = list(np.asarray(shot.COL.get(m, (.6, .6, .6)), float)) if hasattr(shot, 'COL') else [.6, .6, .6]
        prims.append(dict(attributes=dict(POSITION=acc(v[u] @ C.T, 'VEC3', mm=True), NORMAL=acc(unit(n[u]) @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(ww, 'VEC4')), indices=acc(i.reshape(-1), 'SCALAR', 'u2'), material=len(doc['materials']))); doc['materials'].append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[*[min(1, float(x)) for x in col[:3]], 1], metallicFactor=0, roughnessFactor=1)))
k = len(doc['nodes']); doc['meshes'].append(dict(name='DragonHunter', primitives=prims)); doc['nodes'] += [dict(name='DragonHunter', mesh=0, skin=0), dict(name='DragonHunterRoot', children=[0, k])]; doc['scenes'].append(dict(name='Scene', nodes=[k + 1]))
for clip in sorted({x.split('|')[0] for x in c}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); r, t = local(R, c[clip + '|p'] @ C.T); s = float(c[clip + '|s']) if clip + '|s' in c else (len(R) - 1) / 30; T = acc(np.linspace(0, s, len(R)), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(NJ):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a)
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.parent.mkdir(exist_ok=True); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
