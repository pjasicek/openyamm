#!/usr/bin/env python3
"""Write binding.yml (lane V-P's fragment for world/tools/build_world.py) from the finished exports.

Each decoration row: the prop's binding height, a blocking radius from the model's footprint where the party bumps
into it without a collision proxy, the light of glowing props; props with a props.json `collision` profile get
`collision: model` and their proxy (scripts/collision.py writes world/models/collision/<prop>.gltf). Scaled copies
(SCALED) reuse a prop's model and proxy at another height. The brood heart is an actor (V-W's HH Brood Heart rows),
not a decoration: bound by lane V-W (see lanes/V-P.md).
Usage: binding.py [--check]  (writes binding.yml; --check prints the footprints only)"""
import json
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
from texture_quality import accessor, read_glb  # noqa: E402

PROPS = {k: v for k, v in json.loads((KIT / 'props.json').read_text()).items() if isinstance(v, dict)}

# name -> (hint, yaw, light radius or 0, blocking radius share of the footprint or None for none, flags)
ROWS = {
    'hh_geyser_vent': ('Fire geyser', 'random', 520, None, 0),
    'hh_fumarole': ('Steaming fumarole', 'random', 0, None, 0),
    'hh_ruin_panel': ('Fallen alloy panel', 'random', 0, None, 0),
    'hh_ruin_pylon': ('Broken Ancient pylon', 'random', 420, None, 0),
    'hh_ruin_tower_tip': ('Fallen tower tip', 'random', 0, None, 0),
    'hh_bonegilt_debris': ('Gilded bone debris', 'random', 0, 0.6, 0),
    'hh_war_banner': ('War banner of Hornholt', 'facing', 0, None, 0),
    'hh_war_banner_torn': ('Torn war banner', 'facing', 0, None, 0),
    'hh_weapon_rack': ('Weapon rack', 'facing', 0, None, 0),
    'hh_brood_cage': ('Brood cage', 'random', 300, None, 0),
    'hh_horn_lantern': ('Horn brazier tower', 'random', 900, None, 0),
    'hh_war_cart': ('War cart', 'facing', 0, None, 0),
    'hh_rubble_heap': ('Rubble', 'random', 260, None, 0),
    'hh_coil_stone': ('Coil stone', 'facing', 600, None, 0),
    'hh_coil_stone_split': ('Split coil stone', 'facing', 300, None, 0),
    'hh_crown_spikes': ('Horn spikes', 'random', 0, None, 0),
    'hh_chitin_growth': ('Chitin growth', 'random', 0, None, 0),
    'hh_egg_clutch': ('Egg clutch', 'random', 300, 0.75, 0),
    'hh_egg_husks': ('Burst egg clutch', 'random', 0, 0.75, 0),
    # D11 set pieces (lane V-D1 places them; the Lua swaps the pairs)
    'hh_spawn_cradle': ('Spawning cradle', 'facing', 300, None, 0),
    'hh_anchor_horn': ('Anchor horn', 'facing', 0, None, 0),
    'hh_anchor_horn_broken': ('Broken anchor horn', 'facing', 0, None, 0),
    'hh_demon_gate': ('The Demon Gate', 'facing', 0, None, 0),
    'hh_demon_gate_dead': ('The Demon Gate, shut', 'facing', 0, None, 0),
    'hh_siege_engine': ('Kreegan siege engine', 'facing', 0, None, 0),
}
# Scaled copies: name -> (source prop, height, hint)
SCALED = {
    'hh_geyser_vent_large': ('hh_geyser_vent', 200, 'Fire geyser'),
    'hh_ruin_pylon_tall': ('hh_ruin_pylon', 900, 'Broken Ancient pylon'),
    'hh_coil_stone_tall': ('hh_coil_stone', 680, 'Coil stone'),
    'hh_crown_spikes_large': ('hh_crown_spikes', 800, 'Horn spikes'),
    'hh_crown_spikes_giant': ('hh_crown_spikes', 1400, 'Great horn spikes'),
    'hh_chitin_growth_large': ('hh_chitin_growth', 540, 'Chitin growth'),
    'hh_egg_clutch_large': ('hh_egg_clutch', 220, 'Egg clutch'),
}


def footprint(name):
    """Half extents (x, z in glTF = ground plane) and height of the LOD0 mesh, in game units at the prop's height."""
    doc, binary = read_glb(KIT / 'export' / f'{name}.glb')
    points = []
    for mesh in doc['meshes'][:1]:
        for prim in mesh['primitives']:
            points.append(accessor(doc, binary, prim['attributes']['POSITION']))
    p = np.concatenate(points)
    scale = PROPS[name]['height'] / np.ptp(p[:, 1])
    return np.ptp(p[:, 0]) / 2 * scale, np.ptp(p[:, 2]) / 2 * scale


def light(name):
    glow = PROPS[name].get('glow') or PROPS.get(PROPS[name].get('paint_of', ''), {}).get('glow')
    return glow['color'] if glow else None


def entry(name, model, height, hint, yaw, light_radius, share, flags, source):
    e = {'name': name, 'model': f'worlds/hesper/models/{model}.glb', 'height': height, 'yaw': yaw}
    spec = PROPS[source]
    if spec.get('collision') or (spec.get('paint_of') and PROPS[spec['paint_of']].get('collision')):
        proxy = spec.get('paint_of') or source
        e.update({'collision': 'model', 'collision_model': f'worlds/hesper/models/collision/{proxy}.gltf',
                  'collision_scatter': True})
    hx, hz = footprint(model)
    scale = height / PROPS[model]['height']
    radius = 0 if share is None else int(round(min(hx, hz) * scale * share))
    row = {'hint': hint, 'radius': radius, 'height': int(height)}
    color = light(source)
    if light_radius and color:
        row['light'] = {'radius': int(light_radius * max(1.0, scale ** 0.5)), 'color': list(color)}
    if flags:
        row['flags'] = flags
    e['row'] = row
    return e, (hx * scale * 2 / 80, hz * scale * 2 / 80, height / 80)


def main():
    check = '--check' in sys.argv
    out, sizes = [], {}
    for name, (hint, yaw, lr, share, flags) in ROWS.items():
        if not (KIT / 'export' / f'{name}.glb').exists():
            print('MISSING', name)
            continue
        e, size = entry(name, name, PROPS[name]['height'], hint, yaw, lr, share, flags, name)
        out.append(e)
        sizes[name] = size
    for name, (source, height, hint) in SCALED.items():
        if not (KIT / 'export' / f'{source}.glb').exists():
            continue
        _, yaw, lr, share, flags = ROWS[source]
        e, size = entry(name, source, height, hint, yaw, lr, share, flags, source)
        out.append(e)
        sizes[name] = size
    for name, (w, d, h) in sizes.items():
        print(f'{name:28s} {w:5.1f} x {d:5.1f} m, {h:4.1f} m tall')
    if check:
        return
    import yaml
    head = ('# Lane V-P (level_generation/projects/hesper_hive/lanes/V-P.md): map-2 (Vharakesh) dressing props.\n'
            '# Written by scripts/binding.py from props.json and the exports; world/tools/build_world.py merges it into\n'
            "# the world's decorations.yml and decoration rows (numbers in world/source/decoration_ids.yml). Models: 80 game\n"
            '# units per metre, origin bottom centre, glTF +Z forward, installed in output/hesper_hive/root. Collision\n'
            '# proxies: scripts/collision.py -> world/models/collision/. Scaled copies reuse a model and its proxy. The same\n'
            '# list is bound indoors too (indoor_decorations; D08-D14 and the D11 set pieces).\n')
    (KIT / 'binding.yml').write_text(head + yaml.safe_dump({'decorations': out, 'indoor_decorations': out}, sort_keys=False, width=118))
    print('BINDING', len(out))


if __name__ == '__main__':
    main()
