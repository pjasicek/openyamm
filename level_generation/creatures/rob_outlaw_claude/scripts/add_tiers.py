"""Per-tier materials of a rob_* family on the applied GLB (apply.py output: the family layout, tier A's maps in the
shared body slots). Settings from rob.json.

- Body: each tier's material (rob.json body_materials) takes its own base colour, normal, metal/roughness and region
  mask (new images unless the tier uses tier A's prefix) and its ramps (textures/rob_<t>_ramps.json). Outfits differ
  in pattern, so each tier is its own paint (TIERS.md); mask and ramps sit on top.
- Far LODs (<material>_LOD2/_LOD3): ramps copied from their LOD0 material (far maps are re-transferred per variant by
  lod_repair fix_variant_maps.py --all afterwards).
- Variants renamed (rob.json variants) and dropped (drop_variants: their mappings are removed from every primitive,
  the remaining variant indices renumbered).

- Head (rob.json head_material, e.g. ThiefHead; 2026-12-11, per-tier head paints on work/uv_head1.npz): with
  heads=a:a,b:b,c:c the head set gets one material per tier, <head>_<T> (B and C cloned from A, with LOD2/LOD3 far
  clones <head>_<T>_LOD2/_LOD3), each with textures/rob_head_<t>_final_{basecolor,normal,metal_rough,region_mask}.png
  (tier A's base colour, normal and metal/roughness already written by the TEXPASS=texpass_head.json apply.py pass)
  and the ramps textures/rob_head_<t>_ramps.json; the head primitives of every LOD get variant mappings to them.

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
prefixes = dict(a.split('=', 1) for a in sys.argv[3:] if not a.startswith('heads='))
heads = next((dict(p.split(':') for p in a[6:].split(',')) for a in sys.argv[3:] if a.startswith('heads=')), None)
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
vnames = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
print('variants', vnames)

if heads:
    import copy
    H = CFG['head_material']
    vidx = {t: vnames.index(f'rob_{CFG["family"]}_{t}') for t in 'abc'}
    hmat = {}
    for t in 'abc':
        ht = heads[t]
        name = f'{H}_{t.upper()}'
        if t == 'a':
            m = doc['materials'][mats[name]]
            kinds_new = ['region_mask'] if ht == 'a' else list(KINDS)
        else:
            m = copy.deepcopy(doc['materials'][mats[f'{H}_A']])
            m['name'] = name
            doc['materials'].append(m)
            mats[name] = len(doc['materials']) - 1
            kinds_new = list(KINDS)
        m.setdefault('extras', {})
        for kind in kinds_new:
            tex = add_image(HERE / 'textures' / f'rob_head_{ht}_final_{kind}.png', f'rob_{CFG["family"]}_head_{ht}_{kind}')
            holder, key = slot(m, kind)
            holder[key] = {'index': tex} if kind == 'region_mask' or key not in holder else dict(holder[key], index=tex)
        m['extras']['openyamm_region_ramps'] = json.load(open(HERE / 'textures' / f'rob_head_{ht}_ramps.json'))['ramps']
        hmat[t] = {0: mats[name]}
        for lod in (2, 3):
            far = f'{H}_A_LOD{lod}'
            fname = f'{name}_LOD{lod}'
            if fname not in mats:
                fm = copy.deepcopy(doc['materials'][mats[far]])
                fm['name'] = fname
                doc['materials'].append(fm)
                mats[fname] = len(doc['materials']) - 1
            hmat[t][lod] = mats[fname]
        print(f'{name}: head paint, mask and ramps of tier {ht}; far {name}_LOD2/_LOD3')
    far_of = {mats[f'{H}_A']: 0, mats[f'{H}_A_LOD2']: 2, mats[f'{H}_A_LOD3']: 3}
    mapped = 0
    for mesh in doc['meshes']:
        for pr in mesh['primitives']:
            lod = far_of.get(pr.get('material'))
            if lod is None or 'KHR_materials_variants' in pr.get('extensions', {}):
                continue
            pr.setdefault('extensions', {})['KHR_materials_variants'] = {
                'mappings': [{'material': hmat[t][lod], 'variants': [vidx[t]]} for t in 'abc']}
            mapped += 1
    print('head primitives mapped per tier:', mapped)
g.save(dst)
print('WROTE', dst)
