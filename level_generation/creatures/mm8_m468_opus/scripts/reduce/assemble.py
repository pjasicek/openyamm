"""assemble.py <base.glb> <out.glb> <dir> [levels] [shadow dir]: adds LOD1 to LOD3 (own materials, small textures, all three tiers) and the four shadow meshes to the finished body. Nothing that the base holds is touched."""
import sys, json, copy; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); from glblib import Glb
base, out, D = sys.argv[1:4]; lv = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '1,2,3').split(',')]; SH = Path(sys.argv[5]) if len(sys.argv) > 5 else None; g = Glb(base); d = g.d; m0 = d['meshes'][0]; assert len(d['meshes']) == 1; STEM = dict(Body='m468', Head='m468_head'); base_mats = len(d['materials'])
def tex(f): b = Path(f).read_bytes(); g.B.extend(bytes(-len(g.B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B.extend(b); d['images'].append(dict(name=f.stem, mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); return len(d['textures']) - 1
def prim(z, mat):
    n = len(z['p']); return dict(attributes=dict(POSITION=g.add(z['p'], 'VEC3', mm=True), NORMAL=g.add(z['n'], 'VEC3'), TEXCOORD_0=g.add(z['uv'], 'VEC2'), JOINTS_0=g.add(z['j'], 'VEC4', 5121), WEIGHTS_0=g.add(z['w'], 'VEC4')), indices=g.add(z['f'].reshape(-1), 'SCALAR', 5123), material=mat)
def add(name, prims): d['meshes'].append(dict(name=name, primitives=prims)); return len(d['meshes']) - 1
lods, shadows = [], []
for l in lv:
    pr = []
    for p0 in m0['primitives']:
        own = d['materials'][p0['material']]; w = 'Head' if 'Head' in own['name'] else 'Body'; ids = {k: tex(Path(D) / f'L{l}_{STEM[w]}_{k}.png') for k in ('basecolor', 'orm', 'normal')}; vm = p0.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []); mp = {}
        if 'emissiveTexture' in own: ids['emissive'] = tex(Path(D) / f'L{l}_{STEM[w]}_emissive.png')
        if w == 'Body': ids['region_mask'] = tex(Path(D) / f'L{l}_{STEM[w]}_region_mask.png')
        for i in dict.fromkeys([p0['material']] + [x['material'] for x in vm]):
            q = copy.deepcopy(d['materials'][i]); q['name'] += f'_LOD{l}'; q['pbrMetallicRoughness']['baseColorTexture']['index'] = ids['basecolor']; q['pbrMetallicRoughness']['metallicRoughnessTexture']['index'] = ids['orm']; q['normalTexture']['index'] = ids['normal']
            if 'emissiveTexture' in q: q['emissiveTexture']['index'] = ids['emissive']
            if 'openyamm_region_mask' in q['extras']: q['extras']['openyamm_region_mask']['index'] = ids['region_mask']
            d['materials'].append(q); mp[i] = len(d['materials']) - 1
        r = prim(np.load(Path(D) / f'L{l}_{w}.npz'), mp[p0['material']])
        if vm: r['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=mp[x['material']], variants=x['variants']) for x in vm]))
        pr.append(r)
    lods.append(add(f"{m0['name']}_LOD{l}", pr))
if SH:
    p0 = m0['primitives'][0]
    for l in range(4):
        f = SH / f'S{l}.npz'
        if not f.exists(): print('no shadow', l); continue
        r = prim(np.load(f), p0['material']); r['extensions'] = copy.deepcopy(p0['extensions']); shadows.append(add(m0['name'] + (f'_LOD{l}' if l else '') + '_Shadow', [r]))
m0['extras'] = dict(openyamm_lods=lods, **(dict(openyamm_shadow_lods=shadows) if len(shadows) == 4 else {})); g.write(out)
for m in d['meshes']: print(f"{m['name']:24s} {sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']):6d} triangles {sum(d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']):6d} vertices")
print(Path(out).name, Path(out).stat().st_size // 1024, 'KiB')
