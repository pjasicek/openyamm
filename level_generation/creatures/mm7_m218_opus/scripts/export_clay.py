"""Clay GLB for the checks before the UV freeze: export_clay.py [out.glb]. LOD0 in flat colours (body node `Elf`), the rig with the spear's own joint `Spear`, the spear's game mesh on that
joint for the pictures (node `SpearPreview`; the game attaches mm7_m218_spear_opus.glb there), all clips with their real seconds. Plain glTF writing, no Blender; claude_shared/gltf_venv."""
import json, struct, sys
from pathlib import Path
from scipy.spatial.transform import Rotation
from motion import *
import gear, headgear
from shapes import tri, brief, Skin
from film import SV, SF, SC, spear_frame, COL
out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'; c = dict(np.load(P / 'work/clips.npz')); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); J = len(N) + 1; names = N + ['Spear']; par = [int(x) for x in PA] + [IX['B_L_Hand']]
NAME = dict(stand='Standing', walk='Walking', run='Running', sprint='Sprint', attack='Attack', hit='Hit', fidget='Fidget', death='Death', dead='Dead')
G0, M0 = spear_frame({k: v for k, v in c.items()}, 'stand', 0); Rb = np.concatenate([np.tile(np.eye(3), (len(N), 1, 1)), np.eye(3)[None]]); Hb = np.vstack([H, H[IX['B_L_Hand']]])      # bind: every joint looks along the world's axes
blob = bytearray(); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m218_opus'), scene=0, scenes=[], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(), 'invalid number in ' + typ; d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M): q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
turn = lambda R: np.einsum('ab,...bc,dc->...ad', C, R, C)      # z up -> y up, for turns
lr, lp = local(turn(Rb)[None], (Hb @ C.T)[None])
for j in range(J): doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=[0, 0, 0, 1.]))
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: doc['nodes'][j]['children'] = ch
ib = np.tile(np.eye(4), (J, 1, 1)); ib[:, :3, 3] = -(Hb @ C.T); doc['skins'].append(dict(name='ElfRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))
def normals(V, F, sharp=None): fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n = np.zeros_like(V); [np.add.at(n, F[:, k], fn) for k in range(3)]; return nrm(np.where(np.linalg.norm(n, axis=1)[:, None] > 1e-12, n, [0, 0, 1.]))
def mat(name, col): doc['materials'].append(dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.75, baseColorFactor=[*[float(x) ** 1.6 for x in col], 1.]), **({'doubleSided': True} if name == 'Clay_twigs' else {}))); return len(doc['materials']) - 1
def lip_line(n):
    """The normals on the line between the lips change softly along it (they come from thin triangles above and below in turn and would look like teeth)."""
    i = np.load(P / 'work/low.npz')['lip']; n = n.copy(); n[i] = nrm(gaussian_filter1d(n[i], 2., axis=0, mode='nearest')); return n
V, F, W = r_['V'], r_['F'], r_['W']; part = np.array([str(x) for x in r_['parts']])[r_['part']]; pf = part[F[:, 0]].astype(object); pf[r_['eye'] == 1] = 'eye'; NV = lip_line(normals(V, F)); lf = part == 'twigs'; NV[lf] = headgear.bush_normals(Skin(), V[lf]); d_ = np.where((part == 'skin') & (W[:, [i for i, q in enumerate(N) if any(z in q for z in ('Arm', 'Hand', 'Finger'))]].sum(1) < .3), brief(V), -.05); pf[(pf == 'skin') & (d_[F].mean(1) > 0)] = 'cloth_close'; COL['cloth_close'] = COL['cloth']; prims = []
for name in dict.fromkeys(pf):
    f = F[pf == name]; vid, inv = np.unique(f, return_inverse=True); w4 = np.argsort(-W[vid], 1)[:, :4]; w = np.take_along_axis(W[vid], w4, 1); w /= w.sum(1)[:, None]; w4[w == 0] = 0; col = np.array(COL.get(name, (.7, .7, .7))); col = col if col.ndim == 1 else col[0]
    prims.append(dict(attributes=dict(POSITION=acc(V[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(NV[vid] @ C.T, 'VEC3'), JOINTS_0=acc(w4, 'VEC4', 'u1'), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat('Clay_' + name, col))); print(name, len(f), 'triangles')
b = len(doc['nodes']); doc['meshes'].append(dict(name='Elf', primitives=prims)); doc['nodes'].append(dict(name='Elf', mesh=0, skin=0)); sp = []
S = SV - [0, 0, HOLD]; SN = normals(S, SF)                 # the spear's own axes: +z to the blade, origin in the left hand's grip
for cu in np.unique(SC, axis=0): f = SF[(SC == cu).all(1)]; vid, inv = np.unique(f, return_inverse=True); sp.append(dict(attributes=dict(POSITION=acc(S[vid] @ C.T, 'VEC3', mm=True), NORMAL=acc(SN[vid] @ C.T, 'VEC3')), indices=acc(inv.reshape(-1), 'SCALAR', 'u2'), material=mat('Clay_spear', cu)))
if '--no-spear' not in sys.argv: doc['meshes'].append(dict(name='SpearPreview', primitives=sp)); doc['nodes'].append(dict(name='SpearPreview', mesh=1)); doc['nodes'][J - 1]['children'] = [b + 1]
doc['nodes'].append(dict(name='ElfRoot', children=[0, b])); doc['scenes'].append(dict(name='Scene', nodes=[len(doc['nodes']) - 1]))
for k, name in NAME.items():
    n = len(c[k + '|t']); sf = [spear_frame(c, k, f) for f in range(n)]; R = np.concatenate([c[k + '|R'], np.array([m for _, m in sf])[:, None]], 1); p = np.concatenate([c[k + '|p'], np.array([g for g, _ in sf])[:, None]], 1); r, t = local(turn(R), p @ C.T); T = acc(c[k + '|t'], 'SCALAR', mm=True); a = dict(name=name, channels=[], samplers=[])
    for j in range(J):
        for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
            if path == 'translation' and j and names[j] != 'Spear' and np.abs(val - lp[0, j]).max() < 2e-5: continue
            a['samplers'].append(dict(input=T, output=acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
    doc['animations'].append(a); print(name, n, 'frames', round(float(c[k + '|t'][-1]), 3), 's', len(a['channels']), 'channels')
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size)
