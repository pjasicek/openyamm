"""The sword as a file of its own: sword_glb.py [out.glb] -> export/mm8_m456_sword_opus.glb. Blade along +y, guard along x, origin in the middle of the grip, as the installed attachment; it hangs on the figure's node `Sword`
without any offset. Mirrored like the figure (clay_glb.py). Flat clay colours until it is painted."""
import json, struct, sys
from pathlib import Path
import numpy as np
from nb import normals, W as WK
import shot
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm8_m456_sword_opus.glb'; d = np.load(WK / 'props/parts/Sword.npz'); v = d['lv'] * [1, 1, -1]; T, M = [], []
for q, m in zip(d['lf'], d['lm']): t = [q[:3]] if q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]]; T += t; M += [str(m)] * len(t)
T, M = np.array(T)[:, ::-1], np.array(M); n = normals(v, T); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; blob = bytearray(); ac, bv, ms, pr = [], [], [], []
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); blob.extend(b'\0' * (-len(blob) % 4)); bv.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes()); ac.append(dict(bufferView=len(bv) - 1, componentType={'f4': 5126, 'u2': 5123}[comp], count=len(a), type=typ, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(ac) - 1
for m in np.unique(M):
    u, i = np.unique(T[M == m], return_inverse=True); pr.append(dict(attributes=dict(POSITION=acc(v[u], 'VEC3', mm=True), NORMAL=acc(n[u], 'VEC3')), indices=acc(i.reshape(-1), 'SCALAR', 'u2'), material=len(ms))); ms.append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[*[float(x) for x in shot.COL.get(m, (.6, .6, .6))], 1], metallicFactor=0, roughnessFactor=1)))
blob.extend(b'\0' * (-len(blob) % 4)); js = json.dumps(dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m456_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Sword', mesh=0)], meshes=[dict(name='Sword', primitives=pr)], accessors=ac, bufferViews=bv, materials=ms, buffers=[dict(byteLength=len(blob))]), separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, len(T), 'triangles, blade tip at', v[:, 1].max().round(3), 'pommel', v[:, 1].min().round(3))
