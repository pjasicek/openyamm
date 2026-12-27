"""export.py [out.glb]: textured LOD0 (body and head on the frozen UVs, maps from compose.py), rig, sockets and all clips of work/clips.npz -> work/lod0_base.glb, and the textured knife -> export/mm6_mfp_knife_opus.glb. Scaled to the installed height; plain glTF writing, no Blender."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); PN = [str(x) for x in g['parts']]
K = 1.648 / float(g['v'][:, 2].max()); V, F, W = (g['v'] + (np.load(P / 'work/shape_fix.npz')['d'] if (P / 'work/shape_fix.npz').exists() else 0)) * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_mfp_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
par[names.index('B_Braid2')] = names.index('B_Neck')       # when the game turns her head the braid follows only half way and stays off the back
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
eye = np.mean([g['v'][g['part'] == PN.index('Eye.' + k)].mean(0) for k in 'LR'], 0); socket('Socket_Gaze', 'B_Head', eye)
for k, n in (('L', 'L'), ('R', 'R')): h, m = (g['pos'][names.index(f'B_{k}_{x}')] for x in ('Hand', 'Finger31')); socket('Socket_Palm_' + n, f'B_{k}_Hand', h * .35 + m * .65)
def knife_track(clip, r, t, up=8):
    """the knife's own track, eight keys a frame while the hand holds it, from the joints as the game blends them between two frames: it stays still in the fist"""
    G = json.loads((P / 'scripts/grip.json').read_text()); GM, Gp = np.array(G['M']), np.array(G['p']); h, sp = names.index('B_R_Hand'), names.index('B_Spine'); n = len(r); T0, T1 = c[clip + '|hold']; tt = np.unique(np.r_[np.arange(n) / 30, np.arange(round(T0 * 30) * up, round(T1 * 30) * up + 1) / 30 / up]); ch = []; j = h
    while j != sp: ch.append(j); j = par[j]
    oR, ot = np.zeros((len(tt), 3, 3)), np.zeros((len(tt), 3)); qs = {j: quat(r[:, j]) for j in ch}
    for i, x in enumerate(tt):
        f = min(int(x * 30 + 1e-6), n - 2); u = x * 30 - f; M, q = np.eye(3), np.zeros(3)
        for j in ch[::-1]: qa = qs[j][f] * (1 - u) + qs[j][f + 1] * u; q = q + M @ (t[f, j] * (1 - u) + t[f + 1, j] * u); M = M @ Rotation.from_quat(qa / np.linalg.norm(qa)).as_matrix()
        oR[i], ot[i] = M @ GM, q + M @ Gp * K
        if clip + '|settle' in c.files and x > c[clip + '|settle'][0] - 1e-6 and x <= T1 + 1e-6:      # in the opening fist the knife has its own pose against the hand, frame by frame
            rl = []
            for f_ in (f, f + 1):
                M_, q_ = np.eye(3), np.zeros(3)
                for j in ch[::-1]: q_ = q_ + M_ @ t[f_, j]; M_ = M_ @ r[f_, j]
                rl.append((M_.T @ r[f_, jk], M_.T @ (t[f_, jk] - q_)))
            d_ = Rotation.from_matrix(rl[0][0].T @ rl[1][0]).as_rotvec(); oR[i] = M @ rl[0][0] @ Rotation.from_rotvec(u * d_).as_matrix(); ot[i] = q + M @ (rl[0][1] * (1 - u) + rl[1][1] * u)
        if x < T0 - 1e-6 or x > T1 + 1e-6: oR[i], ot[i] = r[0, jk], t[0, jk]
    k0, k1 = (int(np.abs(tt - x).argmin()) for x in (T0, T1)); print('   knife at the grab and the sheathing: jump mm', [round(1000 * float(np.linalg.norm(ot[k] - t[0, jk])), 2) for k in (k0, k1)]); return tt, oR, ot
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
maps = P / 'work/maps'
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in (('Body', 'PeasantF3', 'mfp'), ('Head', 'PeasantF3Head', 'mfp_head')):
    q = np.load(P / f'work/frozen/geo_{which}.npz'); vi = q['ri'].ravel(); assert np.abs(g['v'][vi] - q['v'][q['f'].ravel()]).max() < 5e-5; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); inv = inv.ravel(); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; top = np.argsort(-W[vid], 1)[:, :4]; w = np.take_along_axis(W[vid], top, 1).astype(float); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
    prims.append(dict(attributes=dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(inv, 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='PeasantF3', primitives=prims)); doc['nodes'].append(dict(name='PeasantF3', mesh=0, skin=0)); doc['nodes'].append(dict(name='PeasantF3Root', children=[0, len(doc['nodes']) - 1])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for clip in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    RA, pA = c[clip + '|R'].copy(), c[clip + '|p'].copy(); jk = names.index('Knife'); RA[:, jk], pA[:, jk] = c[clip + '|KR'], c[clip + '|Kp']; R = np.einsum('ab,fjbc->fjac', C, RA); r, t = local(R, pA * K @ C.T); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    dense = knife_track(clip, r, t) if clip + '|hold' in c.files else None
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            tm = T
            if dense and j == jk: tm = acc(dense[0], 'SCALAR', mm=True); val = quat(dense[1]) if path == 'rotation' else dense[2]
            a['samplers'].append(dict(input=tm, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, round((len(R) - 1) / 30, 3), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('scale', round(K, 5), 'tris', len(F), 'WROTE', out, out.stat().st_size)
