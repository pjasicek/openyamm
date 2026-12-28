"""export.py [bill]: textured LOD0 of body and billhook on the locked UVs -> ready/. (Copy of ../export.py with maps, nine looks and corner normals.) Old text: Clay exports of body and billhook from work/claude (rig.npz, bill.npz, clips.npz) -> export/. Same names, joints, axes and clip list as the export of the first round. export.py [bill]"""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; Z = P / 'work/tex/frozen'; MP = P / 'work/tex/maps'
import os
finish='paint'
prop = 'bill' in sys.argv
out = P/'export'/('mm7_7m452_billhook_astra.glb' if prop else 'mm7_7m452.glb')
if finish!='clay':out=P/os.environ.get('CAND','next')/out.name      # CAND=ready only when the lead has released ready/
if os.environ.get('OUT'): out = Path(os.environ['OUT'])
out.parent.mkdir(exist_ok=True)
g = np.load(Z / ('bill.npz' if prop else 'rig.npz')); c = np.load(P / 'work/claude/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
J = len(names); blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_7m452_astra'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], skins=[], animations=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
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
if not prop:
    lr, lp = local(R0[None], p0[None])
    for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()))
    for j in range(J):
        ch = [k for k in range(J) if par[k] == j]
        if ch: doc['nodes'][j]['children'] = ch
    ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
    doc['skins'].append(dict(name='GoblinRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
prims = []; V, F, W0 = g['v'], g['f'], g['w']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N_ = np.zeros_like(V); [np.add.at(N_, F[:, k], fn) for k in range(3)]; N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-12; MT = [str(x) for x in g['mats']]
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((MP / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
looks = [] if prop else json.loads((P / 'work/tex/ramps.json').read_text())
for which in (['Bill'] if prop else ['Head', 'Body']):
    q = dict(np.load(Z / f'geo_{which}.npz')); assert np.abs(V[q['f']] - q['v'][q['f']]).max() < 1e-6 or prop, 'shape changed after the freeze'; vi = q['f'].ravel(); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; n = q['n'].reshape(-1, 3); assert np.linalg.norm(n, axis=1).min() > .5
    key, at_, inv = np.unique(np.c_[vi, np.round(n, 3), np.round(uv, 6)], axis=0, return_index=True, return_inverse=True); vid = key[:, 0].astype(int); n = n[at_] / np.linalg.norm(n[at_], axis=1)[:, None]; v = V[vid]; st = which.lower(); M = np.eye(3) if prop else C
    at = dict(POSITION=acc(v @ M.T, 'VEC3', mm=True), NORMAL=acc(n @ M.T, 'VEC3'), TEXCOORD_0=acc(uv[at_], 'VEC2'))
    if not prop: w = W0[vid]; top = np.argsort(-w, axis=1)[:, :4]; w = np.take_along_axis(w, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; at.update(JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    first = len(doc['materials']); base = dict(pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], baseColorTexture=tex(st + '_basecolor.png'), metallicRoughnessTexture=tex(st + '_orm.png'), metallicFactor=1, roughnessFactor=1), normalTexture=tex(st + '_normal.png')); ex = dict(openyamm_specular_mask=True, openyamm_specular=1.0); p = dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=first)
    if prop: doc['materials'].append(dict(name='bill', **base, extras=ex))
    else:
        mk = tex(st + '_region_mask.png'); [doc['materials'].append(dict(name=f"{st}_{r['skin']}", **base, extras=dict(ex, openyamm_region_mask=mk, openyamm_region_ramps=r['ramps']))) for r in looks]; p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=first + i, variants=[i]) for i in range(len(looks))]))
    prims.append(p); print(which, len(q['f']), 'triangles', len(vid), 'vertices')
if looks: doc['extensionsUsed'] = ['KHR_materials_variants']; doc['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name=r['skin']) for r in looks]))
doc['meshes'].append(dict(name='Goblin', primitives=prims)); LD = P / 'work/claude/lod'; FAR = not os.environ.get('NEAR') and (LD / ('uv_club.npy' if prop else 'uv_3.npy')).exists()
def far_prim(q, uv=None, line=None, plain=False):          # a far level: corners merged, weights of the near corners, lining = the same face the other way round (far_line.py)
    f, n = q['f'].astype(int), q['n']; uv = np.zeros((len(f), 3, 2)) if uv is None else uv
    if line is not None and len(line): f, n, uv = np.vstack([f, f[line][:, ::-1]]), np.concatenate([n, -n[line][:, ::-1]]), np.concatenate([uv, uv[line][:, ::-1]])
    if plain: n = np.zeros_like(n) + [0, 0, 1]
    key, at_, inv = np.unique(np.c_[f.ravel(), np.round(n.reshape(-1, 3), 3), np.round(uv.reshape(-1, 2), 6)], axis=0, return_index=True, return_inverse=True); vid = key[:, 0].astype(int); at = dict(POSITION=acc(q['v'][vid] * .001, 'VEC3', mm=True))
    if not plain: m = n.reshape(-1, 3)[at_]; at.update(NORMAL=acc(m / np.linalg.norm(m, axis=1)[:, None], 'VEC3'), TEXCOORD_0=acc(uv.reshape(-1, 2)[at_], 'VEC2'))
    if 'w' in q: w = q['w'][vid]; top = np.argsort(-w, axis=1)[:, :4]; w = np.take_along_axis(w, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; at.update(JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    print('far', len(f), 'triangles', len(vid), 'vertices'); return dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=0)
def far_mat(st): return dict(pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], baseColorTexture=tex(st + '_basecolor.png'), metallicRoughnessTexture=tex(st + '_orm.png'), metallicFactor=1, roughnessFactor=1), normalTexture=tex(st + '_normal.png'))
if FAR and prop:
    doc['materials'].append(dict(name='bill_far', **far_mat('billfar'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))); u_ = np.load(LD / 'uv_club.npy'); a0 = 0
    for i in (1, 2, 3): q = dict(np.load(LD / f'club{i}.npz')); m = len(q['f']); p = far_prim(q, u_[a0:a0 + m]); a0 += m; p['material'] = 1; doc['meshes'].append(dict(name=f'Billhook_LOD{i}', primitives=[p]))
    doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3])
elif FAR:
    for i in (1, 2, 3):
        ln = LD / f'line_{i}.npy'; p = far_prim(dict(np.load(LD / f'lod{i}.npz')), np.load(LD / f'uv_{i}.npy'), np.load(ln) if ln.exists() and not os.environ.get('NOLINE') else None); first = len(doc['materials']); base = far_mat(f'far{i}'); mk = tex(f'far{i}_region_mask.png')
        for r in looks: doc['materials'].append(dict(name=f"far{i}_{r['skin']}", **base, extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, openyamm_region_mask=mk, openyamm_region_ramps=r['ramps'])))
        p['material'] = first; p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=first + j, variants=[j]) for j in range(len(looks))])); doc['meshes'].append(dict(name=f'Goblin_LOD{i}', primitives=[p]))
    for i, n_ in enumerate(('Goblin_Shadow', 'Goblin_LOD1_Shadow', 'Goblin_LOD2_Shadow', 'Goblin_LOD3_Shadow')): doc['meshes'].append(dict(name=n_, primitives=[far_prim(dict(np.load(LD / f'shadow{i}.npz')), plain=True)]))
    doc['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3], openyamm_shadow_lods=[4, 5, 6, 7])
doc['nodes'].append(dict(name='Goblin', mesh=0, skin=0)); doc['nodes'].append(dict(name='GoblinRoot', children=[0, J])); doc['scenes'].append(dict(name='Scene', nodes=[J + 1]))
for clip in [] if prop else sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); p = c[clip + '|p'] @ C.T; r, t = local(R, p); T = acc(c[clip + '|s'], 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: val = val[:1]; tt = None
            else: tt = T
            if tt is None: continue
            a['samplers'].append(dict(input=tt, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, len(R), 'frames', len(a['channels']), 'channels')
if prop:
    doc['meshes'][0]['name']='Billhook'
    doc['nodes']=[dict(name='Billhook',mesh=0)]
    doc['scenes']=[dict(nodes=[0])]
    del doc['animations'],doc['skins']
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
