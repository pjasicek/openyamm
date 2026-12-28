"""Clay GLB for the checks at STOP A: export_clay.py [out.glb]: game mesh in part colours, rig, sockets and all clips from work/rig.npz + work/clips.npz, scaled to the installed height. No UVs yet."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm6_natf.glb'; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(names); PN = [str(x) for x in g['parts']]
K = (177.1/107.88625268173915) / float(np.load(P/'work/height.npy')); V, F, W = g['v'] * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_natf_astra'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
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
eye = np.mean([g['v'][g['part'] == PN.index('Eye.' + k)].mean(0) for k in 'LR'], 0); socket('Socket_Gaze', 'B_Head', eye)
for k, n in (('L', 'Left'), ('R', 'Right')): j = names.index(f'B_{k}_Hand'); h, m = (g['pos'][names.index(f'B_{k}_{x}')] for x in ('Hand', 'Finger31')); socket(f'Socket_{n}Palm', f'B_{k}_Hand', h * .35 + m * .65 + g['R'][j][:, 2] * .035)      # a little out of the palm
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); doc['skins'].append(dict(name='Rig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); prims = []
from collections import OrderedDict
# skin, lining and what else is cut from the skin shade as one surface
hide=[PN.index(q) for q in ('Skin','Lining','Back','Armour') if q in PN]
hf=F[np.isin(g['part'][F[:,0]],hide)]; hi=np.unique(hf); _,same=np.unique(np.round(g['v'][hi]*1e6).astype(np.int64),axis=0,return_inverse=True); same=same.ravel()
hn=np.cross(V[hf[:,1]]-V[hf[:,0]],V[hf[:,2]]-V[hf[:,0]]); sumn=np.zeros((same.max()+1,3)); where=np.zeros(len(V),int); where[hi]=same
for k in range(3): np.add.at(sumn,where[hf[:,k]],hn)
sumn/=np.maximum(np.linalg.norm(sumn,axis=1),1e-12)[:,None]
for i, n in enumerate(PN):
    fi = F[g['part'][F[:, 0]] == i]; vi, inv = np.unique(fi, return_inverse=True); f = inv.reshape(-1, 3); v = V[vi]; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, k], fn) for k in range(3)]; q = np.linalg.norm(N, axis=1); N[q < 1e-12] = [0, 0, 1]; N /= np.linalg.norm(N, axis=1)[:, None]
    if i in hide: N = sumn[where[vi]]
    if n == 'Skin': from face_normals import face_normals; N = face_normals(g['v'][vi], N)
    top = np.argsort(-W[vi], 1)[:, :4]; w = np.take_along_axis(W[vi], top, 1).astype(float); w /= w.sum(1)[:, None]; top[w == 0] = 0; doc['materials'].append(dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*map(float, g['col'][i] ** 2.2), 1.], metallicFactor=0, roughnessFactor=.8)))
    prims.append(dict(attributes=dict(POSITION=acc(v @ C.T, 'VEC3', mm=True), NORMAL=acc(N @ C.T, 'VEC3'), JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(f.reshape(-1), 'SCALAR', 'u2'), material=i))
i=PN.index('Loin')
a=prims[i]
fi=F[g['part'][F[:,0]]==i]
vi,inv=np.unique(fi,return_inverse=True)
f=inv.reshape(-1,3)
v=V[vi]
fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
inside=fn[:,1]>1e-8
a['indices']=acc(f[~inside].reshape(-1),'SCALAR','u2')
prims.append(dict(attributes=a['attributes'],indices=acc(f[inside].reshape(-1),'SCALAR','u2'),material=len(PN)))
doc['materials'].append(dict(name='LoinInside',pbrMetallicRoughness=dict(baseColorFactor=[.041,.043,.009,1.],metallicFactor=0,roughnessFactor=.9)))
doc['meshes'].append(dict(name='Natf', primitives=prims)); doc['nodes'].append(dict(name='Natf', mesh=0, skin=0)); doc['nodes'].append(dict(name='Root', children=[0, len(doc['nodes']) - 1])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for clip in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    RA, pA = c[clip + '|R'].copy(), c[clip + '|p'].copy(); R = np.einsum('ab,fjbc->fjac', C, RA); r, t = local(R, pA * K @ C.T); ts = np.asarray(c[clip + '|s'], float) if clip + '|s' in c.files else np.arange(len(R)) / 30; T = acc(ts, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            tm = T
            a['samplers'].append(dict(input=tm, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(clip, round(float(ts[-1]), 4), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('scale', round(K, 5), 'tris', len(F), 'WROTE', out, out.stat().st_size)

from geo import Mesh, tri
if True:                                          # blade and shield: own files, same scale, own axes (their joints carry them)
    for nm in ('blade', 'shield'):
        doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_natf_astra'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=f'mm6_natf_{nm}', mesh=0)], meshes=[dict(name=f'mm6_natf_{nm}_LOD0', primitives=[])], accessors=[], bufferViews=[], materials=[]); blob = bytearray(); tot = 0
        for n, (v, f, col) in Mesh.load(P / f'work/{nm}.npz').p.items():
            f = tri(f); tot += len(f); v = v[f].reshape(-1, 3) * K; fn = np.cross(v[1::3] - v[::3], v[2::3] - v[::3]); N = np.repeat(fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None], 3, 0); N[np.linalg.norm(N, axis=1) < .5] = [0, 0, 1]
            if n in ('Ring','Pommel'):
                _,own=np.unique(np.round(v*1e6).astype(np.int64),axis=0,return_inverse=True); own=own.ravel(); N=np.zeros((own.max()+1,3)); np.add.at(N,own,np.repeat(fn,3,0)); N=N[own]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
            doc['materials'].append(dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*(np.array(col, float) ** 2.2).tolist(), 1.], metallicFactor=0, roughnessFactor=.6))); doc['meshes'][0]['primitives'].append(dict(attributes=dict(POSITION=acc(v, 'VEC3', mm=True), NORMAL=acc(N, 'VEC3')), indices=acc(np.arange(len(v)), 'SCALAR', 'u2'), material=len(doc['materials']) - 1))
        blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); o2 = out.parent / f'mm6_natf_{nm}_astra.glb'; o2.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', o2, tot, 'triangles')
