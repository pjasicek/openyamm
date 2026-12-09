"""Wave 1's names and sizes (lane P, P.md section 5 "Names and sizes first"; P_INVENTORY.md, every row marked 1).

One table for the three projects: each decoration row gets a true-size box GLB (`tools/wave1_boxes.py`: origin at
the bottom centre, front toward glTF +Z, a dark plate on the front so its facing shows) and its binding row in its
project's binding.yml (the block between the `wave 1 names` markers), so lane W can number it and lanes O and D can
place it before the model exists. A finished model replaces its box under the same name, without a map rebuild.
Structures (route S, read by Map Studio through the hook) are in STRUCTURES: box GLBs in out/ and registry rows in
kore_structures.py.

Sizes are map units (the party 192 tall, a cell 512): width (x) x depth (y, the front at -y) x height (z). `z0` is
the box's foot over the origin (a hung thing's origin is its bottom; its top is the hang point). Sources: the
inventory, breakables.yml, dungeons.yml, environment.yml and outdoor.yml (quoted in each `note`); where the baseline
gives no size, lane P's proposal (`proposed`), which lanes O and D may ask to change while the row is a box.
"""

# name, project, (w, d, h), shape, row (hint, radius, light), collision, note
# shape: box | cyl (a 12-sided prism) | dome (a cylinder standing for a dome) | ring (a box standing for a ring)
# light: (radius, (r, g, b)) or None. Rule 15: only beacon lamps, signal lamps, wells and the door lamp carry one.
CYAN = (120, 225, 255)
DECORATIONS = [
    # --- The Rind (lane D, kr_rind.blv): set pieces, route B
    ('kr_gate_ring', 'structures', (1920, 596, 1360), 'ring', ('The Web\'s gate ring', 0, (640, (90, 140, 200))),
     'model', 'R00 room 1, on the Dock\'s pad: a ring 1,280 across on two stepped feet, its inner face a band of light; '
     'the opening along the model\'s Y: front toward the arrival (+x, gen.py facing 270)'),
    ('kr_antenna_mast', 'structures', (256, 256, 3072), 'cyl', ('Antenna mast', 96, None), 'radius',
     'R00 room 6: 24 masts 1,536 to 3,072 tall (rows _m 2,304 and _s 1,536 below)'),
    ('kr_antenna_mast_m', 'structures', (192, 192, 2304), 'cyl', ('Antenna mast', 72, None), 'radius',
     'the mast at 0.75'),
    ('kr_antenna_mast_s', 'structures', (128, 128, 1536), 'cyl', ('Antenna mast', 48, None), 'radius',
     'the mast at 0.5'),
    ('kr_antenna_dish', 'structures', (4096, 4096, 2304), 'dome', ('The great dish', 0, None), 'model',
     'R00 room 6: the dish 4,096 across over the Lock\'s hatch (height proposed: the bowl on its yoke)'),
    ('kr_radiator_fin', 'structures', (2560, 384, 5120), 'box', ('Radiator fin', 0, None), 'model',
     'R00 room 8: fins 5,120 tall glowing along their edges; the middle one frames D03\'s door at its foot (base '
     '2,560 long and 384 thick after painting r03)'),
    ('kr_radiator_fin_door', 'structures', (2566, 409, 5120), 'box', ('Radiator fin', 0, None), 'model',
     'R00 room 8: the middle fin, a round-headed tunnel 896 wide and 1,024 tall through its foot at x 0 to D03\'s '
     'door (lane D\'s wall face behind it); back face on the wall: front toward the room (gen.py facing 180)'),
    ('kr_spill_arch', 'structures', (1574, 932, 2673), 'box', ('The frozen river', 0, None), 'none',
     'R00 room 9: the frozen river, a wave of translucent ice across the 1,024-wide Spill canyon, a tunnel 1,024 '
     'wide and 1,280 tall through it at the canyon floor, its feet in the canyon walls; no collision'),
    ('kr_ice_shelf', 'structures', (768, 384, 264), 'box', ('Ice shelf', 0, None), 'model',
     'R00: ice shelf over a leak (8, 150 hit points, tag tied); hung from the ridge: origin at its bottom'),
    ('kr_icicle', 'structures', (96, 96, 320), 'cyl', ('Icicle', 0, None), 'none',
     'R00 and D01: icicle (40 hit points, tag hung), hung at 640: origin at its tip, place it 320 under the hang '
     'point'),
    ('kr_ice_blister', 'structures', (768, 768, 320), 'dome', ('Ice blister', 0, None), 'model',
     'R00 room 6: a dome of clear ice 768 across and 320 high with a Rime Walker inside (100 hit points)'),
    ('kr_ice_case', 'structures', (768, 576, 522), 'box', ('Ice-cased canister', 0, None), 'model',
     'R00 room 7: the ice round loot canisters 6 and 7 (150 hit points), at 1.5x to case kr_canister at its 1.5x '
     '(rind_v5\'s lying canisters)'),
    ('kr_pressure_tank', 'structures', (256, 256, 256), 'cyl', ('Pressure tank', 112, None), 'radius',
     'D01 (lane D\'s request, 2026-12-05): a low domed frosted tank 256 across and 256 tall, a cyan gauge; four as cover'),
    ('kr_ice_spike', 'structures', (192, 192, 768), 'cyl', ('Ice spike', 0, None), 'none',
     'D01\'s Pressure hall (lane D\'s request): a great clear spike hung from the rail, 768 long: origin at its tip, '
     'place it 768 under the hang point, tips at 960 (kr_icicle is the small one)'),
    ('kr_typebed_plate', 'structures', (160, 32, 160), 'box', ('Type bed', 0, None), 'none',
     'cradles.md 5: the type bed\'s brass plate on its post, for beds whose type tree is not planted'),
    # --- The monorail (lane O, both decks)
    ('kr_rail_pylon', 'structures', (208, 208, 768), 'cyl', ('Monorail pylon', 56, None), 'radius',
     'outdoor.yml monorail: a slender cream pylon 768 tall every two cells (first_v2), collides as a cylinder (radius 56)'),
    ('kr_rail_beam', 'structures', (1024, 80, 64), 'box', ('Monorail', 0, None), 'none',
     'outdoor.yml monorail: the beam, 1,024 long, out of reach on the pylons (place its foot 768 up)'),
    # --- The Firstleaf miniatures (ENGINE_WORK.md W-3, P_INVENTORY.md 5; boxes until lane O's whole-deck land)
    ('kr_mini_first_0135', 'structures', (9193, 9193, 1210), 'box', ('', 0, None), 'none',
     'the Great Skylight (kr_rind.blv): Firstleaf at 0.135, 68,096 across (box height: the First Tree\'s crown top)'),
    ('kr_mini_first_45', 'structures', (15132, 15132, 1991), 'box', ('', 0, None), 'none',
     'D01\'s window: Firstleaf at 1:4.5'),
    ('kr_mini_first_45_crown', 'structures', (15132, 15132, 1138), 'box', ('', 0, None), 'none',
     'D06\'s crown: 1:4.5 without the First Tree\'s blocks (box height: the walls\' top)'),
    # --- Meshy props (route M, kr_kit_claude)
    ('kr_handcar', 'kit', (768, 384, 320), 'box', ('Handcar', 160, None), 'radius',
     'environment.yml handcar: one at each halt, the click (proposed size: a two-seat cart on the rail)'),
    ('kr_signal_lamp', 'structures', (111, 111, 640), 'cyl', ('Signal lamp', 48, (640, CYAN)), 'radius',
     'a halt\'s signal lamp (p03, p05); a lamp carries a light (H-114)'),
    ('kr_beacon_lamp', 'structures', (237, 237, 768), 'cyl', ('Beacon lamp', 96, None), 'radius',
     'environment.yml beacons: unlit until the party first reaches its deck (Firstleaf beside the lift door, '
     'Lastleaf beside the Lock halt)'),
    ('kr_beacon_lamp_lit', 'structures', (237, 237, 768), 'cyl', ('Beacon lamp', 96, (1024, (255, 214, 140))), 'radius',
     'the lit row of the same mesh (SetSprite literal)'),
    ('kr_canister', 'kit', (384, 256, 288), 'box', ('Canister', 128, None), 'radius',
     'environment.yml canister: Kore\'s chest, lid part with clips open/close (proposed size)'),
    ('kr_canister_stock', 'kit', (384, 256, 288), 'box', ('Canister', 128, None), 'radius',
     'the frosted second paint: the six Drift canisters that hold stock'),
    ('kr_seed_canister', 'kit', (384, 256, 288), 'box', ('Seed canister', 128, None), 'radius',
     'the Terrace halt\'s seed canister (lane O\'s SITE_MODELS name): kr_canister\'s model'),
    ('kr_dew_basin', 'kit', (384, 384, 224), 'cyl', ('Dew basin', 160, (384, CYAN)), 'radius',
     'environment.yml wells: dew basin (five); a well carries a light (H-114)'),
    ('kr_scan_emitter', 'structures', (224, 192, 188), 'box', ('Scan-bar emitter', 0, None), 'none',
     'D01: scan-bar emitter (60 hit points, tag tied): a squat dome on the floor, its back flat on the wall, the lens 112 up '
     '(the scan bar\'s source)'),
    ('kr_specimen_tube', 'structures', (320, 320, 768), 'cyl', ('Specimen tube', 128, None), 'radius',
     'D02: twelve tubes on plinths 640 apart (40 hit points, tag pane), glass translucent'),
    ('kr_specimen_tube_broken', 'structures', (320, 320, 768), 'cyl', ('Broken specimen tube', 128, None), 'radius',
     'the broken row (SetSprite when the first breaks)'),
    ('kr_index_lamp', 'structures', (192, 108, 256), 'box', ('Index lamp', 0, None), 'none',
     'D02: one on each of the four drawer banks (400 hit points, tag tied): its back on the bank'),
    ('kr_index_console', 'kit', (768, 384, 352), 'box', ('Index console', 192, None), 'radius',
     'D02: the console and manifest desk (proposed size)'),
    ('kr_orchid_bank', 'kit', (768, 768, 512), 'dome', ('Orchid bank', 0, None), 'none',
     'D04: four banks of white orchids 768 across to hide in (400 hit points, tag tied, a sway clip)'),
    ('kr_planter_urn', 'kit', (256, 256, 320), 'cyl', ('Planter urn', 112, None), 'radius',
     'D04: planter urn (40 hit points, tag tied)'),
    ('kr_planter_urn_broken', 'kit', (256, 256, 320), 'cyl', ('Broken planter urn', 112, None), 'radius',
     'the broken row'),
    ('kr_hanging_basket', 'kit', (256, 256, 384), 'cyl', ('Hanging basket', 0, None), 'none',
     'D04-1: hung baskets: origin at the basket\'s bottom, place it 384 under the hang point'),
    ('kr_spray_valve', 'structures', (192, 126, 138), 'box', ('Spray valve', 0, None), 'none',
     'D04: spray pipe valve (80 hit points, tag tied; also D07\'s sprinkler valve)'),
    ('kr_door_lamp', 'kit', (96, 64, 160), 'box', ('Door lamp', 0, (512, CYAN)), 'none',
     'lane W, revision 4: small wall lamp with a cyan lens and its own light, beside doors (the Rind\'s three '
     'hatches in wave 1): its back on the wall, origin at its bottom'),
]

# Structures (route S), read by Map Studio through the hook: box GLBs in out/ and kore_structures.py rows.
# name, (w, d, h), title, raise, note
STRUCTURES = [
    ('kr_halt', (1536, 1024, 768), 'A monorail halt', -64,
     'outdoor.yml monorail: a platform 1,536 by 1,024 at ground level with its canopy (shade from the Regard); the '
     'signal lamp and handcar are decorations'),
    ('kr_glasshouse_s', (1536, 3072, 1536), 'A glasshouse', -64,
     'Nursery Rows: two small glasshouses 3,072 by 1,536; iron frame and a pane mesh (height proposed)'),
    ('kr_glasshouse_l', (3072, 6144, 2560), 'The Glasshouse', -64,
     'D04\'s glasshouse with its door mesh, facing -y (size proposed: twice the small one)'),
    ('kr_glasshouse_pane', (472, 24, 472), 'A glasshouse pane', 0,
     'one breakable pane (30 hit points), 18 placed on the two small houses'),
    ('kr_ice_block', (640, 640, 512), 'An ice block', -32,
     'the ice round the Fall\'s canister (150 hit points)'),
    ('kr_lift_door_frame', (1536, 448, 1408), 'The lift door', -64,
     'the Arrival Terrace\'s lift door frame in the hull wall (proposed: a door 768 wide and 1,280 tall)'),
]

# Rows whose finished model is installed over the box (setpieces/*.py, the kit, the trees): wave1_boxes.py makes no
# box for them and their binding comment says `model`.
FINISHED = {'kr_pressure_tank', 'kr_ice_spike', 'kr_signal_lamp', 'kr_beacon_lamp', 'kr_beacon_lamp_lit', 'kr_scan_emitter', 'kr_specimen_tube', 'kr_specimen_tube_broken', 'kr_index_lamp', 'kr_spray_valve', 'kr_radiator_fin_door', 'kr_antenna_dish', 'kr_gate_ring', 'kr_spill_arch', 'kr_icicle', 'kr_ice_shelf', 'kr_ice_blister', 'kr_ice_case', 'kr_rail_pylon', 'kr_rail_beam',
            'kr_radiator_fin', 'kr_antenna_mast', 'kr_antenna_mast_m', 'kr_antenna_mast_s', 'kr_typebed_plate',
            'kr_door_lamp'}
