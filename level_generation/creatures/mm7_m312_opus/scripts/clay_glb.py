"""clay_glb.py [out.glb]: LOD0 with rig and all clips as a plain GLB in part colours, for the shared gates before the UVs exist (y up, looking along +z, metres)."""
from geo import *
import json, struct, sys
from scipy.spatial.transform import Rotation as Ro
out = sys.argv[1] if len(sys.argv) > 1 else str(P / 'work/clay.glb'); g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/clips.npz'); nm = [str(x) for x in g['names']]; par = g['parent']; C = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])
V, F, W = g['v'] @ C.T, g['f'], g['w']; part = g['part'][F[:, 0]]; J4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, J4, 1); w4 /= w4.sum(1)[:, None]; J4 = np.where(w4 > 0, J4, 0); N = g['n'] @ C.T; R0, p0 = C @ g['R'], g['pos'] @ C.T
buf = bytearray(); views, accs = [], []
def add(a, ct, ty, target=None, mm=False):
    while len(buf) % 4: buf.append(0)
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes) | ({'target': target} if target else {})); buf.extend(a.tobytes()); accs.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty) | (dict(min=a.reshape(len(a), -1).min(0).tolist(), max=a.reshape(len(a), -1).max(0).tolist()) if mm else {})); return len(accs) - 1
f4 = lambda a: np.ascontiguousarray(a, '<f4')
at = dict(POSITION=add(f4(V), 5126, 'VEC3', 34962, True), NORMAL=add(f4(N), 5126, 'VEC3', 34962), JOINTS_0=add(np.ascontiguousarray(J4, 'u1'), 5121, 'VEC4', 34962), WEIGHTS_0=add(f4(w4), 5126, 'VEC4', 34962))
mats, prims = [], []
for i, n in enumerate(map(str, g['parts'])):
    k = part == i
    if k.any(): mats.append(dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*(np.array(g['col'][k][0], float) ** 2.2).round(4).tolist(), 1.], metallicFactor=0., roughnessFactor=.8))); prims.append(dict(attributes=at, indices=add(np.ascontiguousarray(F[k].ravel(), '<u2'), 5123, 'SCALAR', 34963), material=len(mats) - 1))
def local(R, p):
    """(n,J) world -> parent space"""
    q, t = R.copy(), p.copy()
    for i, a in enumerate(par):
        if a >= 0: q[:, i] = np.swapaxes(R[:, a], -1, -2) @ R[:, i]; t[:, i] = np.einsum('nba,nb->na', R[:, a], p[:, i] - p[:, a])
    return q, t
q0, t0 = local(R0[None], p0[None]); nodes = [dict(name=n, translation=t0[0, i].tolist(), rotation=Ro.from_matrix(q0[0, i]).as_quat().tolist()) for i, n in enumerate(nm)]
for i, a in enumerate(par):
    if a >= 0: nodes[a].setdefault('children', []).append(i)
nodes.append(dict(name='mm7_m312_LOD0', mesh=0, skin=0)); ib = np.zeros((len(nm), 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = np.swapaxes(R0, 1, 2); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0); skin = dict(inverseBindMatrices=add(f4(np.swapaxes(ib, 1, 2).reshape(-1, 16)), 5126, 'MAT4'), joints=list(range(len(nm))), skeleton=0); anims = []
for c in sorted({k.split('|')[0] for k in d.files}):
    q, t = local(C @ d[c + '|R'], d[c + '|p'] @ C.T); n = len(q); ti = add(f4(np.arange(n)[:, None] / 30), 5126, 'SCALAR', None, True); ch, sa = [], []
    for i in range(len(nm)):
        r = Ro.from_matrix(q[:, i]).as_quat()
        for f in range(1, n):
            if r[f] @ r[f - 1] < 0: r[f] = -r[f]
        sa.append(dict(input=ti, output=add(f4(r), 5126, 'VEC4'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='rotation')))
        if np.abs(t[:, i] - t0[0, i]).max() > 1e-5: sa.append(dict(input=ti, output=add(f4(t[:, i]), 5126, 'VEC3'), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path='translation')))
    anims.append(dict(name={'Running': 'Jog'}.get(c, c), channels=ch, samplers=sa))
while len(buf) % 4: buf.append(0)
js = json.dumps(dict(asset=dict(version='2.0', generator='clay_glb'), scene=0, scenes=[dict(nodes=[0, len(nm)])], nodes=nodes, meshes=[dict(name='mm7_m312_LOD0', primitives=prims)], skins=[skin], materials=mats, animations=anims, buffers=[dict(byteLength=len(buf))], bufferViews=views, accessors=accs)).encode(); js += b' ' * (-len(js) % 4)
open(out.replace('.glb', '_look.glb'), 'wb').write((lambda j: struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))(js.replace(b'mm7_m312_LOD0', b'mm7_m312_Main')))   # look_check hides everything called LOD
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)); print(out, 'triangles', len(F), 'clips', [a['name'] for a in anims])
