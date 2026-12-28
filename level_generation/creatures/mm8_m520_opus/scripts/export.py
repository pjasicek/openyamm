"""export.py [out.glb] [rock.glb]: the painted LOD0 with three materials (Cyclops body 2K, CyclopsHead 1K, CyclopsTrim 1K), rig, sockets and clips from work/panel (mouth.py) + work/maps, and the painted boulder. Copies seen from behind use the texels of their own front. Tiers come after it (region_variants.py, paint.sh)."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; g = np.load(P / 'work/panel/rig_cover.npz'); c = np.load(P / 'work/panel/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); PN = [str(x) for x in g['parts']]
S0 = np.einsum('vj,jab,vb->va', g['w'], c['Standing|R'][0] @ g['R'].transpose(0, 2, 1), g['v']) + g['w'] @ (c['Standing|p'][0] - np.einsum('jab,jbc,jc->ja', c['Standing|R'][0], g['R'].transpose(0, 2, 1), g['pos'])); K = 2.388724 / float(S0[:, 2].max()); V, F, W = g['v'] * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m520_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], skins=[], animations=[]); MAPS = P / 'work/maps'
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def tex(f): doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((MAPS / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
def material(name, stem): doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
def corners(f, n, uv, V_): key, inv = np.unique(np.c_[f.ravel(), np.round(n.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2) * [1, -1] + [0, 1], 6)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); m = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]; return vi, V_[vi], m, key[:, 4:], inv.reshape(-1, 3)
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
socket('Socket_Gaze', 'B_Head', g['v'][g['part'] == PN.index('Eye')].mean(0))
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
base_n = len(F) - len(g['cover'])
for which, mat, stem in (('Body', 'Cyclops', 'cyc'), ('Head', 'CyclopsHead', 'cyc_head'), ('Trim', 'CyclopsTrim', 'cyc_trim')):
    q = np.load(P / f'work/panel/geo_{which}.npz'); at = np.full(base_n, -1); at[q['fid']] = np.arange(len(q['fid'])); c_ = at[g['cover']]; c_ = c_[c_ >= 0]; f_ = np.concatenate([q['f'], q['f'][c_][:, ::-1]]); n_ = np.concatenate([q['n'], -q['n'][c_][:, ::-1]]); uv_ = np.concatenate([q['uv'], q['uv'][c_][:, ::-1]]); vi, v, n, uv, f = corners(f_, n_, uv_, V)
    top = np.argsort(-W[vi], 1)[:, :4]; w = np.take_along_axis(W[vi], top, 1).astype(float); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0; material(mat, stem)
    prims.append(dict(attributes=dict(POSITION=acc(v @ C.T, 'VEC3', mm=True), NORMAL=acc(n @ C.T, 'VEC3'), TEXCOORD_0=acc(uv, 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(f.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(f), 'triangles', len(vi), 'vertices, turned copies', len(c_))
doc['meshes'].append(dict(name='Cyclops', primitives=prims)); doc['nodes'].append(dict(name='Cyclops', mesh=0, skin=0)); JB = names.index('Boulder'); doc['nodes'].append(dict(name='Rig', children=[len(doc['nodes']) - 1, 0, JB])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for clip in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    RA, pA = c[clip + '|R'].copy(), c[clip + '|p'].copy(); R = np.einsum('ab,fjbc->fjac', C, RA); r, t = local(R, pA * K @ C.T); ts = np.asarray(c[clip + '|s'], float) if clip + '|s' in c.files else np.arange(len(R)) / 30; T = acc(ts, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            tm = T
            a['samplers'].append(dict(input=tm, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    vis = np.asarray(c[clip + '|vis'], float) if clip + '|vis' in c.files else np.zeros(len(R)); a['samplers'].append(dict(input=T, output=acc(np.repeat(vis[:, None], 3, 1), 'VEC3'), interpolation='STEP')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=JB, path='scale')))
    doc['animations'].append(a); print(clip, round(float(ts[-1]), 4), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); (P / 'work/scale.txt').write_text(str(K)); print('scale', round(K, 5), 'tris', len(F), 'WROTE', out, out.stat().st_size)

doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m520_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Boulder', mesh=0)], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); blob = bytearray()      # the rock: own file, same scale, own axes (its joint carries it)
q = np.load(P / 'work/panel/geo_Rock.npz'); vi, v, n, uv, f = corners(q['f'], q['n'], q['uv'], q['v'] * K); material('Boulder', 'cyc_rock'); doc['meshes'].append(dict(name='Boulder', primitives=[dict(attributes=dict(POSITION=acc(v, 'VEC3', mm=True), NORMAL=acc(n, 'VEC3'), TEXCOORD_0=acc(uv, 'VEC2')), indices=acc(f.ravel(), 'SCALAR', 'u2'), material=0)]))
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); o2 = Path(sys.argv[2]) if len(sys.argv) > 2 else P / 'export/mm8_m520_boulder.glb'; o2.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', o2, len(f), 'triangles')
