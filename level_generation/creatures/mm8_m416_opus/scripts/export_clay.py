"""Clay GLB for the checks at STOP A: export_clay.py [out.glb]: game mesh in part colours, 63-joint rig, the five attachments as nodes of their own (Crossbow under the right hand with Bolt, StringL, StringR; Quiver under the pelvis), sockets, all clips; scaled to the installed height. No UVs yet."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import attach
from attach import UP, NUT, NOCK, STRAIGHT, strand, simple, crossbow
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['names']]; par = g['parent'].astype(int); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); PN = [str(x) for x in g['parts']]; B = int(g['body'])
AT = [names.index('Crossbow'), names.index('Quiver')]; JN = [i for i in range(len(names)) if i not in AT]; assert JN == list(range(len(JN))), 'attachment bones come last'; J = len(names); JB = len(JN)
K = 1.8453 / g['v'][:B, 2].max(); V, F, W = g['v'] * K, g['f'], g['w']; blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m416_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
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
def prim(v, f, name, col, w=None):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, k], fn) for k in range(3)]; q = np.linalg.norm(N, axis=1); N[q < 1e-12] = [0, 0, 1]; N /= np.linalg.norm(N, axis=1)[:, None]
    m = next((i for i, x in enumerate(doc['materials']) if x['name'] == name), None)
    if m is None: doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[*map(float, np.asarray(col) ** 2.2), 1.], metallicFactor=0, roughnessFactor=.8))); m = len(doc['materials']) - 1
    a = dict(POSITION=acc(v, 'VEC3', mm=True), NORMAL=acc(N, 'VEC3'))
    if w is not None: top = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, top, 1).astype(float); w /= w.sum(1)[:, None]; top[w == 0] = 0; a.update(JOINTS_0=acc(top, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4'))
    return dict(attributes=a, indices=acc(f.reshape(-1), 'SCALAR', 'u2'), material=m)
lr, lp = local(R0[None], p0[None])
for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist()))
def child(j, i): doc['nodes'][j].setdefault('children', []).append(i)
for k in range(J):
    if par[k] >= 0: child(int(par[k]), k)
def node(parent, **k): doc['nodes'].append(k); child(parent, len(doc['nodes']) - 1); return len(doc['nodes']) - 1
def socket(n, bone, at): j = names.index(bone); node(j, name=n, translation=(R0[j].T @ (np.asarray(at, float) * K @ C.T - p0[j])).tolist())
eye = np.mean([g['v'][g['part'] == PN.index('Eye.' + k)].mean(0) for k in 'LR'], 0); socket('Socket_Gaze', 'B_Head', eye)
for k, n in (('L', 'Left'), ('R', 'Right')): h, m = (g['pos'][names.index(f'B_{k}_{x}')] for x in ('Hand', 'Finger31')); socket('Socket_Palm_' + n, f'B_{k}_Hand', h * .35 + m * .65)
# attachments: vertices in the frame of their node
def rigid(j, pick):
    ps = []
    for i, n in enumerate(PN):
        if pick(n): fi = F[g['part'][F[:, 0]] == i]; vi, inv = np.unique(fi, return_inverse=True); ps.append(prim((V[vi] - g['pos'][j] * K) @ g['R'][j], inv.reshape(-1, 3), n, g['col'][i]))
    return ps
def mesh(n, ps): doc['meshes'].append(dict(name=n, primitives=ps)); return len(doc['meshes']) - 1
hc, hq = AT; doc['nodes'][hc]['mesh'] = mesh('Crossbow', rigid(hc, lambda n: n == 'X.Crossbow')); doc['nodes'][hq]['mesh'] = mesh('Quiver', rigid(hq, lambda n: n.startswith('Quiver')))
def cat(ps):                                                  # one mesh per attachment part list stays; materials by part
    return ps
bv, bf, _, _ = simple('bolt'); nb = node(hc, name='Bolt', mesh=mesh('Bolt', [prim((bv - NOCK) * K, bf, 'Bolt', (.62, .55, .42))]), translation=(NOCK * K).tolist(), scale=[1, 1, 1]); tip = (bv - NOCK)[:, 2].max(); node(hc, name='Socket_Bolt', translation=(NOCK * K + [0, 0, float(tip * K)]).tolist()); ns = {}
def srt(k, pull): M, a = strand(k, STRAIGHT + (NUT - STRAIGHT) * pull); l = np.linalg.norm(M[:, 1]); return M / [1, l, 1], l, a * K
for k in 'LR': v, f, _, _ = simple('string_' + k.lower()); M, l, a = srt(k, 1.); ns[k] = node(hc, name='String' + k, mesh=mesh('String' + k, [prim(v @ UP * [K, 1, K], f, 'String', (.75, .72, .62))]), translation=a.tolist(), rotation=quat(M[None])[0].tolist(), scale=[1, float(l * K), 1])
ib = np.zeros((JB, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0[:JB].transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0[:JB], p0[:JB]); doc['skins'].append(dict(name='Rig', joints=JN, skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(JB, 16), 'MAT4'))); prims = []
for i, n in enumerate(PN):
    fi = F[g['part'][F[:, 0]] == i]
    if fi[0, 0] >= B: continue
    vi, inv = np.unique(fi, return_inverse=True); prims.append(prim(V[vi] @ C.T, inv.reshape(-1, 3), n, g['col'][i], W[vi][:, :JB]))
doc['nodes'].append(dict(name='PirateCrossbowwoman', mesh=mesh('LOD0', prims), skin=0)); doc['nodes'].append(dict(name='Root', children=[0, len(doc['nodes']) - 1])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for clip in sorted({k.split('|')[0] for k in c.files}):
    R = np.einsum('ab,fjbc->fjac', C, c[clip + '|R']); r, t = local(R, c[clip + '|p'] * K @ C.T); n = len(R); tt = np.arange(n) / 30; T = acc(tt, 'SCALAR', mm=True); a = dict(name=clip, channels=[], samplers=[])
    def chan(nd, path, val, typ, inp=None, mode='LINEAR'): a['samplers'].append(dict(input=T if inp is None else inp, output=acc(val, typ), interpolation=mode)); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=nd, path=path)))
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and np.abs(val - lp[0, j]).max() < 2e-5: continue
            if path == 'rotation' and j == hc: assert np.abs(r[:, j] - lr[0, j]).max() < 1e-5, 'the crossbow left the hand'
            chan(j, path, val, typ)
    b, q = c[clip + '|bolt'], c[clip + '|pull']; chan(nb, 'scale', np.repeat(b[:, None], 3, 1), 'VEC3', mode='STEP')     # the bolt is there or gone, nothing between
    for k in 'LR': S = [srt(k, x) for x in q]; chan(ns[k], 'rotation', quat(np.array([x[0] for x in S])), 'VEC4'); chan(ns[k], 'scale', np.array([[1, x[1] * K, 1] for x in S]), 'VEC3')
    doc['animations'].append(a); print(clip, round((n - 1) / 30, 3), 's', len(a['channels']), 'channels')
if 'body' in out.stem:                                        # the model as it will be installed: the attachment nodes without their meshes
    [x.pop('mesh', None) for x in doc['nodes'] if x['name'] != 'PirateCrossbowwoman']; doc['meshes'] = [m for m in doc['meshes'] if m['name'] == 'LOD0']; next(x for x in doc['nodes'] if x['name'] == 'PirateCrossbowwoman')['mesh'] = 0
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('scale', round(K, 5), 'joints', JB, 'body tris', int((F[:, 0] < B).sum()), 'all', len(F), 'WROTE', out, out.stat().st_size)
