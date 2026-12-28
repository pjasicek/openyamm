"""Step 4b: sword and arrows as their own GLBs in clay colours, for the gates before the paint (painted: export_props_painted.py). export_props.py <out dir>: axes as the engine attaches them (glTF y = the props' z)."""
import json, struct, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; O = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/export'; O.mkdir(exist_ok=True, parents=True); COL = dict(Blade=[.55, .56, .58, 1], Guard=[.45, .46, .48, 1], Grip=[.10, .08, .07, 1], Ring=[.62, .46, .20, 1], Shaft=[.45, .33, .22, 1], Feather=[.85, .85, .9, 1])
for part, name, node in (('sword', 'mm7_m398_sword_opus', 'Sword'), ('arrow_high', 'mm7_m398_arrows_opus', 'Arrows'), ('arrow_flank', 'mm7_m398_arrows_flank_opus', 'ArrowsFlank')):
    z = np.load(P / f'work/s_{part}.npz', allow_pickle=True); blob = bytearray(); d = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=node, mesh=0)], meshes=[dict(name=node, primitives=[])], accessors=[], bufferViews=[], materials=[])
    def acc(a, typ, comp, mm=False):
        a = np.ascontiguousarray(a, comp); blob.extend(b'\0' * (-len(blob) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes()); e = dict(bufferView=len(d['bufferViews']) - 1, componentType={'f4': 5126, 'u2': 5123}[comp], count=len(a), type=typ)
        if mm: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        d['accessors'].append(e); return len(d['accessors']) - 1
    for n in map(str, z['names']):
        v, f = z[n + '|lv'], z[n + '|lf']; v = v @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); thr = .7 if n in ('Blade', 'Guard', 'Feather') else -.1; N = np.array([(lambda q: q / (np.linalg.norm(q) + 1e-15))(fn[[j for j in range(len(f)) if x in f[j] and un[j] @ un[i] > thr]].sum(0)) for i in range(len(f)) for x in f[i]])
        d['materials'].append(dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=COL[n.split('.')[0]], metallicFactor=0, roughnessFactor=.7))); d['meshes'][0]['primitives'].append(dict(attributes=dict(POSITION=acc(v[f.ravel()], 'VEC3', 'f4', True), NORMAL=acc(N, 'VEC3', 'f4')), indices=acc(np.arange(f.size), 'SCALAR', 'u2'), material=len(d['materials']) - 1))
    blob.extend(b'\0' * (-len(blob) % 4)); d['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(d).encode(); js += b' ' * (-len(js) % 4); (O / (name + '.glb')).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print(name)
