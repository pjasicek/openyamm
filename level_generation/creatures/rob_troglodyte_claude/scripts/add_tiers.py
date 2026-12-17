"""Per-tier materials of a rob_* family on the applied GLB (apply.py output: the family layout, tier A's maps in the
shared body slots). Settings from rob.json.

- Body: each tier's material (rob.json body_materials) takes its own base colour, normal, metal/roughness and region
  mask (new images unless the tier uses tier A's prefix) and its ramps (textures/rob_<t>_ramps.json). Outfits differ
  in pattern, so each tier is its own paint (TIERS.md); mask and ramps sit on top.
- Heads (heads=a:a,b:b,c:c; rob.json head_materials): each tier's head material takes the named tier's head paint
  textures/rob_head_<t>_final_{basecolor,normal,metal_rough,region_mask}.png and ramps textures/rob_head_<t>_ramps.json
  (tier A's maps are already in the shared head slots).
- Base colour factors back to white (the base's tier B tint belonged to its shared paint).
- Far LODs (<material>_LOD2/_LOD3): ramps copied from their LOD0 material (far maps are re-transferred per variant by
  lod_repair fix_variant_maps.py --all afterwards).
- Variants renamed (rob.json variants) and dropped (drop_variants: their mappings are removed from every primitive,
  the remaining variant indices renumbered).

Usage: add_tiers.py <in.glb> <out.glb> a=<prefix> [b=<prefix> ...] [heads=a:a,b:b,c:c]
  prefix = textures/rob_<t>_final (kinds _basecolor/_normal/_metal_rough/_region_mask .png); a tier's ramps come from
  the prefix's own tier (placeholder while a tier's paint waits: b=textures/rob_a_final)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
CFG = json.load(open(HERE / 'rob.json'))
src, dst = sys.argv[1:3]
prefixes = dict(a.split('=', 1) for a in sys.argv[3:] if a[0] in 'abc' and a[1] == '=')
# heads=a:a,b:b,c:c (rob.json head_materials): each tier's head material takes the head paint of the named tier
heads = dict(p.split(':') for a in sys.argv[3:] if a.startswith('heads=') for p in a[6:].split(','))
g = Glb(src)
doc = g.doc
mats = {m['name']: i for i, m in enumerate(doc['materials'])}
KINDS = {'basecolor': ('pbr', 'baseColorTexture'), 'metal_rough': ('pbr', 'metallicRoughnessTexture'),
         'normal': ('mat', 'normalTexture'), 'region_mask': ('extras', 'openyamm_region_mask')}


def slot(m, kind):
    where, key = KINDS[kind]
    holder = m['pbrMetallicRoughness'] if where == 'pbr' else m if where == 'mat' else m['extras']
    return holder, key


def add_image(path, name):
    data = open(path, 'rb').read()
    doc['images'].append({'name': name, 'mimeType': 'image/png', 'bufferView': 0})
    ii = len(doc['images']) - 1
    g.set_image(ii, data, name=name)
    doc['textures'].append({'sampler': 0, 'source': ii})
    return len(doc['textures']) - 1


def tier_of_prefix(prefix):
    return re.search(r'rob_([abc])_', prefix).group(1)


default_prefix = prefixes['a']
created = {}
for t, prefix in sorted(prefixes.items()):
    m = doc['materials'][mats[CFG['body_materials'][t]]]
    if prefix != default_prefix:
        if prefix not in created:
            created[prefix] = {kind: add_image(HERE / f'{prefix}_{kind}.png',
                                               f"rob_{CFG['family']}_{tier_of_prefix(prefix)}_{kind}") for kind in KINDS}
        for kind, tex in created[prefix].items():
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder[key], index=tex)
    ramps = json.load(open(HERE / 'textures' / f'rob_{tier_of_prefix(prefix)}_ramps.json'))['ramps']
    m['extras']['openyamm_region_ramps'] = ramps
    print(f"{m['name']}: maps {prefix}, ramps {len(ramps)} regions")

created_head = {}
for t, ht in sorted(heads.items()):
    m = doc['materials'][mats[CFG['head_materials'][t]]]
    if ht != 'a':   # tier A's head maps are in the shared head slots (TEXPASS=texpass_head.json apply.py)
        if ht not in created_head:
            created_head[ht] = {kind: add_image(HERE / 'textures' / f'rob_head_{ht}_final_{kind}.png',
                                                f"rob_{CFG['family']}_head_{ht}_{kind}") for kind in KINDS}
        for kind, tex in created_head[ht].items():
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder.get(key, {}), index=tex)
    m['extras']['openyamm_region_ramps'] = json.load(open(HERE / 'textures' / f'rob_head_{ht}_ramps.json'))['ramps']
    print(f"{m['name']}: head paint, mask and ramps of tier {ht}")

# the base's tier tints (mm9_troglodyte Trog_B/TrogHead_B and their far LODs: baseColorFactor 0.8 0.86 0.76) were
# made for the base's shared paint; every tier now has its own paint, so the factors go back to white
for m in doc['materials']:
    pbr = m.get('pbrMetallicRoughness', {})
    if 'baseColorFactor' in pbr and any(abs(c - 1) > 1e-3 for c in pbr['baseColorFactor'][:3]):
        print(f"{m['name']}: baseColorFactor {pbr['baseColorFactor']} -> white")
        pbr['baseColorFactor'] = [1.0, 1.0, 1.0, pbr['baseColorFactor'][3]]

for m in doc['materials']:
    hit = re.match(r'(.+)_LOD(\d)$', m['name'])
    # a far LOD of a material with ramps (a head set without a mask, e.g. ThiefHead_A_LOD2, is left alone)
    # and only where the far material has its own mask (the MM9 bases' tier B/C far materials have none until
    # fix_variant_maps.py --all gives them their own maps)
    if hit and hit.group(1) in mats and 'openyamm_region_ramps' in doc['materials'][mats[hit.group(1)]].get('extras', {}) \
            and 'openyamm_region_mask' in m.get('extras', {}):
        m['extras']['openyamm_region_ramps'] = doc['materials'][mats[hit.group(1)]]['extras']['openyamm_region_ramps']

variants = doc['extensions']['KHR_materials_variants']['variants']
names = [v['name'] for v in variants]
keep = [i for i, n in enumerate(names) if n not in CFG.get('drop_variants', [])]
renum = {old: new for new, old in enumerate(keep)}
doc['extensions']['KHR_materials_variants']['variants'] = [{'name': CFG['variants'].get(names[i], names[i])}
                                                           for i in keep]
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        ext = pr.get('extensions', {}).get('KHR_materials_variants')
        if not ext:
            continue
        out = []
        for mp in ext['mappings']:
            vs = [renum[v] for v in mp['variants'] if v in renum]
            if vs:
                out.append(dict(mp, variants=vs))
        ext['mappings'] = out
print('variants', [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']])
g.save(dst)
print('WROTE', dst)
