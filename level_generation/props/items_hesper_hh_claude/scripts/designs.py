"""Writes designs.json, the per-design record the pipeline scripts read (MM9's format, items_mm9_claude), for every
Hesper item icon (hesper_hive world/source/items.yml) that has no ground model yet.

One design per icon (the engine binds ground models by icon). Every design is route `meshy`: Meshy Smart Topology
untextured (5 credits) from the icon's Codex master (hesper_hive art/ui/finished/<icon>_master.png), Codex paint +
material mask over grey guides, registration, the mask-driven PBR bake (GROUND_ITEM_3D_PLAYBOOK.md with MM9's bake).
`master: painting` uses the icon master as the Meshy input; `master: codex` first asks Codex for a three-quarter view
(volumetric items whose master is a straight front view and that stand on the ground: the helm, the greaves).

Binding length: a Kreegan item takes its like-item's engine binding length (the MM6-MM8 item it replaces in the hand
and on the paper doll, so it lies at the same size); an implant (like a potion) takes MM9's icon rule, the icon's
longest opaque side in logical pixels x 0.9.
Usage: python3 -I scripts/designs.py"""
import json
import re
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
HIVE = REPO / 'level_generation/projects/hesper_hive'
FINISHED = HIVE / 'art/ui/finished'
ICONS = HIVE / 'art/ui/install/icons_x2'
sys.path.insert(0, str(HIVE / 'art/tools'))
from hh_kreegan_loot_art import ITEMS as KL_ART  # noqa: E402  (the KL icons' prompts: what each item shows)

# family: (mask classes, unseen material, triangle budget, rest)
FAMILIES = {
    'implant': (['horn', 'leather', 'metal', 'gem'], 'leather', 2400, 'pca_front'),
    'weapon': (['horn', 'leather', 'metal', 'gem'], 'horn', 2400, 'pca_front'),
    'armor': (['horn', 'leather', 'metal', 'gem'], 'leather', 3000, 'pca_front'),
    'shield': (['horn', 'metal', 'leather', 'gem'], 'horn', 2000, 'pca_front'),
    'helm': (['horn', 'metal', 'leather', 'gem'], 'leather', 2400, None),
    'boots': (['horn', 'metal', 'leather'], 'leather', 3000, None),
    'gauntlets': (['horn', 'metal', 'leather'], 'leather', 2200, 'pca_front'),
    'belt': (['leather', 'horn', 'metal', 'gem'], 'leather', 1600, 'pca_front'),
    'cloak': (['leather', 'horn', 'metal'], 'leather', 2400, 'pca'),
    'ring': (['metal', 'horn', 'gem'], 'metal', 1200, 'pca'),
    'amulet': (['metal', 'leather', 'horn', 'gem'], 'metal', 1600, 'pca_front'),
    'bottle': (['gem', 'metal', 'horn', 'leather'], 'gem', 1600, None),
}
KL_FAMILY = {
    'blaster_shotgun': 'weapon', 'blaster_cannon': 'weapon', 'ember_blade': 'weapon', 'harrower_warglaive': 'weapon',
    'ion_pike': 'weapon', 'hive_sting': 'weapon', 'pit_cleaver': 'weapon', 'crucible_maul': 'weapon',
    'spinebow': 'weapon', 'chitin_plate': 'armor', 'chitin_mail': 'armor', 'hellhound_hide': 'armor',
    'carapace_shield': 'shield', 'horned_helm': 'helm', 'sinew_girdle': 'belt', 'ashwing_cloak': 'cloak',
    'talon_gauntlets': 'gauntlets', 'clawed_greaves': 'boots', 'ember_signet': 'ring', 'ganglion_amulet': 'amulet',
    'ichor_draught': 'bottle', 'vent_draught': 'bottle', 'royal_jelly': 'bottle'}
CODEX_MASTER = {'horned_helm', 'clawed_greaves'}
# What each implant shows (the master paintings, art/ui/finished/hh_implant_<key>_master.png; INDEX.md).
IMPLANTS = {
    'neural_loom': 'a net of glowing violet filaments hanging from a small bone-ivory alloy node with a cyan light',
    'berserkers_seed': 'a swollen seed pod of dark plum chitin petals opening round a molten ember-orange heart, '
                       'thin thorny red tendrils trailing from one end',
    'kreegan_heart': 'a dark red demon heart with thick vessels on top, half shelled in plum chitin plates, ember-'
                     'orange light glowing through its veins',
    'mana_gland': 'a pear-shaped translucent violet gland glowing blue-white inside, a bone-ivory collar with cyan '
                  'lights at its neck and two short red vessel stubs',
    'blood_siphon': 'an oxblood bladder held in a curved bone-and-alloy frame with cyan lights, ending in a long '
                    'steel needle',
    'adrenaline_gland': 'a round cluster of glowing amber-yellow gland lobes in a dark red chitin cage, three steel '
                        'spikes and a curled alloy tube with cyan lights',
    'ember_lattice': 'a slightly curved plate of black chitin hexagonal scales with ember-orange glowing seams between '
                     'them, ragged edges',
    'chitin_graft': 'a curved plum chitin plate with dark red ribs like a bat wing, two bone-ivory hooks at its lower '
                    'corners',
    'mirror_carapace': 'a curved mirror-polished plum chitin plate with a silver sheen, ribbed dark red edges',
    'reflex_mesh': 'a short spine of five bone-ivory vertebrae with hooked spurs on a dark red sinew core, cyan '
                   'light between them',
    'kinetic_coil': 'a cylinder of dark red sinew wound with bone-ivory alloy rings with cyan lights at the ends',
    'hunters_eye': 'a large amber-orange slit-pupil eye set in a bone-ivory alloy ring with cyan lights, red '
                   'tendrils trailing behind',
    'converter': 'a bone-ivory alloy horn-shaped casing with cyan lights, opened down its length to show rainbow '
                 'coloured fluid veins (red, orange, green, blue, violet) running into a glowing pale-gold tip',
}
MATERIALS = ('Kreegan demon materials: near-black chitin with a faint purple cast, bone ivory horn and claw, dark worn '
             'bronze fittings, dark red-maroon flesh and sinew, molten ember-orange glow')


def opaque_side(path):
    with Image.open(path) as icon:
        box = icon.convert('RGBA').getchannel('A').point(lambda alpha: 255 if alpha > 16 else 0).getbbox()
    return max(box[2] - box[0], box[3] - box[1])


def engine_lengths():
    lengths = {}
    for line in (REPO / 'assets_dev/engine/world_items/items.yml').read_text().splitlines():
        match = re.search(r'icon: ([^,]+), model: [^,]+, length: ([0-9.]+)', line)
        if match:
            lengths[match.group(1)] = float(match.group(2))
    return lengths


def engine_icons():
    icons = {}
    for line in (REPO / 'assets_dev/engine/data_tables/items.txt').read_text(errors='replace').splitlines()[1:]:
        cells = line.split('\t')
        if len(cells) > 2 and cells[0].strip().isdigit():
            icons[int(cells[0])] = cells[1].strip()
    return icons


def main():
    items = yaml.safe_load((HIVE / 'world/source/items.yml').read_text())['items']
    bound = set(re.findall(r'icon: ([^,]+),', (HIVE / 'world/world_items/items.yml').read_text()))
    lengths, icons = engine_lengths(), engine_icons()
    designs = {}
    for key, row in items.items():
        icon = row.get('icon')
        if not icon or icon in bound:
            continue
        if icon.startswith('hh_implant_'):
            name = icon[len('hh_implant_'):]
            family, identity = 'implant', f"{row['name']}, a Kreegan implant: {IMPLANTS[name]}"
            length = round(opaque_side(ICONS / f'{icon}.png') / 2 * 0.9, 1)
        else:
            name = icon[len('hh_kl_'):]
            family = KL_FAMILY[name]
            identity = KL_ART[name][2]
            identity = identity[0].upper() + identity[1:]
            length = lengths[icons[row['like']]]
        classes, unseen, tris, rest = FAMILIES[family]
        design = designs.setdefault(icon, {
            'title': row['name'], 'family': family, 'route': 'meshy', 'items': [], 'icon': icon,
            'icon_path': str(ICONS / f'{icon}.png'), 'painting': str(FINISHED / f'{icon}_master.png'),
            'identity': identity, 'materials': f'{identity}. {MATERIALS}',
            'material_classes': classes, 'unseen_material': unseen, 'tris': tris, 'normal': 1.0, 'length': length,
            'master': 'codex' if name in CODEX_MASTER else 'painting'})
        if rest:
            design['rest'] = rest
        design['items'].append(row['id'])
    overrides_path = HERE / 'design_overrides.yml'
    overrides = (yaml.safe_load(overrides_path.read_text()) or {}) if overrides_path.exists() else {}
    for key, values in overrides.items():
        if key in designs:
            designs[key].update(values)
            for field in [f for f, v in values.items() if v is None]:
                del designs[key][field]
    (HERE / 'designs.json').write_text(json.dumps(designs, indent=1) + '\n')
    print(len(designs), 'designs:', sum(1 for d in designs.values() if d['family'] == 'implant'), 'implants')


if __name__ == '__main__':
    main()
