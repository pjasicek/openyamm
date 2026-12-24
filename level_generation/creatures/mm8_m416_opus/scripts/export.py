"""Step 7a: export.py [out.glb] [map folder]: LOD0 on the frozen UVs with the maps of work/maps, 63-joint rig, the attachment nodes without meshes (Crossbow with Bolt, StringL, StringR; Quiver: files of their own), sockets and all clips from work/clips.npz; scaled by K to the installed height. Key times are frame / 30, so every clip keeps its seconds."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import attach
from attach import UP, NUT, NOCK, STRAIGHT, strand, simple, crossbow
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb'; maps = P / 'work' / (sys.argv[2] if len(sys.argv) > 2 else 'maps'); g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); PN = [str(x) for x in g['parts']]; B = int(g['body'])
AT = [names.index('Crossbow'), names.index('Quiver')]; JN = [i for i in range(len(names)) if i not in AT]; assert JN == list(range(len(JN))), 'attachment bones come last'; J = len(names); JB = len(JN)
K = 1.8453 / g['v'][:B, 2].max(); fin = np.load(P / 'work/final.npz'); V, F, W = fin['v'] * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m416_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat().reshape(-1, 4)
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
def child(j, i): doc['nodes'][j].setdefault('children', []).append(i)
for k in range(J):
    if par[k] >= 0: child(int(par[k]), k)
def node(parent, **k): doc['nodes'].append(k); child(parent, len(doc['nodes']) - 1); return len(doc['nodes']) - 1
def socket(n, bone, at): j = names.index(bone); node(j, name=n, translation=(R0[j].T @ (np.asarray(at, float) * K @ C.T - p0[j])).tolist())
eye = np.mean([g['v'][g['part'] == PN.index('Eye.' + k)].mean(0) for k in 'LR'], 0); socket('Socket_Gaze', 'B_Head', eye)
for k, n in (('L', 'Left'), ('R', 'Right')): h, m = (g['pos'][names.index(f'B_{k}_{x}')] for x in ('Hand', 'Finger31')); socket('Socket_Palm_' + n, f'B_{k}_Hand', h * .35 + m * .65)
hc, hq = AT
doc['nodes'][hc]['rotation'] = quat((lr[0, hc] @ UP)[None])[0].tolist()                 # the carried files are y-up, attach.py is z-up
bv, bf, _, _ = simple('bolt'); nb = node(hc, name='Bolt', translation=(NOCK @ UP * K).tolist(), scale=[1, 1, 1]); tip = (bv - NOCK)[:, 2].max(); node(hc, name='Socket_Bolt', translation=((NOCK + [0, 0, float(tip)]) @ UP * K).tolist()); ns = {}
def srt(k, pull): M, a = strand(k, STRAIGHT + (NUT - STRAIGHT) * pull); l = np.linalg.norm(M[:, 1]); return UP.T @ (M / [1, l, 1]), l, a @ UP * K
for k in 'LR': v, f, _, _ = simple('string_' + k.lower()); M, l, a = srt(k, 1.); ns[k] = node(hc, name='String' + k, translation=a.tolist(), rotation=quat(M[None])[0].tolist(), scale=[1, float(l * K), 1])
ib = np.zeros((JB, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0[:JB].transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0[:JB], p0[:JB]); doc['skins'].append(dict(name='Rig', joints=JN, skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(JB, 16), 'MAT4'))); prims = []
from region_names import MATS
def tex(f):
    doc['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((maps / f).read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
doc.update(textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); assert np.array_equal(fin['f'], F) and (np.abs(fin['v'] - g['v']).max(1) > 1e-6).sum() < 60, 'run prep.py'
for which, (mat, stem, *_) in MATS.items():
    q = np.load(P / f'work/geo_{which}.npz'); vi = q['f'].ravel(); uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, inv = np.unique(np.c_[vi, np.round(uv, 6)], axis=0, return_inverse=True); vid = key[:, 0].astype(int); N = fin['nrm'][vid]; N = N / np.linalg.norm(N, axis=1)[:, None]; w8 = W[vid][:, :JB]
    top = np.argsort(-w8, 1)[:, :4]; w = np.take_along_axis(w8, top, 1).astype(float); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    doc['materials'].append(dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(f'{stem}_basecolor.png'), metallicRoughnessTexture=tex(f'{stem}_orm.png')), normalTexture=tex(f'{stem}_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
    prims.append(dict(attributes=dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(N @ C.T, 'VEC3'), TEXCOORD_0=acc(key[:, 1:], 'VEC2'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=len(prims))); print(which, len(q['f']), 'tris', len(vid), 'verts')
doc['meshes'].append(dict(name='PirateCrossbowwoman', primitives=prims)); doc['nodes'].append(dict(name='PirateCrossbowwoman', mesh=0, skin=0)); doc['nodes'].append(dict(name='Root', children=[0, len(doc['nodes']) - 1])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); r, t = local(R, c[clip + '|p'] * K @ C.T); n = len(R); tt = np.arange(n) / 30; T = acc(tt, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    def chan(nd, path, val, typ, inp=None, mode='LINEAR'): a['samplers'].append(dict(input=T if inp is None else inp, output=acc(val, typ), interpolation=mode)); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=nd, path=path)))
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j] @ UP if j == hc else r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            if path == 'rotation' and j == hc: assert np.abs(r[:, j] - lr[0, j]).max() < 1e-5, 'the crossbow left the hand'
            chan(j, path, val, typ)
    b, q = c[clip + '|bolt'], c[clip + '|pull']; chan(nb, 'scale', np.repeat(b[:, None], 3, 1), 'VEC3', mode='STEP')     # the bolt is there or gone, nothing between
    for k in 'LR': S = [srt(k, x) for x in q]; chan(ns[k], 'rotation', quat(np.array([x[0] for x in S])), 'VEC4'); chan(ns[k], 'scale', np.array([[1, x[1] * K, 1] for x in S]), 'VEC3')
    doc['animations'].append(a); print(clip, round((n - 1) / 30, 3), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('scale', round(K, 5), 'joints', JB, 'body tris', int((F[:, 0] < B).sum()), 'all', len(F), 'WROTE', out, out.stat().st_size)
