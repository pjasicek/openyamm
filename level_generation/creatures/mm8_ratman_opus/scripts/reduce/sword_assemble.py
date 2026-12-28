"""sword_assemble.py <base.glb> <out.glb> <maps dir>: adds LOD1 to LOD3 with their own small textures to the finished sword. Nothing that the base holds is touched."""
import sys, copy; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
g = Glb(sys.argv[1]); d = g.d; D = Path(sys.argv[3]); m0 = d['meshes'][0]; assert len(d['meshes']) == 1; lods = []
def tex(f): b = f.read_bytes(); g.B.extend(bytes(-len(g.B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B.extend(b); d['images'].append(dict(name=f.stem, mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); return len(d['textures']) - 1
for l in '123':
    z = np.load(D / f'Lsword{l}_Sword.npz'); q = copy.deepcopy(d['materials'][0]); q['name'] += f'_LOD{l}'; ids = {k: tex(D / f'Lsword{l}_ratman_sword_{k}.png') for k in ('basecolor', 'orm', 'normal')}; q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=ids['basecolor']); q['pbrMetallicRoughness']['metallicRoughnessTexture'] = dict(index=ids['orm']); q['normalTexture'] = dict(index=ids['normal']); d['materials'].append(q)
    d['meshes'].append(dict(name=f"{m0['name']}_LOD{l}", primitives=[dict(attributes=dict(POSITION=g.add(z['p'], 'VEC3', mm=True), NORMAL=g.add(z['n'], 'VEC3'), TEXCOORD_0=g.add(z['uv'], 'VEC2')), indices=g.add(z['f'].reshape(-1), 'SCALAR', 5123), material=len(d['materials']) - 1)])); lods.append(len(d['meshes']) - 1)
m0['extras'] = dict(openyamm_lods=lods); g.write(sys.argv[2]); print(Path(sys.argv[2]).name, [d['accessors'][m['primitives'][0]['indices']]['count'] // 3 for m in d['meshes']], Path(sys.argv[2]).stat().st_size // 1024, 'KiB')
