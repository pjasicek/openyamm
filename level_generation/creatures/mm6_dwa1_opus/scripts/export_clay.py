"""Clay GLB for the gates before the UVs exist: export_clay.py [out.glb]. Mesh with smooth normals per part, rig, clips, one vertex colour per
part. Plain glTF writing, run with claude_shared/gltf_venv. Metres, y up."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/clay.glb'; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; par = g['parent'].astype(int); J = len(N); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); bl = bytearray(); D = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_dwa1_opus clay'), scene=0, accessors=[], bufferViews=[], animations=[])
def acc(a, typ, ct, mm=False):
    a = np.ascontiguousarray(a); bl.extend(b'\0' * (-len(bl) % 4)); D['bufferViews'].append(dict(buffer=0, byteOffset=len(bl), byteLength=a.nbytes)); bl.extend(a.tobytes()); d = dict(bufferView=len(D['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    D['accessors'].append(d); return len(D['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q.astype('f4')
def local(R, p):
    r, t = R.copy(), p.copy()
    for j in range(J):
        k = par[j]
        if k >= 0: r[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); t[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return r, t
R0, p0 = C @ g['R'], g['pos'] @ C.T; r, t = local(R0[None], p0[None]); D['nodes'] = [dict(name=N[j], translation=t[0, j].tolist(), rotation=quat(r[:, j])[0].tolist()) for j in range(J)]
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]
    if ch: D['nodes'][j]['children'] = ch
V, F = g['v'], g['f']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V, float); [np.add.at(vn, F[:, k], fn) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; vn[np.linalg.norm(vn, axis=1) < .5] = (0, 0, 1)
top = np.argsort(-g['w'], 1)[:, :4]; w = np.take_along_axis(g['w'], top, 1).astype('f4'); w /= w.sum(1)[:, None]; top = np.where(w > 0, top, 0)
RGB = dict(Skin=(.45, .27, .18), Hand=(.45, .27, .18), Arm=(.45, .27, .18), Eye=(.6, .6, .6), CollarStud=(.42, .3, .08), BandStud=(.4, .42, .46), Beard=(.02, .02, .022), Moustache=(.03, .03, .032), Brow=(.02, .02, .022), Hair=(.02, .02, .022), Collar=(.19, .05, .03), Belt=(.19, .05, .03), Bracer=(.19, .05, .03), BootCuff=(.33, .2, .07), BootSole=(.05, .03, .02), Boot=(.17, .05, .025), Leg=(.02, .1, .1), Tunic=(.05, .17, .04), Skirt=(.05, .17, .04), Helm=(.36, .38, .42), Spike=(.4, .42, .46)); GOLD = ('_top', '_low', 'Rings', 'Buckle', 'Band', 'Knob'); pn = [str(x) for x in g['parts']]
def rgb(n): return RGB[n] if n in ('BandStud', 'CollarStud') else (.42, .3, .08) if any(k in n for k in GOLD) else next((v for k, v in RGB.items() if n.startswith(k)), (.24, .26, .3))
col = np.array([rgb(n) for n in pn], 'f4')[g['part']]
at = dict(POSITION=acc((V @ C.T).astype('f4'), 'VEC3', 5126, True), NORMAL=acc((vn @ C.T).astype('f4'), 'VEC3', 5126), COLOR_0=acc(col, 'VEC3', 5126), JOINTS_0=acc(top.astype('u1'), 'VEC4', 5121), WEIGHTS_0=acc(w, 'VEC4', 5126)); ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
D['materials'] = [dict(name='Clay', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.8))]; D['meshes'] = [dict(name='Dwarf', primitives=[dict(attributes=at, indices=acc(F.astype('<u4').ravel(), 'SCALAR', 5125), material=0)])]; D['skins'] = [dict(joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16).astype('f4'), 'MAT4', 5126))]; D['nodes'] += [dict(name='Dwarf', mesh=0, skin=0), dict(name='Root', children=[0, J])]; D['scenes'] = [dict(nodes=[J + 1])]
for k in sorted({x.split('|')[0] for x in c.files}):
    R, p = np.einsum('ab,fjbc->fjac', C, c[k + '|R']), c[k + '|p'] @ C.T; r, t = local(R, p); T = acc((np.arange(len(R)) / 30).astype('f4'), 'SCALAR', 5126, True); a = dict(name=k, channels=[], samplers=[]); D['animations'].append(a)
    for j in range(J):
        for path, v, ty in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j].astype('f4'), 'VEC3')): a['samplers'].append(dict(input=T, output=acc(v, ty, 5126), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
np.save(P / 'work/clay_parts.npy', np.array(pn)[g['part']][F[:, 0]]); bl.extend(b'\0' * (-len(bl) % 4)); D['buffers'] = [dict(byteLength=len(bl))]; js = json.dumps(D).encode(); js += b' ' * (-len(js) % 4); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bl)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bl), 0x004E4942) + bl); print('CLAY', out, len(F), 'tris', len(bl) // 1024, 'KB')
