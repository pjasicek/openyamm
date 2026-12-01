#!/usr/bin/env python3
"""Manifest for the Xeen model remake viewer (index.html beside this script).

Lists every Xeen model installed on or after --since (default 2026-12-01, the remake's rounds 1 and 2), with triangle
counts per LOD and shadow LOD, skins (KHR_materials_variants), clips, and the monsters bound to it in actors.yml
(skin, attachments, collision height and radius). Counts come from the installed GLB in assets_dev; the page loads the
source GLB in assets_source, because the installed one points at .oytex textures. Run from the repository root:
    python3 level_generation/creatures/xeen_tiers_claude/remake_viewer/build_manifest.py
"""
import argparse
import datetime
import json
import os
import struct
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
DEV = 'assets_dev/worlds/xeen/models'
SRC = 'assets_source/worlds/xeen/models'
TABLES = 'assets_dev/worlds/xeen/data_tables'
HERE = os.path.dirname(os.path.abspath(__file__))

# Which remake item each model belongs to (devdocs/xeen/MODEL_REMAKE_PLAN.md section 8).
GROUPS = [
    ('New models', ['xeen_archer', 'xeen_orc', 'xeen_annihilator', 'xeen_demonhead', 'xeen_giant', 'xeen_ninja',
                    'xeen_hornet', 'xeen_ogre', 'xeen_jester', 'xeen_beholderbat']),
    ('New from installed bodies', ['xeen_kni_ghost', 'xeen_dwa1_cloaked', 'xeen_ske_a', 'xeen_seas']),
    ('Rebind copies and reskins', ['xeen_m390', 'xeen_m258', 'xeen_m242', 'xeen_guardian', 'xeen_bf', 'xeen_basilisk',
                                   'xeen_witch', 'xeen_toad', 'xeen_m504', 'xeen_m438', 'xeen_m274', 'xeen_lch',
                                   'xeen_m422', 'xeen_demon', 'xeen_hrp', 'xeen_bar1', 'xeen_m524', 'xeen_hyd',
                                   'xeen_ogr']),
]

# Review sheets per model, relative to level_generation/creatures/.
C, R = 'xeen_{}_claude/review/before_after.jpg', 'xeen_tiers_claude/remake_'
SHEETS = {
    'xeen_archer': [C.format('archer')], 'xeen_orc': [C.format('orc')], 'xeen_demonhead': [C.format('demonhead')],
    'xeen_giant': [C.format('giant')], 'xeen_ninja': [C.format('ninja')], 'xeen_hornet': [C.format('hornet')],
    'xeen_ogre': [C.format('ogre')], 'xeen_jester': [C.format('jester')], 'xeen_beholderbat': [C.format('beholderbat')],
    'xeen_annihilator': ['xeen_annihilator_claude/review/ingame/live_sheet.jpg'],
    'xeen_kni_ghost': [C.format('rider')],
    'xeen_dwa1_cloaked': [R + 'c/before_after_skeleton_mad_dwarves.jpg'],
    'xeen_ske_a': [R + 'c/before_after_skeleton_mad_dwarves.jpg'],
    'xeen_seas': [R + 'd/preview_seas_water.png'],
    'xeen_ogr': [R + 'd/before_after_darkside_ogres.jpg'],
    'xeen_hyd': [R + 'd/before_after_gamma_tomb_ice.jpg', R + 'b/before_after_vampires_hydra.jpg'],
    'xeen_m242': [R + 'a/sheets/r3_tomb_ghosts.jpg', R + 'd/before_after_gamma_tomb_ice.jpg'],
    'xeen_m390': [R + 'a/sheets/r2_r1_great_birds.jpg'], 'xeen_m258': [R + 'a/sheets/r2_r1_great_birds.jpg'],
    'xeen_guardian': [R + 'a/sheets/r4_floating_skulls.jpg'], 'xeen_bf': [R + 'a/sheets/r5_ice_troll.jpg'],
    'xeen_basilisk': [R + 'a/sheets/r6_iguanasaurus.jpg'],
    'xeen_witch': [R + 'b/before_after_coven.jpg'], 'xeen_toad': [R + 'b/before_after_sewer_stalkers.jpg'],
    'xeen_m504': [R + 'b/before_after_golems.jpg'], 'xeen_m438': [R + 'b/before_after_screamer.jpg'],
    'xeen_m274': [R + 'b/before_after_characters.jpg'], 'xeen_lch': [R + 'b/before_after_characters.jpg'],
    'xeen_demon': [R + 'b/before_after_characters.jpg'], 'xeen_m422': [R + 'b/before_after_vampires_hydra.jpg'],
    'xeen_hrp': [R + 'c/before_after_harpies.jpg', R + 'c/before_after_bat_queen.jpg'],
    'xeen_bar1': [R + 'c/before_after_barbarians.jpg', R + 'b/before_after_characters.jpg'],
    'xeen_m524': [R + 'c/before_after_snake_men.jpg'],
}


def read_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    length = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + length]), len(data)


def mesh_tris(gltf, index):
    total = 0
    for primitive in gltf['meshes'][index]['primitives']:
        if 'indices' in primitive:
            total += gltf['accessors'][primitive['indices']]['count'] // 3
        else:
            total += gltf['accessors'][primitive['attributes']['POSITION']]['count'] // 3
    return total


def lod_counts(gltf):
    """Triangles per LOD level and per shadow LOD level, summed over every mesh the scene draws."""
    lods, shadows = [], []
    for node in gltf['nodes']:
        if 'mesh' not in node:
            continue
        mesh = gltf['meshes'][node['mesh']]
        extras = mesh.get('extras') or {}
        chain = [node['mesh']] + list(extras.get('openyamm_lods', []))
        for level, index in enumerate(chain):
            while len(lods) <= level:
                lods.append(0)
            lods[level] += mesh_tris(gltf, index)
        for level, index in enumerate(extras.get('openyamm_shadow_lods', [])):
            while len(shadows) <= level:
                shadows.append(0)
            shadows[level] += mesh_tris(gltf, index)
    return lods, shadows


def read_table(path, key_column, columns):
    rows = {}
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            cells = line.rstrip('\n').split('\t')
            if not cells or not cells[0].isdigit():
                continue
            rows.setdefault(cells[key_column], []).append([cells[c] for c in columns])
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--since', default='2026-12-01')
    args = parser.parse_args()
    os.chdir(ROOT)
    since = datetime.datetime.fromisoformat(args.since).timestamp()

    names = read_table(f'{TABLES}/monster_data.txt', 2, [0, 1])            # descriptor -> [id, name]
    sizes = read_table(f'{TABLES}/monster_descriptors.txt', 1, [2, 3])     # descriptor -> [height, radius]
    with open(f'{DEV}/actors.yml', encoding='utf-8') as f:
        actors = yaml.safe_load(f)
    bindings = actors if isinstance(actors, list) else actors.get('actors') or actors.get('bindings') or []

    installed = sorted(n[:-4] for n in os.listdir(DEV)
                       if n.endswith('.glb') and os.path.getmtime(f'{DEV}/{n}') >= since and '_deco_' not in n)
    known = {stem for _, stems in GROUPS for stem in stems}
    attachment_of = {}
    for binding in bindings:
        for attachment in binding.get('attachments') or []:
            attachment_of.setdefault(os.path.basename(attachment['model'])[:-4], set()).add(
                os.path.basename(binding['model'])[:-4])

    models = {}
    # Attachments the listed monsters wear that were installed earlier, possibly by another world (MM6 swords).
    worn = {}
    for binding in bindings:
        if os.path.basename(binding.get('model', ''))[:-4] in installed:
            for attachment in binding.get('attachments') or []:
                worn[os.path.basename(attachment['model'])[:-4]] = attachment['model']
    paths = {stem: f'worlds/xeen/models/{stem}.glb' for stem in installed}
    for stem, path in worn.items():
        paths.setdefault(stem, path)
    for stem, path in paths.items():
        dev, dev_bytes = read_glb(f'assets_dev/{path}')
        src_path = f'assets_source/{path}'
        lods, shadows = lod_counts(dev)
        entry = {
            'stem': stem,
            'url': f'../../../../{src_path}',
            'installed_bytes': dev_bytes,
            'installed_at': datetime.datetime.fromtimestamp(os.path.getmtime(f'assets_dev/{path}')).strftime(
                '%Y-%m-%d %H:%M'),
            'lods': lods,
            'shadow_lods': shadows,
            'skins': [v['name'] for v in (dev.get('extensions') or {}).get('KHR_materials_variants', {})
                      .get('variants', [])],
            'clips': sorted(a.get('name', '') for a in dev.get('animations', [])),
            'attached_to': sorted(attachment_of.get(stem, [])),
            'monsters': [],
            'problems': [],
            'sheets': [f'../../{p}' for p in SHEETS.get(stem, [])
                       if os.path.exists(f'level_generation/creatures/{p}')],
        }
        if not os.path.exists(src_path):
            entry['problems'].append('no source GLB in assets_source')
        else:
            src, _ = read_glb(src_path)
            # The installer's backface split adds a flipped copy of double-sided faces, so the installed (drawn) LODs
            # may be larger than the source's; shadow LODs are not split.
            entry['source_lods'], source_shadows = lod_counts(src)
            if len(entry['source_lods']) != len(lods) or source_shadows != shadows:
                entry['problems'].append('source and installed GLB have different LOD chains')
        models[stem] = entry

    for binding in bindings:
        stem = os.path.basename(binding.get('model', ''))[:-4]
        if stem not in models:
            continue
        descriptor = binding['descriptor']
        size = (sizes.get(descriptor) or [['', '']])[0]
        models[stem]['monsters'].append({
            'descriptor': descriptor,
            'rows': names.get(descriptor, []),
            'skin': binding.get('skin', ''),
            'scale': binding.get('scale'),
            'height': size[0], 'radius': size[1],
            'attachments': [{'stem': os.path.basename(a['model'])[:-4], 'node': a.get('node', '')}
                            for a in binding.get('attachments') or []],
        })

    groups = []
    for title, stems in GROUPS:
        groups.append({'title': title, 'stems': [s for s in stems if s in models]})
    attachments = [s for s in installed if s not in known and models[s]['attached_to']]
    others = [s for s in installed if s not in known and s not in attachments]
    groups.append({'title': 'Attachments', 'stems': attachments})
    groups.append({'title': 'Older attachments they wear', 'stems': sorted(s for s in models if s not in installed)})
    if others:
        groups.append({'title': 'Other models installed in this period', 'stems': others})
    for stem in known - set(models):
        print(f'warning: {stem} was not installed since {args.since}', file=sys.stderr)

    manifest = {'generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'since': args.since,
                'groups': groups, 'models': models}
    with open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=1)
    print(f'{len(models)} models, {sum(len(m["monsters"]) for m in models.values())} monster bindings')
    for stem, model in models.items():
        if model['problems']:
            print(f'{stem}: {"; ".join(model["problems"])}')


if __name__ == '__main__':
    main()
