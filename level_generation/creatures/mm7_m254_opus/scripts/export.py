"""The final model: frozen mesh, UVs and clips with the maps of compose.py, one shared texture set per part (body, head) and the three tiers as region ramps. export.py [out.glb]. Plain glTF, no Blender. Metres, y up, facing +z."""
import json, os, struct, sys
from motion import *
from nb import normals, W as WK
import shot
bare = 'nosword' in sys.argv; a_ = [x for x in sys.argv[1:] if x != 'nosword']; out = Path(a_[0]) if a_ else P / 'export/mm7_m254_opus.glb'; FR_ = P / 'work/frozen'; c = dict(np.load(FR_ / 'clips.npz')); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); assert NJ <= 110; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m254_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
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
ib = np.zeros((NJ, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='GolemRig', joints=list(range(NJ)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(NJ, 16), 'MAT4')))
g = np.load(FR_ / 'rig.npz'); assert np.abs(g['v'] - V).max() < 1e-7, 'work/rig.npz is not the frozen one'
MAPS = Path(os.environ.get('MAPS', P / 'work/maps')); doc['images'], doc['textures'] = [], []; doc['samplers'] = [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]
def tex(n):
    d = (MAPS / f'{n}.png').read_bytes(); blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(d))); blob.extend(d); doc['images'].append(dict(name=n, mimeType='image/png', bufferView=len(doc['bufferViews']) - 1)); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
doc['extensionsUsed'] = ['KHR_materials_variants']; doc['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name='m254_' + x) for x in 'abc'])); RA = json.loads((MAPS / 'ramps.json').read_text()); prims = []
for which, stem in (('Body', 'm254'), ('Head', 'm254_head')):
    q = np.load(FR_ / f'geo_{which}.npz'); vi = q['ri'].reshape(-1); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.abs(V[vi] - q['v'][q['f'].reshape(-1)]).max() < 5e-5
    key, at_, inv = np.unique(np.c_[vi, np.round(n, 3), np.round(uv, 6)], axis=0, return_index=True, return_inverse=True); vm = key[:, 0].astype(int); w = W[vm]; top = np.argsort(-w, axis=1)[:, :4]; ww = np.take_along_axis(w, top, 1); ww[ww < .004] = 0; ww /= ww.sum(1)[:, None]; top[ww == 0] = 0
    base, orm, nor, mask = (tex(f'{stem}_{x}') for x in ('basecolor', 'orm', 'normal', 'region_mask')); m0 = len(doc['materials'])
    for K in 'abc': doc['materials'].append(dict(name=f"Golem{'Head' if which == 'Head' else ''}_{K.upper()}", pbrMetallicRoughness=dict(baseColorTexture=base, metallicRoughnessTexture=orm, metallicFactor=1, roughnessFactor=1), normalTexture=nor, extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, openyamm_region_mask=mask, openyamm_region_ramps=RA[which][K])))
    prims.append(dict(attributes=dict(POSITION=acc(V[vm] @ C.T, 'VEC3', mm=True), NORMAL=acc(unit(n[at_]) @ C.T, 'VEC3'), TEXCOORD_0=acc(uv[at_], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(ww, 'VEC4')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=m0, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=m0 + i, variants=[i]) for i in range(3)])))); print(which, len(vi) // 3, 'triangles', len(vm), 'vertices')
k = len(doc['nodes']); doc['meshes'].append(dict(name='Golem', primitives=prims)); doc['nodes'] += [dict(name='Golem', mesh=0, skin=0), dict(name='GolemRoot', children=[0, k])]; doc['scenes'].append(dict(name='Scene', nodes=[k + 1]))
for clip in sorted({x.split('|')[0] for x in c}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); r, t = local(R, c[clip + '|p'] @ C.T); s = float(c[clip + '|s']) if clip + '|s' in c else (len(R) - 1) / 30; T = acc(np.linspace(0, s, len(R)), 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(NJ):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a)
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.parent.mkdir(exist_ok=True); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
