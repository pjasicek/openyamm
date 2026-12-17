"""Puts the bald body (export_body.py) into a copy of the base GLB: the base's nodes, skin and clips stay byte for byte;
LOD0's primitive takes the new geometry, UVs and weights (joints remapped by name), the bind matrices are checked
against the base's, the bone Socket_Back (a non-deforming joint under Spine, the crescents' node) is added, the base's
lower LODs and shadow meshes are dropped (build_actor_lods.py makes new ones), and one material per tier replaces the
base's (per-tier paints, no region mask: TIERS.md, each tier is its own outfit). With more than one tier the
materials are KHR_materials_variants rob_a, rob_b, ...
Usage: splice_body.py <base glb> <body glb> <out glb> <tier>=<maps prefix> [<tier>=<maps prefix> ...]
Maps: <prefix>_basecolor.png (graded, gutter-filled), _metal_rough.png, _normal.png."""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb, png
from PIL import Image

base_path, body_path, out_path = sys.argv[1:4]
tiers = [a.split('=', 1) for a in sys.argv[4:]]
G = Glb(base_path)
E = Glb(body_path)
gd, ed = G.doc, E.doc
gnames = [n.get('name') for n in gd['nodes']]
enames = [n.get('name') for n in ed['nodes']]
gskin, eskin = gd['skins'][0], ed['skins'][0]
gj = [gnames[i] for i in gskin['joints']]
ej = [enames[i] for i in eskin['joints']]
g_ibm = G.accessor(gskin['inverseBindMatrices'])
e_ibm = E.accessor(eskin['inverseBindMatrices'])
worst = 0.0
for k, name in enumerate(ej):
    if name in gj:
        worst = max(worst, float(np.abs(g_ibm[gj.index(name)] - e_ibm[k]).max()))
assert worst < 2e-4, f'bind matrices differ by {worst}'
for name in ('Cleric_Rig',):
    if name in gnames and name in enames:
        a, b = gd['nodes'][gnames.index(name)], ed['nodes'][enames.index(name)]
        for key, dflt in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
            assert np.allclose(a.get(key, dflt), b.get(key, dflt), atol=1e-5), (name, key)
new_joints = [n for n in ej if n not in gj]
assert new_joints == ['Socket_Back'], new_joints
# Socket_Back node under its parent
si = enames.index('Socket_Back')
parent = next(enames[i] for i, n in enumerate(ed['nodes']) if si in n.get('children', []))
node = {k: v for k, v in ed['nodes'][si].items() if k in ('name', 'translation', 'rotation', 'scale')}
gd['nodes'].append(node)
gsi = len(gd['nodes']) - 1
gd['nodes'][gnames.index(parent)].setdefault('children', []).append(gsi)
gskin['joints'].append(gsi)
G.set_accessor(gskin['inverseBindMatrices'], np.concatenate([g_ibm, e_ibm[ej.index('Socket_Back')][None]], 0))
gj.append('Socket_Back')
remap = np.array([gj.index(n) for n in ej])
# LOD0 primitive
gnode = next(n for n in gd['nodes'] if 'mesh' in n and 'skin' in n)
enode = next(n for n in ed['nodes'] if 'mesh' in n and 'skin' in n)
for n in (gnode, enode):
    assert not any(k in n for k in ('translation', 'rotation', 'scale', 'matrix')), n
mesh = gd['meshes'][gnode['mesh']]
assert len(mesh['primitives']) == 1
prim = mesh['primitives'][0]
eprim = ed['meshes'][enode['mesh']]['primitives'][0]
for sem in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'WEIGHTS_0', 'JOINTS_0'):
    data = E.accessor(eprim['attributes'][sem])
    if sem == 'JOINTS_0':
        data = remap[data]
    # a fresh accessor per attribute (the base's may be shared with its shadow meshes)
    acc = dict(gd['accessors'][prim['attributes'][sem]])
    acc.pop('sparse', None)
    gd['accessors'].append(acc)
    prim['attributes'][sem] = len(gd['accessors']) - 1
    G.set_accessor(prim['attributes'][sem], data)
idx = E.accessor(eprim['indices'])
acc = dict(gd['accessors'][prim['indices']])
acc['componentType'] = 5123 if idx.max() < 65535 else 5125
gd['accessors'].append(acc)
prim['indices'] = len(gd['accessors']) - 1
G.set_accessor(prim['indices'], idx)
for sem in list(prim['attributes']):
    if sem not in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'WEIGHTS_0', 'JOINTS_0'):
        del prim['attributes'][sem]
prim.pop('extensions', None)
mesh.pop('extras', None)
# keep only the LOD0 mesh
gd['meshes'] = [mesh]
gnode['mesh'] = 0
# materials, textures, images: one set per tier
gd['materials'], gd['textures'], gd['images'] = [], [], []
G.views = {k: v for k, v in G.views.items()}
for tier, prefix in tiers:
    t0 = len(gd['textures'])
    for kind in ('basecolor', 'metal_rough', 'normal'):
        gd['images'].append({'name': f'rob_{tier}_{kind}', 'mimeType': 'image/png'})
        G.set_image(len(gd['images']) - 1, png(Image.open(f'{prefix}_{kind}.png').convert('RGB')))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    gd['materials'].append({'name': f'Rob_{tier.upper()}', 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': t0}, 'metallicRoughnessTexture': {'index': t0 + 1}, 'metallicFactor': 0},
        'normalTexture': {'index': t0 + 2}, 'extras': {'openyamm_specular': 0}})
prim['material'] = 0
if len(tiers) > 1:
    gd['extensions'] = {'KHR_materials_variants': {'variants': [{'name': f'rob_{t}'} for t, _ in tiers]}}
    gd['extensionsUsed'] = ['KHR_materials_variants']
    prim['extensions'] = {'KHR_materials_variants': {'mappings': [{'material': i, 'variants': [i]}
                                                                  for i in range(len(tiers))]}}
else:
    gd.pop('extensions', None)
    gd.pop('extensionsUsed', None)
# drop accessors nothing uses
used = set()
for m in gd['meshes']:
    for p in m['primitives']:
        used |= set(p['attributes'].values()) | {p['indices']}
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd.get('animations', []):
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new for new, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        p['indices'] = amap[p['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd.get('animations', []):
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(out_path)
print('SPLICED', out_path, 'bind worst', worst, 'tris', len(idx) // 3, 'verts',
      gd['accessors'][prim['attributes']['POSITION']]['count'], 'joints', len(gskin['joints']), 'tiers',
      [t for t, _ in tiers])
