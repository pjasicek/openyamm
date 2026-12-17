"""Puts re-made LOD0 maps of some tiers on a finished body GLB (repaired far LODs, grip-fixed clips) without rebuilding
it: each named tier's material (rob.json body_materials) gets its images replaced in place from
textures/rob_<t>_final_<kind>.png and its ramps from textures/rob_<t>_ramps.json, the far-LOD copies (<material>_LOD2,
_LOD3) take the same ramps. Geometry, UVs, skins, clips and every other material stay as they are. The far maps still
show the old paint: run lod_repair_claude/scripts/fix_variant_maps.py --all on the result (work/f5_build.sh).
Audit F5 (2026-12-12): the troll's export carries the grip lane's fist_v3 clips, which build_candidate.sh (from the
pre-repair base) would drop.
Usage: swap_tier_maps.py <in.glb> <out.glb> <tier> [<tier> ...] [--kinds basecolor,region_mask]"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--project', type=Path, default=Path(__file__).resolve().parents[1])
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('tiers', nargs='+')
ap.add_argument('--kinds', default='basecolor,region_mask')
a = ap.parse_args()
HERE = a.project
CFG = json.load(open(HERE / 'rob.json'))
g = Glb(a.src)
doc = g.doc
mats = {m['name']: i for i, m in enumerate(doc['materials'])}
# A dropped variant may leave its original material in the file, sharing tier A's maps.
used = set()
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        used.add(primitive.get('material'))
        mappings = primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        used.update(entry['material'] for entry in mappings)


def refs(m):
    pbr = m.get('pbrMetallicRoughness', {})
    return {'basecolor': pbr.get('baseColorTexture'), 'metal_rough': pbr.get('metallicRoughnessTexture'),
            'normal': m.get('normalTexture'), 'region_mask': m.get('extras', {}).get('openyamm_region_mask')}


def images(m):
    return {k: doc['textures'][r['index']]['source'] for k, r in refs(m).items() if r}


for t in a.tiers:
    name = CFG['body_materials'][t]
    m = doc['materials'][mats[name]]
    for kind in a.kinds.split(','):
        ii = images(m)[kind]
        shared = [o['name'] for j, o in enumerate(doc['materials'])
                  if j in used and o is not m and ii in images(o).values()]
        if shared:
            sys.exit(f'{name} {kind}: image {ii} is shared with {shared}')
        g.set_image(ii, (HERE / 'textures' / f'rob_{t}_final_{kind}.png').read_bytes())
        print(f'{name}: {kind} -> image {ii} ({doc["images"][ii].get("name")})')
    ramps = json.load(open(HERE / 'textures' / f'rob_{t}_ramps.json'))['ramps']
    for o in doc['materials']:
        if o is m or re.fullmatch(re.escape(name) + r'_LOD\d', o['name']):
            o['extras']['openyamm_region_ramps'] = ramps
            print(f"{o['name']}: ramps {len(ramps)} regions")
g.save(a.dst)
print('WROTE', a.dst)
