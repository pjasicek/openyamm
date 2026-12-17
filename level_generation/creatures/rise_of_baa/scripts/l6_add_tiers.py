#!/usr/bin/env python3
"""Lane L6 (R families after the soldier pilot): per-skin materials on the applied GLB (texpass apply.py output: new
body layout, the default paint's maps in the shared LOD0 slots), after rob_soldier_claude/scripts/add_tiers.py.

- Skin <s> (variant index 0, 1, 2 = a, b, c) takes the paint <p> given as s=p: its LOD0 material (the variant's
  mapping on the LOD0 primitive) gets textures/rob_<p>_final_{basecolor,normal,metal_rough,region_mask}.png (new
  images unless p is skin a's paint) and the ramps textures/rob_<s>_ramps.json when that file exists (a colour-only
  skin on another skin's paint), else rob_<p>_ramps.json.
- Far LODs (<material>_LOD2/_LOD3): ramps copied from their LOD0 material (far maps are transferred again per variant
  by lod_repair fix_variant_maps.py --all afterwards).
- Variants renamed to rob_<family>_a/_b/_c.
- Optional heads=a:<h>,b:<h>,c:<h> (the 1K head set, l6_head_split.py + TEXPASS=texpass_head.json apply.py, head paint
  heads['a'] already in the shared head slots): the LOD0 head primitive's (#1) material of skin <s> takes
  textures/<headprefix>_<h>_final_{basecolor,normal,metal_rough,region_mask}.png (new images unless h is skin a's)
  and the same ramps as that skin's body material (CLAUDE_CREATURE_TEXTURES.md: one set of region channels and ramps
  for body and head; the head mask is made with the body paint's region rules, l6_head_regions.py).
  headprefix=<name> (default rob_head) names the head maps (a stand-in dry run uses its own prefix).

Usage: l6_add_tiers.py <family> <in.glb> <out.glb> a=<paint> b=<paint> c=<paint> [heads=a:a,b:a,c:a] [headprefix=rob_head]"""
import json
import re
import sys
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
family, src, dst = sys.argv[1:4]
HERE = CREATURES / f'rob_{family}_claude'
sys.path.insert(0, str(HERE / 'scripts'))
import tp  # noqa: E402
from glb import Glb  # noqa: E402

paints = dict(a.split('=', 1) for a in sys.argv[4:])
heads = dict(p.split(':') for p in paints.pop('heads').split(',')) if 'heads' in paints else None
head_prefix = paints.pop('headprefix', 'rob_head')
body_final = paints.pop('bodyfinal', 'final')  # final1k: the head build's 1K body finals (l6_finalize.py --body-1k)
g = Glb(src)
doc = g.doc
mats = {m['name']: i for i, m in enumerate(doc['materials'])}
KINDS = {'basecolor': ('pbr', 'baseColorTexture'), 'metal_rough': ('pbr', 'metallicRoughnessTexture'),
         'normal': ('mat', 'normalTexture'), 'region_mask': ('extras', 'openyamm_region_mask')}
lod0 = doc['meshes'][tp.mesh_index(doc, tp.CFG['layout_meshes'][0])]['primitives'][0]
mapping = lod0['extensions']['KHR_materials_variants']['mappings']
variant_mat = {}
for mp in mapping:
    for v in mp['variants']:
        variant_mat[v] = mp['material']


def slot(m, kind):
    where, key = KINDS[kind]
    holder = m['pbrMetallicRoughness'] if where == 'pbr' else m if where == 'mat' else m.setdefault('extras', {})
    return holder, key


def add_image(path, name):
    data = open(path, 'rb').read()
    doc['images'].append({'name': name, 'mimeType': 'image/png', 'bufferView': 0})
    ii = len(doc['images']) - 1
    g.set_image(ii, data, name=name)
    doc['textures'].append({'sampler': doc['textures'][0].get('sampler', 0), 'source': ii})
    return len(doc['textures']) - 1


created = {}
for vi, s in enumerate('abc'):
    if vi not in variant_mat:
        continue
    m = doc['materials'][variant_mat[vi]]
    p = paints[s]
    if p != paints['a']:
        if p not in created:
            created[p] = {kind: add_image(HERE / 'textures' / f'rob_{p}_{body_final}_{kind}.png', f'rob_{family}_{p}_{kind}')
                          for kind in KINDS}
        for kind, tex in created[p].items():
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder.get(key, {}), index=tex)
    own = HERE / 'textures' / f'rob_{s}_ramps.json'
    rp = own if own.exists() else HERE / 'textures' / f'rob_{p}_ramps.json'
    m.setdefault('extras', {})['openyamm_region_ramps'] = json.load(open(rp))['ramps']
    print(f'{m["name"]} (skin {s}): paint {p}, ramps {rp.name}')

if heads is not None:
    lod0_mesh = doc['meshes'][tp.mesh_index(doc, tp.CFG['layout_meshes'][0])]
    assert len(lod0_mesh['primitives']) == 2, 'heads= needs the head primitive (l6_head_split.py)'
    head_mat = {}
    for mp in lod0_mesh['primitives'][1]['extensions']['KHR_materials_variants']['mappings']:
        for v in mp['variants']:
            head_mat[v] = mp['material']
    created_head = {}
    for vi, s in enumerate('abc'):
        if vi not in head_mat:
            continue
        m = doc['materials'][head_mat[vi]]
        h = heads[s]
        if h != paints[s]:
            print(f'WARNING skin {s}: head paint {h} with body paint {paints[s]} (the head mask follows paint {h}\'s '
                  'region rules, the ramps the body\'s)')
        if h != heads['a']:
            if h not in created_head:
                created_head[h] = {kind: add_image(HERE / 'textures' / f'{head_prefix}_{h}_final_{kind}.png',
                                                   f'rob_{family}_head_{h}_{kind}') for kind in KINDS}
            for kind, tex in created_head[h].items():
                holder, key = slot(m, kind)
                holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder.get(key, {}), index=tex)
        body = doc['materials'][variant_mat[vi]]
        m.setdefault('extras', {})['openyamm_region_ramps'] = body['extras']['openyamm_region_ramps']
        print(f'{m["name"]} (skin {s}): head paint {h} ({head_prefix}), ramps of {body["name"]}')

for m in doc['materials']:
    hit = re.match(r'(.+)_LOD(\d)$', m['name'])
    if hit and hit.group(1) in mats:
        m.setdefault('extras', {})['openyamm_region_ramps'] = \
            doc['materials'][mats[hit.group(1)]]['extras']['openyamm_region_ramps']

doc['extensions']['KHR_materials_variants']['variants'] = [{'name': f'rob_{family}_{s}'} for s in 'abc'][
    :len(doc['extensions']['KHR_materials_variants']['variants'])]
g.save(dst)
print('WROTE', dst)
