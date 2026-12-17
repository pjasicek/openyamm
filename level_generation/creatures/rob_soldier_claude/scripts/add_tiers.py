"""Per-tier materials of rob_soldier on the applied GLB (apply.py output: new body layout, tier maps of the default
tier in the shared body slots).

- Body: Guard_<T> takes its tier's own base colour, normal, metal/roughness and region mask (new images, unless the
  tier uses the default's prefix) and its tier's ramps (textures/rob_<t>_ramps.json). Outfits differ in pattern, so
  each tier is its own paint (TIERS.md); the mask and ramps sit on top.
- Head: GuardHead_<T> take their tier's head paint textures/rob_head_<t>_final_{basecolor,normal,metal_rough,
  region_mask}.png and ramps textures/rob_head_<t>_ramps.json (tier A's are already in the shared head slots).
- Far LODs (<material>_LOD2/_LOD3): ramps copied from their LOD0 material (the far maps are re-transferred per variant
  by lod_repair fix_variant_maps.py --all afterwards).
- Variants renamed gua_a/b/c -> rob_soldier_a/b/c.

Usage: add_tiers.py <in.glb> <out.glb> a=<prefix> b=<prefix> c=<prefix> [heads=a:c,b:c,c:c]
  prefix = textures/rob_<t>_final (kinds _basecolor/_normal/_metal_rough/_region_mask .png); the tier letter after
  '=' names which tier's ramps go with it via the prefix's own ramps file (textures/rob_<t>_ramps.json from the
  prefix's tier). heads maps a tier to the head paint of another tier (placeholder while a tier's paint waits)."""
import json
import re
import sys
from pathlib import Path

from glb import Glb

HERE = Path(__file__).resolve().parents[1]
src, dst = sys.argv[1:3]
prefixes = dict(a.split('=', 1) for a in sys.argv[3:] if a[0] in 'abc' and a[1] == '=')
heads = {t: t for t in 'abc'}
for a in sys.argv[3:]:
    if a.startswith('heads='):
        heads.update(dict(p.split(':') for p in a[6:].split(',')))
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
    m = re.search(r'rob_([abc])_', prefix)
    return m.group(1)


default = mats['Guard_A']
default_prefix = prefixes['a']
# the default tier's maps were written into the shared slots by apply.py: check that prefix was used
created = {}
for t in 'abc':
    m = doc['materials'][mats[f'Guard_{t.upper()}']]
    prefix = prefixes[t]
    if prefix != default_prefix:
        if prefix not in created:
            created[prefix] = {kind: add_image(HERE / f'{prefix}_{kind}.png', f'rob_{tier_of_prefix(prefix)}_{kind}')
                               for kind in KINDS}
        for kind, tex in created[prefix].items():
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder[key], index=tex)
    ramps = json.load(open(HERE / 'textures' / f'rob_{tier_of_prefix(prefix)}_ramps.json'))['ramps']
    m['extras']['openyamm_region_ramps'] = ramps
    print(f'Guard_{t.upper()}: maps {prefix}, ramps {len(ramps)} regions')

# Head: per-tier head paints since 2026-12-11 (head layout work/uv_head1.npz, applied by the TEXPASS=texpass_head.json
# apply.py pass with tier heads['a']'s maps in the shared head slots); the other tiers get their own images
head_default = heads['a']
created_head = {}
for t in 'abc':
    m = doc['materials'][mats[f'GuardHead_{t.upper()}']]
    ht = heads[t]
    if ht != head_default:
        if ht not in created_head:
            created_head[ht] = {kind: add_image(HERE / 'textures' / f'rob_head_{ht}_final_{kind}.png', f'rob_head_{ht}_{kind}')
                                for kind in KINDS}
        for kind, tex in created_head[ht].items():
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' else dict(holder[key], index=tex)
    m['extras']['openyamm_region_ramps'] = json.load(open(HERE / 'textures' / f'rob_head_{ht}_ramps.json'))['ramps']
    print(f'GuardHead_{t.upper()}: head paint, mask and ramps of tier {ht}')

for m in doc['materials']:
    hit = re.match(r'(.+)_LOD(\d)$', m['name'])
    if hit:
        m['extras']['openyamm_region_ramps'] = doc['materials'][mats[hit.group(1)]]['extras']['openyamm_region_ramps']

doc['extensions']['KHR_materials_variants']['variants'] = [{'name': f'rob_soldier_{t}'} for t in 'abc']
g.save(dst)
print('WROTE', dst)
