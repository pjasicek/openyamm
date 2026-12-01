"""Sorts the 64 Xeen item icons (xeen_item_*, the Xeen icon project's manifest.yml `targets`) and the contributed armour
ladder's 30 items into ground-model routes and writes routes.tsv and classification.json, the per-design record the other scripts read (key x<file suffix>:
route, builder, item ids, binding length, the icon project's HD painting and icon, and a description, the manifest's
`draw`). One design per icon; the seven base icons (katana, scimitar ...) each serve every tier of their weapon.

    python3 -I scripts/classify.py

Routes (decided by lane A2, 2026-11-20):
  blender     built from Blender components (build_xeen.py; the builder column names the kind), Codex paint + mask
  reuse       bound to an installed engine model (`reuse` below), nothing built
  meshy       sculptural: needs Meshy, which is lane S's; not built and not bound here
  dropped     not a quest item: the user's scope change of 2026-11-20 keeps ground models for quest items only (the
              new weapon bases and the artifacts are dropped or reskinned onto MM6-MM8 items with engine models)
  relief      body armour of the contributed armour ladder (DECISIONS U-20, 2026-12-01): the engine's accepted icon
              relief (build_relief.py), textured with the contributor's HD original, 1.3x the icon rule

The contributed armour ladder (tools/xeen/armour_art.yml, read only; the main session owns it) adds one design per
item: body armour route relief, helms and boots route meshy (the original is the Smart Topology master, then the same
paint + mask bake). Its paths (`master`: the HD original, `icon_file`: the installed x2 icon) are repo-relative
(`source: armour_contrib`), the icon project's are relative to that project.
"""
import csv
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
ICON_PROJECT = HERE.parents[1] / 'ui/xeen_item_icons'
ARMOUR_ART = REPO / 'tools/xeen/armour_art.yml'
ARMOUR_ICONS = 'assets_dev/worlds/xeen/icons_x2'
ARMOUR_SLOTS = (('armor', 'armor', 0), ('helm', 'helm', 1), ('boots', 'boots', 2))
# Per armour set (armour_art.yml n): the set's name and, per slot, the item's title and what the original shows (the
# paint brief's object and materials).
ARMOUR = {
    1: ('Wooden', {
        'armor': ('Wooden Armor', 'a sleeveless cuirass of vertical honey-coloured wooden planks with knots and grain, '
                  'bound with thick tan rope knots, a high brown leather collar, a brown leather belt with an iron '
                  'buckle, ragged cream canvas fringe at the shoulders and hem'),
        'helm': ('Wooden Helmet', 'a rounded helmet of vertical honey-coloured wooden planks tied with tan rope '
                 'knots, a riveted brown leather band round the rim, a face opening, ragged cream canvas hanging at '
                 'the sides, dark brown leather lining inside'),
        'boots': ('Wooden Boots', 'a pair of boots: red-brown suede leather feet and cuffs, the shins clad in '
                  'vertical honey-coloured wooden planks tied with tan rope, ragged cream canvas tufts, dark soles')}),
    2: ('Sheet Metal', {
        'armor': ('Sheet Metal Chainmail', 'a short-sleeved coat of battered, dented rusty-brown sheet-metal plates '
                  'riveted over grey iron chain mail, a brown leather belt with an iron buckle'),
        'helm': ('Sheet Metal Helmet', 'a helmet of overlapping dented rusty-brown sheet-metal plates with rivets and '
                 'a stitched leather seam, a T-shaped face opening, a grey iron chain-mail curtain round the neck'),
        'boots': ('Sheet Metal Boots', 'a pair of brown leather boots reinforced with rusty riveted sheet-metal plates '
                  'on the toes and shins, grey chain-mail panels, leather straps with iron buckles, dark soles')}),
    3: ('Bronze', {
        'armor': ('Bronze Chainmail', 'a sleeveless cuirass of rows of overlapping riveted bronze plates, brown '
                  'leather side straps with bronze buckles, a grey iron chain-mail collar and hem'),
        'helm': ('Bronze Helmet', 'a rounded bronze dome helmet with riveted bronze bands, a bronze brim, long '
                 'bronze cheek and neck plates, dark leather lining inside'),
        'boots': ('Bronze Boots', 'a pair of leather boots covered in horizontal riveted bronze bands, bronze toe '
                  'caps, thick dark studded soles')}),
    4: ("Wanderer's", {
        'armor': ("Wanderer's Leather Vest", 'a sleeveless vest of overlapping ragged reddish-brown weathered leather '
                  'scales and patches, stitched seams, front lacing with cream bone toggles'),
        'helm': ("Wanderer's Leather Helmet", 'a brown leather hood-helmet with a pointed tip and a short brim, '
                 'stitched leather patches, a cream bone toggle ornament, ragged leather flaps over the neck'),
        'boots': ("Wanderer's Leather Boots", 'a pair of tall patched brown leather boots with braided cords, ragged '
                  'leather fringe flaps, stitched patches, bone beads, dark soles')}),
    5: ('Glass Leather', {
        'armor': ('Glass Leather Armor', 'a sleeveless olive-green leather vest covered in iridescent teal and '
                  'green glass-shard plates, criss-cross brown cord lacing, a leather belt with a buckle'),
        'helm': ('Glass Leather Helmet', 'a conical wide hood of olive-green leather covered with iridescent '
                 'teal-green glass shards bound by brown cords, small hanging crystal chimes at the rim, ragged '
                 'green hood flaps'),
        'boots': ('Glass Leather Boots', 'a pair of tall olive-green leather boots with iridescent teal-green glass '
                  'shard plates, cord lacing and small crystal charms, dark soles')}),
    6: ('Coral', {
        'armor': ('Coral Leather Armor', 'a short-sleeved tunic of red-orange coral-textured leather with '
                  'overlapping coral plates, a red coral branch at the shoulder, small shells, an iridescent pearl, a '
                  'rope belt'),
        'helm': ('Coral Leather Helmet', 'a red coral-textured leather helm with a face opening, a pearl jewel on '
                 'the brow, a red coral branch, shells and green seaweed on top, pitted coral cheek plates'),
        'boots': ('Coral Leather Boots', 'a pair of red coral-textured leather boots with criss-cross rope '
                  'bindings, coral branches, shells, a hanging pearl charm, a seaweed tuft at one cuff')}),
    7: ('Crystalwoven', {
        'armor': ('Crystalwoven Leather Armor', 'a short-sleeved purple leather tunic covered with jagged '
                  'lilac-purple crystal shards, a brown leather belt'),
        'helm': ('Crystalwoven Leather Cap', 'a rounded purple leather cap like a turban, ragged lilac crystal '
                 'shards, a wrapped purple leather band, a pink-purple crystal jewel on the front'),
        'boots': ('Crystalwoven Leather Boots', 'a pair of purple leather boots covered with jagged lilac crystal '
                  'shards, criss-cross brown cord lacing, mauve leather feet, dark soles')}),
    8: ('Sandstrider', {
        'armor': ('Sandstrider Chainmail', 'a short-sleeved iron chain-mail shirt with brown leather shoulder plates, '
                  'a sun-bleached sand-yellow cloth scarf with a faded red sun pattern draped over one shoulder, a '
                  'gold sun pendant, a brown leather belt'),
        'helm': ('Sandstrider Helmet', 'an iron helmet with a nasal guard and a grey chain-mail face veil, under a '
                 'sand-yellow cloth hood with a red sun symbol and a ragged cloth mantle round the shoulders'),
        'boots': ('Sandstrider Boots', 'a pair of thick brown leather boots with iron toe caps, wrapped sand-yellow '
                  'cloth with red stripes and tassels, a small gold sun charm, dark soles')}),
    9: ('Pearlscale', {
        'armor': ('Pearlscale Leather Armor', 'a short-sleeved brown leather tunic with layers of overlapping '
                  'pearl-white iridescent scales, front lacing, a brown leather belt, pearl beads'),
        'helm': ('Pearlscale Leather Hat', 'a brown leather tricorn hat, pearl-white iridescent scales on the '
                 'brim, small shells, a ragged red ribbon hanging at the back'),
        'boots': ('Pearlscale Leather Boots', 'a pair of brown leather lace-up boots with pearl-white scale plates '
                  'on the shins, red ribbon ties, small shell charms, dark soles')}),
    10: ('Frostbound', {
        'armor': ('Frostbound Chainmail', 'a short-sleeved iron chain-mail coat with deep-blue lapis-lazuli plates '
                  'edged in gold at the shoulders and skirt, a thick white-grey fur collar and trim, brown leather '
                  'straps, a blue gem brooch'),
        'helm': ('Frostbound Helmet', 'a thick white-grey fur hat with a lapis-blue and gold brow band, a grey '
                 'chain-mail veil and leather ear flaps with tassels'),
        'boots': ('Frostbound Boots', 'a pair of boots with deep-blue gold-edged lapis plates on the shins and '
                  'feet, grey chain mail, thick white-grey fur cuffs, brown leather straps, dark soles')}),
}
WEAPON_FAMILIES = {'sword', 'sword2h', 'dagger', 'axe', 'axe2h', 'mace', 'hammer', 'flail', 'spear', 'halberd',
                   'staff', 'bow'}
# Weapon family per design where the manifest's (the icon's size class) is not the build family.
FAMILY = {'xkatana': 'sword2h', 'xnaginata': 'spear', 'x12366': 'mace', 'x12310': 'staff', 'x12345': 'staff',
          'x12308': 'staff'}
BUILDER = {
    **{d: 'auto_weapon' for d in ('xkatana', 'xscimitar', 'xflamberge', 'xnaginata', 'xglaive', 'xgreat_axe',
                                  'xflail', 'x12500', 'x12501', 'x12502', 'x12503', 'x12504', 'x12505', 'x12506',
                                  'x12528', 'x12530', 'x12310', 'x12345', 'x12308')},
    **{d: 'rock' for d in ('x12301', 'x12304', 'x12314', 'x12357', 'x12358', 'x12359', 'x12360', 'x12343',
                           'x12362', 'x12312')},
    **{d: 'outline_slab' for d in ('x12302', 'x12305', 'x12309')},
    'x12331': 'sphere', 'x12334': 'disc', 'x12400': 'book_generic', 'x12524': 'book_generic',
    'x12511': 'amulet_generic', 'x12523': 'amulet_generic',
    'x12353': 'vessel_upright', 'x12373': 'vessel_upright',
    **{d: 'custom' for d in ('x12313', 'x12315', 'x12352', 'x12363', 'x12364', 'x12365', 'x12527', 'x12346',
                             'x12347', 'x12192', 'x12366', 'x12510', 'x12522', 'x12525')},
}
# Standing items (bell, jar, chalice; the Meshy statuettes and dolls): the binding's horizontal length is the icon's
# width (length()).
UPRIGHT = {'x12353', 'x12373', 'x12525'}
# Engine models that already show the icon's object (the model stays in the engine; the binding copies its length).
REUSE = {'x12311': 'skull', 'x12350': 'statuet5'}
MESHY = {'x12349', 'x12351', 'x12367', 'x12368', 'x12369', 'x12370', 'x12371'}
DROPPED = {'xkatana', 'xscimitar', 'xflamberge', 'xnaginata', 'xglaive', 'xgreat_axe', 'xflail', 'x12500', 'x12501',
           'x12502', 'x12503', 'x12504', 'x12505', 'x12506', 'x12510', 'x12511', 'x12522', 'x12524', 'x12525',
           'x12526', 'x12527', 'x12528', 'x12530'}


def length(icon, upright=False):
    """Binding length: the icon's longest opaque side in logical pixels x 0.9 (MM9 classify.py). An upright vessel
    (bell, jar, chalice) stands as the icon shows it, so its horizontal side is the icon's width at that scale."""
    from PIL import Image
    with Image.open(icon) as image:
        box = image.getchannel('A').point(lambda alpha: 255 if alpha > 16 else 0).getbbox()
    side = box[2] - box[0] if upright else max(box[2] - box[0], box[3] - box[1])
    return round(side / 2 * 0.9, 1)


def armour_designs():
    """The contributed armour ladder's designs (armour_art.yml): body armour route relief at 1.3x the icon rule (the
    engine's armour family scale), helms and boots route meshy at the icon's width (standing items)."""
    art = yaml.safe_load(ARMOUR_ART.read_text())
    designs = {}
    for armour_set in art['sets']:
        n = armour_set['n']
        if n not in ARMOUR:
            raise SystemExit(f'armour set {n}: no description in classify.py ARMOUR')
        for slot, family, offset in ARMOUR_SLOTS:
            item = 12600 + 3 * (n - 1) + offset
            title, draw = ARMOUR[n][1][slot]
            icon = f'{ARMOUR_ICONS}/xeen_item_{item}.png'
            body = slot == 'armor'
            side = length(REPO / icon, upright=not body)
            designs[f'x{item}'] = {
                'icon': f'xeen_item_{item}', 'name': title, 'family': family,
                'route': 'relief' if body else 'meshy', 'builder': 'relief' if body else '', 'items': [item],
                'length': round(side * 1.3, 1) if body else side, 'source': 'armour_contrib', 'set': n,
                'master': f"{art['source_root']}/{armour_set['folder']}/{armour_set[slot]['icon']}",
                'icon_file': icon, 'description': f'{title}: {draw}'}
    return designs


def build_family(design, target):
    family = FAMILY.get(design, target['family'])
    if family in WEAPON_FAMILIES or family in ('ring', 'amulet', 'book'):
        return family
    return 'bottle' if BUILDER.get(design) == 'vessel_upright' else 'misc'


def main():
    manifest = yaml.safe_load((ICON_PROJECT / 'manifest.yml').read_text())
    rows = [['design', 'icon', 'family', 'name', 'items', 'route', 'builder']]
    classification = {}
    for target in manifest['targets']:
        design = 'x' + target['file'].removeprefix('xeen_item_')
        items = target.get('ids') or [target['id']]
        route = 'dropped' if design in DROPPED else 'reuse' if design in REUSE else \
            'meshy' if design in MESHY else 'blender'
        builder = REUSE.get(design) if route == 'reuse' else BUILDER.get(design, '') if route == 'blender' else ''
        if route == 'blender' and not builder:
            raise SystemExit(f'{design}: no builder')
        folder = f"items/{target['file']}"
        classification[design] = {
            'icon': target['file'], 'name': target['name'], 'family': build_family(design, target),
            'route': route, 'builder': builder, 'items': items,
            'length': length(ICON_PROJECT / folder / 'icon_a_x2.png', design in UPRIGHT | MESHY),
            'master': f'{folder}/paint_a.png', 'icon_file': f'{folder}/icon_a_x2.png',
            'description': f"{target['name']}: {' '.join(target['draw'].split())}"}
        rows.append([design, target['file'], classification[design]['family'], target['name'],
                     ' '.join(str(item) for item in items), route, builder])
    for design, entry in armour_designs().items():
        classification[design] = entry
        rows.append([design, entry['icon'], entry['family'], entry['name'], str(entry['items'][0]), entry['route'],
                     entry['builder']])
    (HERE / 'classification.json').write_text(json.dumps(classification, indent=1) + '\n')
    with (HERE / 'routes.tsv').open('w', newline='') as stream:
        csv.writer(stream, delimiter='\t', lineterminator='\n').writerows(rows)
    totals = {}
    for row in rows[1:]:
        totals[row[5]] = totals.get(row[5], 0) + 1
    print(totals, 'total', len(rows) - 1)


if __name__ == '__main__':
    main()
