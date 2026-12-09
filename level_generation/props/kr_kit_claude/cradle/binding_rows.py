#!/usr/bin/env python3
"""Write the Cradle's fifteen rows into kr_kit_claude/binding.yml (the block between the cradle markers), from
cradle/rows.json (build_cradle.py's measured extents): each binding's height is its model's own extent, so every
row draws at scale 1 and a swap changes only what should change (cradles.md 3). Hints: cradles.md section 10.
The rows' names are literals in lane W's Lua (cradles.md 7)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BINDING = os.path.join(HERE, '..', 'binding.yml')
TREES = {'ironwood': 'Ironwood', 'skyseed': 'Skyseed', 'pearl': 'Pearl', 'stonefruit': 'Stonefruit',
         'aimgrain': 'Aim-grain', 'quickpod': 'Quickpod', 'clover': 'Clover'}
LAMP = {'empty': 'white', 'sapling': 'cyan, pulsing', 'young': 'cyan, pulsing', 'bare': 'green',
        'growing': 'cyan, pulsing', 'ripe': 'gold', 'eaten': 'green'}


def hint(row):
    if row == 'kr_cradle_empty':
        return 'Cradle (empty)'
    if row in ('kr_cradle_sapling', 'kr_cradle_young'):
        return 'Cradle: growing'
    if row.startswith('kr_cradle_ripe_'):
        return f"{TREES[row.rsplit('_', 1)[1]]} tree: ripe"
    if row == 'kr_cradle_bare':
        return 'A tree of yours'
    return {'kr_typebed_empty': 'Type bed (empty)', 'kr_typebed_growing': 'Type bed: growing',
            'kr_typebed_ripe': 'Type tree: ripe', 'kr_typebed_eaten': 'A type tree'}[row]


def main():
    rows = json.load(open(os.path.join(HERE, 'rows.json')))
    lines = ['# --- cradle rows (cradle/binding_rows.py; trees from kr_trees_claude, bed kr_cradle_bed, arm parts) ---']
    for r in rows:
        state = r['row'].split('_')[2] if not r['row'].startswith('kr_cradle_ripe') else 'ripe'
        tris = r.get('lod_triangles', [r['triangles']])
        lines += [f"- name: {r['row']}          # lamp {LAMP.get(state, 'gold')}; triangles a level {tris}",
                  f"  model: worlds/kore/models/{r['row']}.glb",
                  f"  height: {r['extent']:g}",
                  '  yaw: facing']
        if os.path.exists(os.path.join(HERE, '..', 'export', 'kr_cradle_arm_upper.glb')):
            # Wave 1: the watering arm, two parts with clips `fold` and `water`; the sapling's forearm carries the
            # stream and idles in `water` (ANIMATED_DECORATIONS.md: parts, idle).
            fore = 'kr_cradle_arm_fore_water' if r['row'] == 'kr_cradle_sapling' else 'kr_cradle_arm_fore'
            lines.append(f"  parts: [worlds/kore/models/kr_cradle_arm_upper.glb, worlds/kore/models/{fore}.glb]")
            if r['row'] == 'kr_cradle_sapling':
                lines.append('  idle: water')
        lines.append(f"  row: {{hint: '{hint(r['row'])}', radius: 280, height: 112}}")
    lines.append('# --- end of cradle rows ---')
    block = '\n'.join(lines) + '\n'
    head = ('# Lane P (kore/lanes/P.md): Meshy props and the Cradle\'s rows, merged by Kore\'s build.py (lane W) into\n'
            '# worlds/kore/models/decorations.yml (numbers 5001-5999). Models installed by tools/install_model.py\n'
            '# --world kore. Origin at the bottom centre, front glTF +Z (the Cradle\'s lamp faces front).\n'
            'decorations:\n')
    text = open(BINDING).read() if os.path.exists(BINDING) else head
    start, end = text.find('# --- cradle rows'), text.find('# --- end of cradle rows ---')
    if start >= 0:
        text = text[:start] + block + text[end + len('# --- end of cradle rows ---\n'):]
    else:
        text += block
    tmp = BINDING + '.tmp'
    open(tmp, 'w').write(text)
    os.replace(tmp, BINDING)
    print('binding.yml: cradle rows', len(rows))


main()
