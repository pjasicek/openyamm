"""Paint, step 10: export_tex.py: the figure and the club with their maps and tiers -> export/t/mm8_m440.glb, mm8_m440_club.glb (near model only). Bones, weights and clips come from scripts/claude/export.py unchanged."""
import sys
from pathlib import Path
import numpy as np, json
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'claude')); import export as E
P = E.P; WD = P / 'work/t'; MP = WD / 'maps'; z = dict(np.load(WD / 'mesh.npz')); T = json.loads((MP / 'ramps.json').read_text()); TI = T['variants']; n0 = len(np.load(P / 'work/c/M440.npz')['vb'])
def tex(g, d, name):
    b = (MP / f'{name}.png').read_bytes(); g.B += b'\0' * (-len(g.B) % 4); d['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(b))); g.B += b; d.setdefault('images', []).append(dict(name=name, bufferView=len(d['bufferViews']) - 1, mimeType='image/png')); d.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); d.setdefault('textures', []).append(dict(sampler=0, source=len(d['images']) - 1)); return len(d['textures']) - 1
def material(g, d, name, stem, extra=None):
    d['materials'].append(dict(name=name, extras={'openyamm_specular_mask': True, 'openyamm_specular': 1.0, **(extra or {})}, pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex(g, d, stem + '_color')), metallicRoughnessTexture=dict(index=tex(g, d, stem + '_orm')), roughnessFactor=1., metallicFactor=0.), normalTexture=dict(index=tex(g, d, stem + '_normal')))); return len(d['materials']) - 1
def mesh(g, d, name, q, skin):
    m = dict(name=name, primitives=[]); d['meshes'].append(m)
    for w in (('Skin', 'Gear', 'Head') if skin else ('Club',)):
        k = z['atlas'] == w; ori = z['ori'][k].ravel() - (0 if skin else n0); uv = z['UV'][k].reshape(-1, 2) * [1, -1] + [0, 1]; _, i, f = np.unique(np.c_[ori, np.round(uv * 65536)], axis=0, return_index=True, return_inverse=True); o = ori[i]; f = f.reshape(-1, 3)
        at = dict(POSITION=g.add(q['v'][o], 'VEC3', mm=True), NORMAL=g.add(E.unit(q['n'][o]), 'VEC3'), TEXCOORD_0=g.add(uv[i], 'VEC2'))
        if skin: at.update(JOINTS_0=g.add(q['j'][o], 'VEC4', 5123), WEIGHTS_0=g.add(q['w'][o], 'VEC4'))
        pr = dict(attributes=at, indices=g.add(f.ravel(), 'SCALAR', 5123 if len(o) < 65000 else 5125)); m['primitives'].append(pr)
        if w == 'Gear':
            mk = tex(g, d, 'm440_gear_mask'); a = [material(g, d, TI[0], 'm440_gear', dict(openyamm_region_mask=dict(index=mk), openyamm_region_ramps=T['materials'][0]['ramps'][TI[0]]))]
            for v in TI[1:]: c = json.loads(json.dumps(d['materials'][a[0]])); c['name'] = v; c['extras']['openyamm_region_ramps'] = T['materials'][0]['ramps'][v]; d['materials'].append(c); a.append(len(d['materials']) - 1)
            pr['material'] = a[0]; pr['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=x, variants=[i]) for i, x in enumerate(a)])); d['extensionsUsed'] = ['KHR_materials_variants']; d['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name=v) for v in TI]))
        else: pr['material'] = material(g, d, f'M440_{w.lower()}', f'm440_{w.lower()}')
        print(name, w, 'triangles', len(f), 'vertices', len(o))
    return m
E.materials = lambda d, grey: None; E.mesh = mesh; O = P / 'export/t'; O.mkdir(exist_ok=True)
near = lambda src: src.with_name('T_' + src.name)          # a name without far levels beside it
import shutil
for n in ('Club', 'M440'): shutil.copy(P / f'work/c/{n}.npz', P / f'work/c/T_{n}.npz')
E.build(P / 'work/c/T_Club.npz', O / 'mm8_m440_club.glb', True); E.build(P / 'work/c/T_M440.npz', O / 'mm8_m440.glb')
