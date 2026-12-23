"""Step 5: export.py [maps_dir] [out.glb]: LOD0 body and head on the frozen UVs, the rig with its sockets and the clips. Plain glTF writing (no Blender). Model metres; actors.yml scale sizes it."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; maps = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; out = Path(sys.argv[2]) if len(sys.argv) > 2 else P / 'work/lod0_base.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); assert J <= 110
blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m170_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):                                               # (n,3,3) -> xyzw, sign-continuous along n
    q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
R0 = C @ g['R']; p0 = g['pos'] @ C.T                        # joint frames keep their own axes, the world turns to y up
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()))
# sockets: in front of the middle of each palm
pos = {n: g['pos'][names.index(n)] for n in names}; palm = {}
for sd in 'LR': h = pos[f'B_{sd}_Hand']; a, b, t = pos[f'B_{sd}_Finger21'], pos[f'B_{sd}_Finger51'], pos[f'B_{sd}_Finger32']; mid = (h + (a + b) / 2) / 2; nn = np.cross(a - h, b - h); nn /= np.linalg.norm(nn); nn *= np.sign(nn @ (t - mid)); palm[sd] = mid + nn * .045
print('palms', palm)
def socket(n, j, t): doc['nodes'].append(dict(name=n, translation=[float(x) for x in t])); doc['nodes'][j].setdefault('children', []).append(len(doc['nodes']) - 1)
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
for sd in 'LR': h = names.index(f'B_{sd}_Hand'); socket(f'Socket_Palm_{sd}', h, g['R'][h].T @ (palm[sd] - g['pos'][h]))
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='ClericRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
DARK = (.362, .259)
def spread(uv, p, s=.005): p = np.asarray(p, float); return np.asarray(uv) + np.c_[p[:, 0] - p[:, 0].mean(), p[:, 1] - p[:, 1].mean() + p[:, 2] - p[:, 2].mean()] * s      # one colour, but not one UV point: without a UV area the game has no tangent and shades the face black
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
for which, mat, stem in (('Body', 'M170', 'm170'), ('Head', 'M170Head', 'm170_head')):
    q = np.load(P / f'work/geo_{which}.npz'); vi = q['ri'].ravel(); assert np.abs(g['v'][vi] - q['v'][q['f'].ravel()]).max() < 5e-5; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    key, inv = np.unique(np.c_[vi, np.round(n, 4), np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    V_, uv_, ix_ = g['v'][vid], key[:, 4:], inv.reshape(-1)
    if which == 'Body':                                    # the floor inside the robe: see hemcap.py
        sys.path.insert(0, str(P / 'scripts')); from hemcap import hemcap
        drop, hv, hw, ht = hemcap(g); F_ = np.sort(g['f'][drop], 1); q_ = np.sort(vid[ix_].reshape(-1, 3), 1); key_ = lambda f: f[:, 0].astype(np.int64) * 10 ** 12 + f[:, 1].astype(np.int64) * 10 ** 6 + f[:, 2]; k_ = np.isin(key_(q_), key_(F_)); assert k_.sum() == len(drop), (k_.sum(), len(drop)); old = ix_.reshape(-1, 3)[k_]; uvd = np.median(uv_[old.ravel()], 0); ix_ = ix_.reshape(-1, 3)[~k_].ravel(); m0 = len(V_); t4 = np.argsort(-hw, 1)[:, :4]; w4 = np.take_along_axis(hw, t4, 1); w4 /= w4.sum(1)[:, None]
        c0 = hv[24]; o3 = (hv - c0) * [1, 1, 0]; o3 = np.where(np.linalg.norm(o3, axis=1, keepdims=True) > .02, o3 / np.maximum(np.linalg.norm(o3, axis=1, keepdims=True), 1e-6), [0, -1., 0]) + [0, 0, .45]; o3 /= np.linalg.norm(o3, axis=1)[:, None]      # lit and coloured like the shaded cloth beside it (the game's edge darkening blackens a face whose normal looks away), so that a corner coming through a crumpled fold (Death) is not a black sliver
        from PIL import Image; tx = np.asarray(Image.open(maps / 'm170_basecolor.png').convert('RGB'), 'f4'); pv = np.array([str(x) for x in g['parts']])[g['part'][vid]]; ks = np.flatnonzero((pv == 'Skirt') & (g['v'][vid][:, 2] > .35) & (g['v'][vid][:, 2] < .85)); q_ = uv_[ks] % 1; lm = tx[(q_[:, 1] * (len(tx) - 1)).astype(int), (q_[:, 0] * (len(tx) - 1)).astype(int)]; go = lm[:, 1] > 1.25 * lm[:, 0]; lu = lm @ [.2126, .7152, .0722]; duv = uv_[ks[go][np.abs(lu[go] - .6 * np.median(lu[go])).argmin()]]; print('floor colour', lm[go][np.abs(lu[go] - .6 * np.median(lu[go])).argmin()], 'cloth median', np.median(lm[go], 0))
        V_ = np.r_[V_, hv]; n = np.r_[n, o3]; uv_ = np.r_[uv_, spread(np.tile(duv, (len(hv), 1)), hv)]; top = np.r_[top, t4]; w = np.r_[w, w4]; ix_ = np.r_[ix_, (ht + m0).ravel()]; print('hem floor', len(drop), '->', len(ht), 'triangles')
    if which == 'Head':                                    # the thin mouth is a slit in the mesh: a dark strip lies behind the lips (its own six points, UV on the black of the collar's lining)
        row = [(x, y, z + dz) for x, y, z in ((-.029, -.1425, 1.6805), (0, -.1530, 1.6828), (.029, -.1425, 1.6805)) for dz in (-.004, .005)]
        m0 = len(V_); row = np.array(row); d_ = [int(np.linalg.norm(V_ - r_, axis=1).argmin()) for r_ in row]; V_ = np.r_[V_, row]; n = np.r_[n, np.tile([0, -1., 0], (6, 1))]; uv_ = np.r_[uv_, spread(np.tile(DARK, (6, 1)), row, .02)]; top = np.r_[top, top[d_]]; w = np.r_[w, w[d_]]; t_ = np.array([(0, 2, 1), (1, 2, 3), (2, 4, 3), (3, 4, 5)]) + m0; ix_ = np.r_[ix_, t_.ravel()]; print('mouth strip', row.round(3).tolist())
    if which == 'Head':                                    # two slits that showed the sky: between forehead and headband (a low wall of skin behind the edge) and at the outer corner of each eye
        skin = np.unique(np.array(q['ri'])[np.array([str(x) for x in g['parts']])[q['part']] == 'Skin']); isk = np.isin(np.r_[vid, np.full(len(V_) - len(vid), -1)], skin); sk = np.flatnonzero(isk)
        def add(pts, nrm, tri):
            global_ = len(V_); near = np.array([sk[np.linalg.norm(V_[sk] - np.array(p_), axis=1).argmin()] for p_ in pts]); return np.r_[V_, pts], np.r_[n, nrm], np.r_[uv_, uv_[near]], np.r_[top, top[near]], np.r_[w, w[near]], np.r_[ix_, np.array(tri).ravel() + global_]
        e = V_[sk]; e = e[(e[:, 2] > 1.7925) & (e[:, 1] < -.032)]; an = np.arctan2(e[:, 0], -(e[:, 1] + .06)); K = 19; ring = []
        for b_ in np.linspace(an.min(), an.max(), K): c_ = e[np.abs(an - b_).argsort()[:4]]; ring.append(c_[:, :2].mean(0))
        ring = np.array(ring); o_ = ring - [0, -.06]; o_ /= np.linalg.norm(o_, axis=1)[:, None]; ring = ring - o_ * .0014; lo = np.c_[ring, np.full(K, 1.7895)]; hi = np.c_[ring - o_ * .0006, np.full(K, 1.8035)]; pts = np.stack([lo, hi], 1).reshape(-1, 3); nr = np.repeat(np.c_[o_, np.zeros(K)], 2, 0)
        V_, n, uv_, top, w, ix_ = add(pts, nr, [t_ for i in range(K - 1) for t_ in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))])
        uv_[-2 * K + 1::2] = uv_[-2 * K::2] + [0, .0015]                 # each column keeps one skin colour
        for sx in (1, -1): pts = np.array([(sx * .0105, -.1365, 1.7500), (sx * .0555, -.1300, 1.7500), (sx * .0105, -.1365, 1.7690), (sx * .0555, -.1300, 1.7690)]); m0 = sk[np.linalg.norm(V_[sk] - [sx * .0452, -.1401, 1.7587], axis=1).argmin()]; k_ = len(V_); V_, n, uv_, top, w, ix_ = add(pts, np.tile([0, -1., 0], (4, 1)), [(0, 1, 2), (2, 1, 3)] if sx > 0 else [(1, 0, 3), (3, 0, 2)]); uv_[k_:] = spread(np.tile(uv_[m0], (4, 1)), pts, .03)      # a plate through the middle of each eyeball: neither corner looks through to the gold behind him
        print('slit walls', 2 * (K - 1) + 4, 'triangles')
    at = dict(POSITION=acc(V_ @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(uv_, 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); prims.append(dict(attributes=at, indices=acc(ix_, 'SCALAR', 'u2'), material=len(prims))); print(which, len(ix_) // 3, 'tris', len(V_), 'verts')
k = len(doc['nodes']); doc['meshes'].append(dict(name='M170', primitives=prims)); doc['nodes'].append(dict(name='M170', mesh=0, skin=0)); doc['nodes'].append(dict(name='M170Root', children=[0, k])); doc['scenes'].append(dict(name='Scene', nodes=[k + 1]))
for clip in ('Standing', 'Walk', 'Run', 'Attack', 'Shoot', 'Cast', 'Hit', 'Fidget', 'Death', 'Dead'):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(np.arange(len(R)) / 30, 'SCALAR', mm=True); T1 = None; a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
