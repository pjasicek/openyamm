"""Writes designs.json, the per-design record the pipeline scripts read (MM9's format, items_mm9_claude, by way of
Hesper's lane GI), for Kore's wave-1 and wave-2 item icons (P_INVENTORY.md section 6; baseline/systems/items.yml).

One design per icon (the engine binds ground models by icon). Routes:
- `procedural`: geometry built in Blender by scripts/build_kr_items.py (work/procedural/<icon>.glb), then the GI
  route's Codex paint + material mask over grey guides, registration and the mask-driven PBR bake. Seeds, type seeds,
  the hatch seal, the graft, the petal blade, the four gardener arms and the girdle: simple regular geometry (the
  playbook's Blender-builder row), no Meshy credits, each seed its own shape (the icons differ: acorn, winged key,
  pearl, pit, grain, coil, clover).
- `meshy`: Meshy Smart Topology untextured (5 credits) from the icon's master (lane T's art/ui/finished/<icon>_
  master.png), or a Codex three-quarter master first (`master: codex`, items whose master is a straight front view
  and that stand on the ground), then the same paint and bake. The monocle and six livery pieces.
- `relief`: icon relief from the master (nearly flat items painted face-on: the herb, the jerkin, the shield), the
  master as base colour (scripts/relief_kr.py).

Binding length: a weapon or armour piece takes its like-item's engine binding length (the item it stands in for in
the hand and on the paper doll); small things (seeds, type seeds, the graft, the herb, the monocle) MM9's icon rule,
the icon's longest opaque side in logical pixels x 0.9.
Usage: python3 -I scripts/designs.py"""
import json
import re
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
KORE = REPO / 'level_generation/projects/web_world2/kore'
FINISHED = KORE / 'art/ui/finished'
ICONS = KORE / 'art/ui/install/icons_x2'

# family: (mask classes, unseen material, triangle budget)
FAMILIES = {
    'seed': (['horn', 'metal', 'gem'], 'horn', 2600),
    'typeseed': (['horn', 'metal', 'gem'], 'metal', 2000),
    'amulet': (['horn', 'metal', 'gem'], 'metal', 2200),
    'graft': (['metal', 'gem', 'horn'], 'metal', 1800),
    'weapon': (['metal', 'horn', 'leather', 'gem'], 'horn', 2400),
    'helm': (['metal', 'horn', 'leather', 'gem'], 'horn', 2600),
    'armor': (['horn', 'metal', 'leather', 'gem'], 'horn', 3000),
    'cloak': (['cloth', 'metal', 'gem'], 'cloth', 2400),
    'gauntlets': (['horn', 'metal', 'leather', 'gem'], 'horn', 2400),
    'boots': (['horn', 'metal', 'leather'], 'horn', 3000),
    'belt': (['horn', 'metal', 'gem', 'cloth'], 'horn', 1600),
    'relief': ([], 'horn', 0),
}
MATERIALS = ('Kore\'s living-garden materials: matte bone-ivory (a non-metal solid like bone) and worn gold-brass '
             'filigree with small turquoise studs, green moss in the crevices, pale green leaves and pink-cream petals; '
             'bark and wood are matte non-metal solids too')
# icon: (family, route, length rule ('icon' | like length | a number), rest, identity, extra fields)
WAVE1 = {
    'kr_seed_ironwood': ('seed', 'procedural', 'icon', None,
                         'Ironwood Nut: a large glossy red-brown nut shaped like an acorn, lying on its side, its '
                         'cap of overlapping brown bark scales at one end with a short woody stem, held by an '
                         'ivory-gold filigree band with tiny leaves and small turquoise studs', {}),
    'kr_seed_skyseed': ('seed', 'procedural', 'icon', None,
                        'Skyseed: a blue egg-shaped seed lying on its side with two long translucent pale '
                        'blue-white wings like a maple key fanning from one end, an ivory-gold leafy filigree collar '
                        'at the wing root and a smaller one at the tip, small turquoise studs', {}),
    'kr_seed_pearl': ('seed', 'procedural', 'icon', None,
                      'Pearl Seed: a smooth pearly ivory-white ovoid seed lying on its side with faint pale veins, '
                      'wrapped by a thin ivory-gold filigree band with small green leaves and turquoise studs', {}),
    'kr_seed_stonefruit': ('seed', 'procedural', 'icon', None,
                           'Stonefruit Pit: a big wrinkled dark plum-purple fruit stone with deep winding furrows, '
                           'lying on its side, held by an ivory-gold filigree band with little leaves and turquoise '
                           'studs', {}),
    'kr_seed_aimgrain': ('seed', 'procedural', 'icon', None,
                         'Aim-grain: a pointed almond-shaped grain of golden amber with a finely faceted glossy '
                         'surface, lying on its side, an ivory-gold filigree band round its blunt end with turquoise '
                         'studs', {}),
    'kr_seed_quickpod': ('seed', 'procedural', 'icon', None,
                         'Quickpod: a green seed pod coiled like a snail shell, its spiral ridges striped light and '
                         'dark green, wrapped in ivory-gold filigree bands with leaves and turquoise studs', {}),
    'kr_seed_clover': ('seed', 'procedural', 'icon', None,
                       'Clover Seed: a pale silver-grey seed of four rounded lobes like a four-leaf clover, lying '
                       'flat, ivory-gold filigree bands in the grooves between the lobes meeting at a turquoise stud '
                       'in the middle, small green leaves', {}),
    'kr_typeseed_mantis': ('relief', 'relief', 'icon', None,
                           'Mantis Type Seed: a flat oval pale crystalline seed like a cut gem, lying face up in an '
                           'ivory-gold oval clasp ring with turquoise studs and a small brass nameplate on its front '
                           'edge engraved "Mantis candida"', {'template': 'amulet_flat'}),
    'kr_typeseed_queen': ('typeseed', 'procedural', 'icon', None,
                          'Queen Type Seed: a waxed pale-golden almond seed lying on its side in a wide brass clasp '
                          'band with a nameplate stamped "Apis regalis", turquoise studs, two small pink petals',
                          {}),
    'kr_typeseed_hydra': ('typeseed', 'procedural', 'icon', None,
                          'Hydra Type Seed: a pale ivory bulb-shaped seed with seven ridges, lying on its side, its '
                          'base in a wide brass clasp band with a nameplate stamped "Hydra pavonina", turquoise studs',
                          {}),
    'kr_typeseed_phoenix': ('typeseed', 'procedural', 'icon', None,
                            'Phoenix Type Seed: a warm flame-orange seed and a smaller pale seed side by side in a '
                            'brass clasp with a burnt brass plate, pink-cream petals and green leaves round them',
                            {}),
    'kr_typeseed_bull': ('typeseed', 'procedural', 'icon', None,
                         'Bull Type Seed: a pointed pale seed like a big brass rivet, lying on its side, its base in '
                         'a brass cuff with a plate stamped "Taurus aeneus" and a bull\'s head, turquoise studs', {}),
    'kr_relic_hatch_seal': ('relief', 'relief', 35.6, None,
                            'Hatch Seal: an eight-pointed star amulet lying face up: four long and four short '
                            'ivory-enamel blade petals edged in gold radiating from a gold rim round a large oval '
                            'violet gem, small turquoise studs between the petals', {'template': 'amulet_flat'}),
    'kr_relic_monocle': ('helm', 'meshy', 52.0, 'pca',
                         'Archivist\'s Monocle: a curved headband of ivory-gold metal strips with small turquoise '
                         'studs and a little cluster of pink-cream petals, and on one side a round lens of clear '
                         'glass in a thick gold ring with a small hanging petal charm; it lies on its side', {}),
    'kr_relic_petal': ('weapon', 'procedural', 'like', None,
                       'Pale Lady\'s Petal: a forearm blade like a long white orchid petal, lying flat on its side: a '
                       'broad curved blade of pearly white with faint pink veins and layered petal ridges, sweeping '
                       'up into a hooked point, a row of fine sharp teeth along its inner curve, a white grip wrapped '
                       'in overlapping petal layers with one narrow gold ring, a rounded bud pommel',
                       {'builder': 'arms', 'haft_from': 0.56}),
    'kr_graft_mycelial_net': ('relief', 'relief', 'icon', None,
                              'Mycelial Net: a flat oval plate of clear blue-white glass lying face up, inside it '
                              'a glowing net of fine white branching fungal threads, in an ivory-gold oval frame '
                              'with turquoise studs and tiny pale mushrooms on its rim', {'template': 'amulet_flat'}),
    'kr_arm_shear_blade': ('weapon', 'procedural', 'like', None,
                           'Verdigris Shear Blade: a long curved shear blade like a crescent hook of verdigris-green '
                           'and ivory enamel with a gold rim and a leafy engraving, a smaller hook below it, on a pale '
                           'ivory haft with gold collars and turquoise studs, a grip wound in brown leather, a bud '
                           'pommel; it lies flat on the ground', {'builder': 'arms'}),
    'kr_arm_pole_pruner': ('weapon', 'procedural', 'like', None,
                           'Pole-pruner Glaive: a long slender ivory haft with gold rings and turquoise studs, at its '
                           'head a tall thin spike, a saw-toothed crescent blade with a cream flower engraving on one '
                           'side and a curved hook blade on the other, a brown leather grip, a bud butt cap; it lies '
                           'flat on the ground', {'builder': 'arms'}),
    'kr_arm_plough_share': ('weapon', 'procedural', 'like', None,
                            'Plough-share Axe: a pale ivory haft with gold collars and turquoise studs, at its head a '
                            'broad ploughshare axe blade of ivory enamel with verdigris patches and a gold rim, a '
                            'curved back spike and a pointed top spike, a round leaf medallion, a brown leather grip, '
                            'a bud butt cap; it lies flat on the ground', {'builder': 'arms'}),
    'kr_arm_dew_lance': ('weapon', 'meshy', 'like', 'pca_front',
                         'Dew Lance: a stout lance-like sprayer of ivory enamel and gold fittings: a long body with a '
                         'clear glass tank of water and bubbles, a curved clear glass pipe looping beside it, pink and '
                         'green leaf scales wrapped round the body, a short side handle and a bark-brown grip at the '
                         'bottom that bends to one side', {}),
    'kr_livery_husk_helm': ('helm', 'meshy', 'like', None,
                            'Seed-husk Helm: a round helm of ivory-gold enamel plates like a seed husk with a pointed '
                            'bud finial on top, a bark-brown faceplate with a narrow visor slit, wings of pink and '
                            'green leaves on both sides, turquoise studs, moss on the rim; it stands upright',
                            {'master': 'codex'}),
    'kr_livery_petal_cloak': ('cloak', 'meshy', 'like', 'pca',
                              'Petal Cloak: a folded cloak of overlapping pink-red and cream rose petals with green '
                              'leaf edges, an ivory-gold collar with a turquoise clasp stud, lying folded on the '
                              'ground', {}),
    'kr_livery_gauntlets': ('gauntlets', 'meshy', 'like', 'pca_front',
                            'Pruner\'s Gauntlets: a gauntlet of overlapping bark-brown scales on the back of the '
                            'hand and fingers, ivory-gold knuckle plates and cuff bands with turquoise studs, a few '
                            'green leaves at the cuff; it lies flat, palm down', {'master': 'codex'}),
    'kr_livery_boots': ('boots', 'meshy', 'like', None,
                        'Wax-sealed Boots: a pair of tall boots, ivory-white enamel plates over bark-brown scaled '
                        'shins, a thick cream wax collar dripping at the top, gold ankle medallions, dark ridged '
                        'soles; they stand upright side by side', {'master': 'codex'}),
    'kr_livery_bark_cuirass': ('armor', 'meshy', 'like', 'pca_front',
                               'Bark Cuirass: a breastplate cuirass of overlapping bark-brown leaf scales with '
                               'ivory-gold plate rims, rounded pauldrons and tassets, turquoise studs, green moss; it '
                               'lies on its back', {}),
    'kr_livery_sapwood_mail': ('armor', 'meshy', 'like', 'pca_front',
                               'Sapwood Mail: a short-sleeved coat of woven pale sapwood strips crossing each other, '
                               'an ivory-gold collar and belt with a round leaf medallion and turquoise studs; it '
                               'lies flat, face up', {}),
    'kr_livery_petal_jerkin': ('relief', 'relief', 'like', None,
                               'Petal Jerkin: a jerkin of overlapping pink-red and cream petals with ivory-gold '
                               'shoulder plates and belt', {'template': 'armour'}),
    'kr_livery_mirror_shield': ('relief', 'relief', 'like', None,
                                'Mirror-plate Shield: a heater shield, its face a mirror showing a glasshouse, a '
                                'gold lattice top and gold rim', {'template': 'shields'}),
    'kr_herb_sunhip': ('relief', 'relief', 'icon', None,
                       'Sunhip: a rose-hip sprig with a pink flower, leaves and one red hip', {'template': 'herb'}),
    'kr_livery_vine_girdle': ('belt', 'procedural', 56.7, None,
                              'Vine Girdle: a belt of ivory-gold metal bands laid in a loop, a woven band of '
                              'green vine and pink leaves between its rails, a star-shaped gold buckle plate with '
                              'turquoise studs and a small cream flower at the front', {}),
}
# Wave 2's own models (P_INVENTORY.md section 6; work/WAVE2_STATE.md), from lane T's first-version icons.
WAVE2 = {
    'kr_herb_dewbell': ('relief', 'relief', 'icon', None,
                        'Dewbell: a curved green stem with pale blue-violet bell flowers hanging from it, green '
                        'leaves, small buds at its tip and a water drop at a bell\'s rim',
                        {'template': 'herb_thin', 'relief_scale': 5.0}),
    'kr_graft_pollinators_eye': ('relief', 'relief', 'icon', None,
                                 'Pollinator\'s Eye: a large oval faceted amber-orange gem with glowing branching '
                                 'veins and pale flowers inside, in an ivory-gold frame with turquoise studs, green '
                                 'and pink leaves and a bud on its rim; it lies face up',
                                 {'template': 'amulet_flat', 'relief_scale': 3.0}),
    'kr_relic_heartwood_staff': ('weapon', 'procedural', 'like', None,
                                 'Heartwood Staff: a long slender staff of pale ivory-gold wood with a brown vine '
                                 'spiralling up the haft, green moss and small leaves, at its head a carved ivory '
                                 'mask-like finial with two round dark green glass eyes and a pink bud on top, '
                                 'flanked by branching brown twigs with green leaves and small cream flowers, a '
                                 'pointed gold butt cap; it lies flat on the ground',
                                 # Codex could not trace its twigs (iou 0.90): the top view is the master itself
                                 # (register_views.py), one matte material (wood, bark, leaves, carved ivory).
                                 {'builder': 'arms', 'paint_from_master': True, 'surface_material': 'horn'}),
    'kr_relic_rimefin': ('cloak', 'meshy', 'like', 'pca',
                         'Rimefin Mantle: a folded mantle of layered pale ivory fin plates veined like leaves, white '
                         'frost crystals along its upper folds, a deep rose-red lining and pink leaf edges showing '
                         'in the folds, ivory-gold filigree bands with turquoise studs, green moss, a small cluster '
                         'of seed pods hanging from a clasp; it lies folded on the ground', {}),
    'kr_relic_jelly_crown': ('helm', 'meshy', 'like', None,
                             'Royal Jelly Crown: a round crown whose dome is a honeycomb of pale golden wax cells '
                             'with a bud finial on top, ringed by tall curved ivory horn spikes with turquoise studs '
                             'and moss, an ivory-gold band below with three oval amber cabochons holding leaf '
                             'shapes, pink petals, cream flowers and green leaves, a row of turquoise studs; it '
                             'stands upright', {'master': 'codex'}),
}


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
    items = yaml.safe_load((KORE / 'baseline/systems/items.yml').read_text())['items']
    by_icon = {row['icon']: row for row in items.values() if isinstance(row, dict) and 'icon' in row}
    lengths, icons = engine_lengths(), engine_icons()
    designs = {}
    for icon, (family, route, rule, rest, identity, extra) in {**WAVE1, **WAVE2}.items():
        row = by_icon[icon]
        if rule == 'icon':
            length = round(opaque_side(ICONS / f'{icon}.png') / 2 * 0.9, 1)
        elif rule == 'like':
            length = lengths[icons[int(row['like'])]]
        else:
            length = float(rule)
        classes, unseen, tris = FAMILIES[family]
        design = {'title': row['name'], 'family': family, 'route': route, 'items': [row['id']], 'icon': icon,
                  'icon_path': str(ICONS / f'{icon}.png'), 'painting': str(FINISHED / f'{icon}_master.png'),
                  'identity': identity, 'materials': f'{identity}. {MATERIALS}', 'material_classes': classes,
                  'unseen_material': unseen, 'tris': tris, 'normal': 1.0, 'length': length, 'master': 'painting'}
        if route == 'procedural':
            design['geometry'] = 'procedural'
        if rest:
            design['rest'] = rest
        design.update(extra)
        designs[icon] = design
    overrides_path = HERE / 'design_overrides.yml'
    overrides = (yaml.safe_load(overrides_path.read_text()) or {}) if overrides_path.exists() else {}
    for key, values in overrides.items():
        if key in designs:
            designs[key].update(values)
            for field in [f for f, v in values.items() if v is None]:
                del designs[key][field]
    (HERE / 'designs.json').write_text(json.dumps(designs, indent=1) + '\n')
    print(len(designs), 'designs:', {r: sum(1 for d in designs.values() if d['route'] == r)
                                     for r in ('procedural', 'meshy', 'relief')})


if __name__ == '__main__':
    main()
