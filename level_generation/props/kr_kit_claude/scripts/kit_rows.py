#!/usr/bin/env python3
"""The kit's finished wave-1 rows (lane P, sub-worker P-M) in binding.yml: each finished row leaves the generated
`wave 1 names` block (kr_structures_claude/tools/wave1_boxes.py leaves out a row written outside it) and is written in
the hand-written block below it, with its parts and clips. Run after each install.
Usage: kit_rows.py [--wave 2] <name> [<name> ...]   (adds or refreshes those rows; rows already in the block
stay; --wave 2 writes the wave-2 block below the generated `wave 2 names` block, from ROWS2)"""
import os
import re
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BINDING = os.path.join(KIT, 'binding.yml')
WAVE = '2' if sys.argv[1:2] == ['--wave'] and sys.argv[2:3] == ['2'] else '1'
START = (f'# --- wave {WAVE} finished (hand-written by P-M: scripts/kit_rows.py; models installed over their boxes) ---')
END = f'# --- end of wave {WAVE} finished ---'
GEN_START = f'# --- wave {WAVE} names'
GEN_END = f'# --- end of wave {WAVE} names ---'
M = 'worlds/kore/models/'

# name -> (comment, binding lines without the name)
ROWS = {
    'kr_canister': ('Kore\'s chest at 1.5x its model (intended view rind_v5: big lying banded cylinders): about 576 long, '
                    '372 deep and 432 tall; the lid part (clips open/close, 0.9 s about its rear seam edge) is played by '
                    'the chest event (ANIMATED_DECORATIONS.md "Chest lids")',
                    [f'model: {M}kr_canister.glb', f'parts: [{M}kr_canister_lid.glb]', 'height: 432', 'yaw: facing',
                     "row: {hint: 'Canister', radius: 192, height: 432}"]),
    'kr_seed_canister': ('the Terrace halt\'s seed canister: kr_canister\'s model and lid at the same 1.5x',
                         [f'model: {M}kr_canister.glb', f'parts: [{M}kr_canister_lid.glb]', 'height: 432',
                          'yaw: facing', "row: {hint: 'Seed canister', radius: 192, height: 432}"]),
    'kr_canister_stock': ('the frosted second paint of the canister\'s mesh, closed, at 3x (about 1,152 long, 744 deep '
                          'and 864 tall: a yeti thaws out of it in ambush R-1; no lid part)',
                          [f'model: {M}kr_canister_stock.glb', 'height: 864', 'yaw: facing',
                           "row: {hint: 'Canister', radius: 384, height: 864}"]),
    'kr_planter_urn': ('D04\'s planter urn (40 hit points, tag tied): fluted glazed stoneware with soil, 272 across and 320 tall',
                       [f'model: {M}kr_planter_urn.glb', 'height: 320', 'yaw: facing',
                        "row: {hint: 'Planter urn', radius: 128, height: 320}"]),
    'kr_planter_urn_broken': ('the broken urn at the urn\'s scale: broken off along a jagged line (219.4 of the '
                              'urn\'s 320 left), hollow, three fragments on the floor (same paint, drawn double-sided)',
                              [f'model: {M}kr_planter_urn_broken.glb', 'height: 219.4', 'yaw: facing',
                               "row: {hint: 'Broken planter urn', radius: 128, height: 220}"]),
    'kr_hanging_basket': ('D04-1\'s hung basket of white orchids on three bronze chains, 386 across (wider than the box: the '
                          'view\'s baskets are wide): origin at the basket\'s bottom, the ring 384 over it (place it 384 '
                          'under the hang point); clip `sway` (3.2 s loop, swinging 2.5 degrees about the ring), whole model',
                          [f'model: {M}kr_hanging_basket.glb', 'height: 384', 'yaw: random',
                           "row: {hint: 'Hanging basket', radius: 0, height: 384}"]),
    'kr_orchid_bank': ('D04\'s bank of white orchids to hide in (400 hit points, tag tied): 768 across (the blooms\' '
                       'spread) and 446 tall; the model is the tile bed (114.3 of it), the blooms are a part with the looping '
                       'clip `sway` (3.0 s, 1.8 degrees about the bed\'s top) that lane W\'s Pale Lady script plays',
                       [f'model: {M}kr_orchid_bank.glb', f'parts: [{M}kr_orchid_bank_bloom.glb]', 'height: 114.3',
                        'yaw: facing', "row: {hint: 'Orchid bank', radius: 0, height: 446}"]),
    'kr_dew_basin': ('a dew basin (environment.yml wells, five): 384 across and 224 tall, a bowl of clear teal water on a '
                     'fluted pedestal; the row carries the well\'s cyan light (H-114)',
                     [f'model: {M}kr_dew_basin.glb', 'height: 224', 'yaw: random',
                      "row: {hint: 'Dew basin', radius: 160, height: 224, light: {radius: 384, color: [120, 225, 255]}}"]),
    'kr_handcar': ('a halt\'s handcar (environment.yml handcar, the click): a cart deck on four wheels with a bronze '
                   'rail fence and a pump lever, about 744 long, 360 wide and 320 tall at the lever\'s ball; solid by '
                   'its model (a cylinder fits a long cart poorly)',
                   [f'model: {M}kr_handcar.glb', 'height: 320', 'yaw: facing', 'collision: model',
                    "row: {hint: 'Handcar', radius: 0, height: 320}"]),
    'kr_index_console': ('D02\'s index console and manifest desk: 768 long, 384 deep, 352 tall, three framed panels '
                         'glowing pale cyan (emissive) on its top sloping to the reader (front); solid by its model',
                         [f'model: {M}kr_index_console.glb', 'height: 352', 'yaw: facing', 'collision: model',
                          "row: {hint: 'Index console', radius: 0, height: 352}"]),
}


# Wave 2 (stint 4): filled as each row is installed.
ROWS2 = {
    'kr_comb_chest': ('D05\'s chest (lane D\'s request): kr_canister\'s mesh and lid with a wax-and-comb second paint '
                      '(golden comb crust and honey runs, cyan foot lamps), bound at 1.5x like kr_canister: about 580 '
                      'long, 375 deep and 432 tall; the lid part (clips open/close, 0.9 s about its rear seam edge) is '
                      'played by the chest event',
                      [f'model: {M}kr_comb_chest.glb', f'parts: [{M}kr_comb_chest_lid.glb]', 'height: 432',
                       'yaw: facing', "row: {hint: 'Comb chest', radius: 192, height: 432}"]),
    'kr_honey_tap': ('a honey tap (environment.yml wells; D05\'s Wax works on its south wall, Firstleaf at the foot of '
                     'each Apiary spire): a dripping beeswax comb pillar with a brass tap over a ceramic basin of glowing '
                     'honey, on one mossy plinth: 309 wide, 323 deep and 448 tall; its back is flat and stands 162 '
                     'behind the origin (place the origin 162 out from a wall, facing out); the honey glows by emission '
                     'and the row carries the well\'s light (H-114)',
                     [f'model: {M}kr_honey_tap.glb', 'height: 448', 'yaw: facing',
                      "row: {hint: 'Honey tap', radius: 160, height: 448, light: {radius: 384, color: [255, 196, 96]}}"]),
    'kr_sap_tap': ('a sap tap (environment.yml wells; D06\'s Root gallery and Sap cistern, Firstleaf beside '
                   'Heartwood\'s door): a riveted verdigris flange on the wall, a curved spout with a cross handle, a '
                   'bone-white bowl of glowing amber sap on the floor and a glowing stream (intended view d06_v3): '
                   '248 wide, 262 deep and 416 tall; its back is flat and stands 131 behind the origin (place the '
                   'origin 131 out from a wall or the trunk, facing out); the row carries the well\'s light',
                   [f'model: {M}kr_sap_tap.glb', 'height: 416', 'yaw: facing',
                    "row: {hint: 'Sap tap', radius: 128, height: 416, light: {radius: 384, color: [240, 172, 72]}}"]),
    'kr_smoker': ('D05\'s hive smoker (environment.yml smokers, three on the dance floor; intended view d05_v3): a squat '
                  'verdigris-copper furnace with arched feet, a perforated drum, loop handles and a grate of embers '
                  'glowing by emission (no light): 460 across the handles, 410 deep and 384 tall (the view\'s smokers '
                  'are wider than tall; the box was 256 x 256 x 512)',
                  [f'model: {M}kr_smoker.glb', 'height: 384', 'yaw: random',
                   "row: {hint: 'Smoker', radius: 192, height: 384}"]),
    'kr_wax_vat': ('a wax vat of D05\'s Wax works (lane D\'s request): a squat ceramic vat with a honeycomb relief, '
                   'bronze bands and rim, molten wax glowing by emission 24 under the rim: 584 across and 288 tall '
                   '(the box was 640 x 640 x 512; lane D\'s stand-ins 384 x 224)',
                   [f'model: {M}kr_wax_vat.glb', 'height: 288', 'yaw: random',
                    "row: {hint: 'Wax vat', radius: 288, height: 288}"]),
    'kr_coolant_coupling': ('D03\'s coolant coupling (Fin crown, four near the corners, 600 hit points, tag tied; '
                            'intended view d03_v4): a squat verdigris flanged cylinder with a glowing cyan sight-glass '
                            'band on saddles and a plinth, an elbow at each end into a floor flange, a valve wheel on top: '
                            '801 long (its axis along the model\'s x), 310 deep and 420 tall (the view\'s couplings are '
                            'squat; the box was 768 x 768 x 1,024); the radius covers the body, the elbow legs stand '
                            'out to 400',
                            [f'model: {M}kr_coolant_coupling.glb', 'height: 420', 'yaw: facing',
                             "row: {hint: 'Coolant coupling', radius: 256, height: 420}"]),
    'kr_valve_cover': ('D03\'s coolant valve cover (room 2, two at the channels, 80 hit points, tag tied): a pale alloy '
                       'housing on a plinth with a domed hatch, a verdigris valve wheel and a glowing cyan sight glass: '
                       '384 wide, 176 deep and 384 tall; its back is flat and stands 88 behind the origin (place the '
                       'origin 88 out from the wall, facing out)',
                       [f'model: {M}kr_valve_cover.glb', 'height: 384', 'yaw: facing',
                        "row: {hint: 'Coolant valve cover', radius: 88, height: 384}"]),
    'kr_cable_anchor': ('D06\'s cable anchor (the crown, four, 500 hit points, tag tied; intended view d06_v5): a '
                        'verdigris bell-shaped bollard with side fins, a cyan lamp glowing by emission and a shackle, '
                        '328 x 320 and 477 tall to the shackle, its braided rope cable rising straight up from the '
                        'origin to 2,528 (lane D\'s built cable stopped there too: the model replaces both the anchor '
                        'block and the cable platform, and hiding the broken anchor hides its cable); the row is the '
                        'block only, so nothing collides with the cable',
                        [f'model: {M}kr_cable_anchor.glb', 'height: 2528', 'yaw: facing',
                         "row: {hint: 'Cable anchor', radius: 160, height: 480}"]),
}


def entry_text(name):
    comment, lines = ROWS[name]
    return '\n'.join([f'- name: {name}          # {comment}'] + [f'  {line}' for line in lines])


def remove_generated(text, name):
    a, b = text.find(GEN_START), text.find(GEN_END)
    if a < 0:
        return text
    block = text[a:b]
    pattern = re.compile(rf'^- name: {re.escape(name)}\b.*?(?=^- name: |\Z)', re.S | re.M)
    block = pattern.sub('', block)
    return text[:a] + block + text[b:]


def main(names):
    text = open(BINDING).read()
    a, b = text.find(START), text.find(END)
    kept = []
    if a >= 0:
        for m in re.finditer(r'^- name: (\S+)', text[a:b], re.M):
            kept.append(m.group(1))
        text = text[:a] + text[b + len(END) + 1:]
    want = [n for n in kept if n in ROWS] + [n for n in names if n not in kept]
    for n in want:
        text = remove_generated(text, n)
    block = START + '\n' + '\n'.join(entry_text(n) for n in want) + '\n' + END + '\n'
    g = text.find(GEN_END)
    i = text.index('\n', g) + 1 if g >= 0 else text.index('\nindoor_decorations') + 1
    text = text[:i] + block + text[i:]
    tmp = BINDING + '.tmp'
    open(tmp, 'w').write(text)
    os.replace(tmp, BINDING)
    import yaml
    rows = yaml.safe_load(open(BINDING))['decorations']
    names_all = [r['name'] for r in rows]
    dup = {n for n in names_all if names_all.count(n) > 1}
    assert not dup, f'duplicate rows {dup}'
    print('KIT_ROWS', want, 'rows in binding.yml', len(rows))


if __name__ == '__main__':
    if WAVE == '2':
        ROWS = ROWS2
        main(sys.argv[3:])
    else:
        main(sys.argv[1:])
