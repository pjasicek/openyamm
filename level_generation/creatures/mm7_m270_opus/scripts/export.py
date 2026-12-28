"""Step 4a: export.py [maps_dir] [out.glb]: LOD0 body and head primitives, rig and clips as plain glTF (no Blender), run with claude_shared/gltf_venv.
Before the UVs are frozen it writes an untextured GLB (one flat colour each) for the shared gait, look and see-through checks."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; maps = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; out = Path(sys.argv[2]) if len(sys.argv) > 2 else P / 'export/mm7_m270.glb'
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m270_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
doc['skins'].append(dict(name='LichRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []
def whole(f, b): t = f.with_suffix('.new'); t.write_bytes(b); t.replace(f)          # never a half written file
def tex(f):
    b = (maps / f).read_bytes(); doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view(b))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
PAINT = (maps / 'ramps.json').exists() and (maps / 'm270_basecolor.png').exists() and '--grey' not in sys.argv; TIERS = ('m270_a', 'm270_b', 'm270_c'); RAMP = json.loads((maps / 'ramps.json').read_text())['ramps'] if PAINT else {}
def pbr(stem, **x): return dict(pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=TX(f'{stem}_basecolor.png'), metallicRoughnessTexture=TX(f'{stem}_orm.png')), normalTexture=TX(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, **x))
seen = {}
def TX(f):
    if f not in seen: seen[f] = tex(f)['index']
    return dict(index=seen[f])
def painted(which, mat, k=None, skin=True, axes=C):
    """one primitive of the frozen mesh: uv seams and hard edges split the vertices; k picks faces"""
    q = np.load(P / f'work/frozen/geo_{which}.npz'); k = np.ones(len(q['f']), bool) if k is None else k(q); f, n, uv = q['f'][k].ravel(), q['n'][k].reshape(-1, 3), q['uv'][k].reshape(-1, 2) * [1, -1] + [0, 1]; key, inv = np.unique(np.c_[f, n.round(4), uv.round(6)], axis=0, return_inverse=True); i = key[:, 0].astype(int); n = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    at = dict(POSITION=acc(q['v'][i] @ axes.T, 'VEC3', mm=True), NORMAL=acc(n @ axes.T, 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2'))
    if skin: assert np.array_equal(q['v'], g['v']), 'the rig is not the frozen mesh'; W = g['w'][i]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; at.update(JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    print(which, int(k.sum()), 'tris', len(i), 'verts'); return dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat)
if PAINT:
    for v in TIERS: doc['materials'].append(dict(name='Lich_' + v[-1].upper(), **pbr('m270', openyamm_region_mask=TX('m270_region_mask.png'), openyamm_region_ramps=RAMP[v])))
    HM = (maps / 'm270_head_region_mask.png').exists(); hx = lambda v: dict(openyamm_region_mask=TX('m270_head_region_mask.png'), openyamm_region_ramps=RAMP[v]) if HM else {}; doc['materials'].append(dict(name='LichHead', **pbr('m270_head', **hx(TIERS[0]))));          # the wall of the hood behind jaw and mouth takes the colour of the tier's mail
    prims.append(dict(**painted('Body', 0), extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=i, variants=[i]) for i in range(3)])))); isE = lambda q: np.array([str(x) == 'Eye' for x in q['parts']])[q['part']]; prims.append(dict(**painted('Head', 3, lambda q: ~isE(q)), **(dict(extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=(3, 5, 6)[i], variants=[i]) for i in range(3)]))) if HM else {}))); prims.append(painted('Head', 4, isE)); doc['materials'].append(dict(name='LichEyes', pbrMetallicRoughness=dict(baseColorFactor=[.02, 0, 0, 1], metallicFactor=0, roughnessFactor=1), emissiveTexture=TX('m270_eye_glow.png'), emissiveFactor=[1, 1, 1])); doc['materials'].extend(dict(name=f'LichHead_{v[-1].upper()}', **pbr('m270_head', **hx(v))) for v in TIERS[1:] if HM); doc['extensionsUsed'] = ['KHR_materials_variants']; doc['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name=v) for v in TIERS]))
else:
    V, F, FN = g['v'], g['f'], np.zeros((len(g['f']), 3, 3)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); PT_ = [str(x) for x in g['parts']]; SM = np.array([.12 if n.startswith(('Hand', 'Bone', 'Blade', 'Sinew', 'Skull', 'Cheek', 'Jaw', 'Shoe', 'Neck', 'Trim', 'Pearl', 'Coif')) else .5 for n in PT_])[g['part'][F[:, 0]]]; at_ = [[] for _ in V]
    for i, t_ in enumerate(F):
        for v in t_: at_[v].append(i)
    for i, t_ in enumerate(F):
        for k, v in enumerate(t_): q = [j for j in at_[v] if un[j] @ un[i] > SM[i]]; n = fn[q].sum(0); FN[i, k] = n / (np.linalg.norm(n) + 1e-15)
    for m_, (mat, col) in enumerate((('Lich', [.45, .42, .38, 1]), ('LichHead', [.62, .56, .46, 1]))):
        k = g['mat'] == m_; vi, n = F[k].ravel(), FN[k].reshape(-1, 3); key, inv = np.unique(np.c_[vi, np.round(n, 4)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); n = key[:, 1:4] / (np.linalg.norm(key[:, 1:4], axis=1)[:, None] + 1e-15)
        W = g['w'][vid]; top = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
        at = dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')); doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=col, metallicFactor=0, roughnessFactor=.8)))
        prims.append(dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=m_)); print(mat, int(k.sum()), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='Lich', primitives=prims)); doc['nodes'].append(dict(name='Lich', mesh=0, skin=0)); doc['nodes'].append(dict(name='LichRoot', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
ORDER = ['Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead'] if '--all' not in sys.argv else sorted({k.split('|')[0] for k in c.files})
for clip in ORDER:
    Rw, pw = c[clip + '|R'], c[clip + '|p']
    if clip == 'Death': sys.path.insert(0, str(P / 'scripts')); import between; Rw, pw = between.dense(Rw, pw, par, names.index('Staff'))
    R = np.einsum('ab,fjbc->fjac', C, Rw); p = pw @ C.T; r, t = local(R, p); T = acc(np.linspace(0, float(c[clip + '|s']), len(R)), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    # the two red discs: 2 % of their size wherever they rest (no gap of the skull can show them); in the Fidget they grow, evenly from key to key, on the first third of their hidden way behind the sockets
    e = names.index('Eyes'); w_ = np.linalg.norm(t[:, e] - lp[0, e], axis=1); o_ = json.loads((P / 'work/eyes.json').read_text())['out'][2]; k_ = .02 + .98 * np.clip(3 * w_ / np.hypot(.012, o_), 0, 1); k_[w_ < 1e-5] = .02
    a['samplers'].append(dict(input=T, output=acc(np.repeat(k_[:, None], 3, 1), 'VEC3'), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=e, path='scale')))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if not doc['images']: del doc['images'], doc['textures'], doc['samplers']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
whole(out, struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)

# the staff: its own file, bound to the node Staff (grip at the origin, +Y up the shaft)
z = np.load(P / 'work/s_low.npz'); AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); blob = bytearray(); d2 = dict(asset=doc['asset'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='LichStaff', mesh=0)], meshes=[], accessors=[], bufferViews=[], materials=[]); doc = d2; pr = []
if PAINT:
    seen.clear(); doc.update(textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); sp = lambda q: np.char.startswith(np.array([str(x) for x in q['parts']])[q['part']], 'Staff.crystal'); doc['materials'] += [dict(name='Staff', **pbr('m270_staff')), dict(name='StaffCrystal', **pbr('m270_staff'), emissiveTexture=TX('m270_crystal_glow.png'), emissiveFactor=json.loads((P / 'scripts/tune.json').read_text())['crystal_glow']['colour'])]
    pr = [painted('Staff', 0, lambda q: ~sp(q), False, AX), painted('Staff', 1, sp, False, AX)]
else:
    for mi, (mat, keys, col) in enumerate((('StaffGold', ('foot', 'bead', 'horn'), [.62, .40, .08, 1]), ('StaffWood', ('wood',), [.12, .07, .04, 1]), ('StaffCrystal', ('crystal',), [.75, .02, .03, 1]))):
        PV, PN_, PI, off = [], [], [], 0
        for n in map(str, z['names']):
            if not n.startswith('Staff') or not any(k in n for k in keys): continue
            v = z[n + '_v'] @ AX.T; f = np.asarray(z[n + '_f'])[:, :3].astype(int); q = v[f]; fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); vn = np.zeros_like(v); [np.add.at(vn, f[:, k], fn) for k in range(3)]; PV.append(v); PN_.append(vn / (np.linalg.norm(vn, axis=1)[:, None] + 1e-12)); PI.append(f + off); off += len(v)
        pr.append(dict(attributes=dict(POSITION=acc(np.concatenate(PV), 'VEC3', mm=True), NORMAL=acc(np.concatenate(PN_), 'VEC3')), indices=acc(np.concatenate(PI).reshape(-1), 'SCALAR', 'u2'), material=mi)); doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(baseColorFactor=col, metallicFactor=0, roughnessFactor=.6)))
doc['meshes'].append(dict(name='LichStaff', primitives=pr)); blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); o2 = out.with_name('mm7_m270_staff_opus.glb'); whole(o2, struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); cr = z[[n for n in map(str, z['names']) if n == 'Staff.crystal'][0] + '_v'] @ AX.T; print('WROTE', o2, 'crystal centre in the staff node', ((cr.min(0) + cr.max(0)) / 2).round(3))
