"""Writes designs.json, the per-design record the pipeline scripts read (the MAW and MM9 projects' format), from
classification.json (classify.py; its blender designs only) and design_overrides.yml (hand corrections per design,
applied last). Copied from level_generation/props/items_mm9_claude/scripts/designs.py.

Family defaults: the material classes Codex may paint in the mask (material_masks.py) and the interior material of
surfaces no view sees. Every design is built in Blender (`geometry: procedural`, scripts/build_xeen.py writes
work/procedural/<design>.glb), except route meshy (lane S's statuettes and dolls: `geometry: meshy_st`, the Meshy Smart
Topology shape stood up by scripts/stand_meshy.py into the same file). The contributed armour ladder
(classify.py, `source: armour_contrib`): helms and boots are route meshy with their family's mask classes and budget,
body armour route relief (`geometry: relief`, scripts/build_relief.py; no paint or bake). The second delivery
(`source: accessories_contrib`, D-247 Q8) the same way by family: gauntlets (`lay`) and cloaks meshy, shields, belts
and amulets relief (`relief_template`), rings, Wakazashi and Nunchakas procedural.
Usage: python3 -I scripts/designs.py"""
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
ICON_PROJECT = HERE.parents[1] / 'ui/xeen_item_icons'
# family: (mask classes, unseen material, triangle budget, rest)
FAMILIES = {
    'armor': (['metal', 'leather', 'cloth', 'gem'], 'leather', 3000, 'pca_front'),
    'helm': (['metal', 'leather', 'cloth', 'gem', 'horn'], 'leather', 3000, None),
    'boots': (['metal', 'leather', 'cloth', 'horn'], 'leather', 3500, None),
    'gauntlets': (['metal', 'leather', 'cloth', 'gem'], 'leather', 2200, 'pca_front'),
    'shield': (['metal', 'leather', 'horn', 'gem'], 'horn', 1200, None),
    'ring': (['metal', 'gem'], 'metal', 800, None),
    'amulet': (['metal', 'gem', 'cloth'], 'metal', 1200, None),
    'belt': (['metal', 'leather', 'cloth', 'gem'], 'leather', 1400, None),
    'book': (['leather', 'cloth', 'metal', 'horn'], 'horn', 900, None),
    'scroll': (['cloth', 'horn', 'metal'], 'horn', 900, None),
    'bottle': (['gem', 'metal', 'horn', 'cloth'], 'gem', 1200, None),
    'key': (['metal'], 'metal', 600, None),
    'misc': (['metal', 'leather', 'cloth', 'horn', 'gem'], 'horn', 2400, None),
    'cloak': (['cloth', 'metal', 'gem', 'leather'], 'cloth', 3000, None),
    'nunchakas': (['horn', 'metal', 'cloth', 'gem'], 'horn', 2400, None),
}
# Relief templates per family (build_relief.py): the engine's (items_claude build_icon_relief.py TEMPLATES).
RELIEF_TEMPLATE = {'armor': 'armour', 'shield': 'shields', 'amulet': 'amulets', 'belt': 'misc'}
WEAPON = (['metal', 'leather', 'cloth', 'horn', 'gem'], 'metal', 2400, None)
# Route meshy (sculptural, lane S): dolls by default; the statuettes are one material (design_overrides.yml).
MESHY = (['cloth', 'leather', 'metal', 'horn'], 'cloth', 3000, None)
# Long weapons on route meshy (D-249's polearms and staves, D-255's artifact maces): Meshy stands them up as
# painted; stand_meshy.py lays them down along +Y, as the engine's weapon models lie.
LONG_FAMILIES = {'spear', 'staff', 'sword', 'sword2h', 'axe2h', 'mace'}
MASK_NOTES = {'horn': 'wood, bone, horn, stone, parchment, paper and other matte non-metal solids'}


def main():
    classification = json.loads((HERE / 'classification.json').read_text())
    overrides_path = HERE / 'design_overrides.yml'
    overrides = (yaml.safe_load(overrides_path.read_text()) or {}) if overrides_path.exists() else {}
    designs = {}
    for key, entry in classification.items():
        if entry['route'] not in ('blender', 'meshy', 'relief'):
            continue   # reuse (an engine model) and dropped designs are not built here
        meshy = entry['route'] == 'meshy'
        armour = entry.get('source') in ('armour_contrib', 'accessories_contrib')
        root = REPO if armour else ICON_PROJECT
        classes, unseen, budget, _ = FAMILIES.get(entry['family'], WEAPON) if armour else MESHY if meshy else \
            FAMILIES.get(entry['family'], WEAPON)
        record = {
            'title': entry['name'], 'family': entry['family'], 'route': entry['route'], 'items': entry['items'],
            'icon_path': str(root / entry['icon_file']), 'painting': str(root / entry['master']),
            'icon': entry['icon'], 'builder': 'stand_meshy' if meshy else entry['builder'],
            'identity': entry['description'], 'materials': entry['description'],
            'material_classes': classes, 'unseen_material': unseen, 'normal': 1.0,
            'length': entry['length'],
        }
        if entry['route'] == 'relief':
            record['geometry'] = 'relief'
            record['relief_template'] = RELIEF_TEMPLATE[entry['family']]
        elif meshy:
            # Smart Topology at about 3,000 triangles; prep reduces only what is well over the budget.
            record.update({'geometry': 'meshy_st', 'tris': budget, 'smooth_angle': 40})
            if armour:
                record['settle'] = True   # stand_meshy.py: rests on its stable hull face, not Meshy's lowest point
            if entry['family'] == 'gauntlets':
                record['lay'] = True      # stand_meshy.py: laid on its back or palm first, then settled
            elif entry['family'] == 'ring':
                record.update(lay='flat', settle_limit=60)   # laid on its side (thinnest axis up), then settled
            elif entry['family'] in LONG_FAMILIES:
                record.update(lay='long', settle_limit=60)   # laid along +Y, its flat side down, then settled
        else:
            # Built to its own budget in build_xeen.py: prep must not reduce it.
            record['geometry'] = 'procedural'
            record['smooth_angle'] = 35
        record.update(overrides.get(key, {}))
        designs[key] = record
    (HERE / 'designs.json').write_text(json.dumps(designs, indent=1) + '\n')
    print(len(designs), 'designs')


if __name__ == '__main__':
    main()
