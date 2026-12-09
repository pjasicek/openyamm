"""Wave 2's names and sizes (lane P, P.md section 5 "Names and sizes first"; P_INVENTORY.md, every row marked 2).

The same table form as wave1.py: each decoration row gets a true-size box GLB (`tools/wave1_boxes.py --wave 2`) and
its binding row in its project's binding.yml (the block between the `wave 2 names` markers), so lane W numbers it
and lanes O and D place it before the model exists. A finished model replaces its box under the same name.

Structures (route S, Map Studio through the hook) are rows of kore_structures.py: the hook swaps a shell only once
the structure's GLB exists in out/, so no structure box is needed (lane O's shells stand in until then).

Sizes are map units (the party 192 tall, a cell 512): width (x) x depth (y, the front at -y) x height (z). Where
the baseline gives no size, lane P's proposal (`proposed`), which lanes O and D may ask to change while it is a box.
"""

# name, project, (w, d, h), shape, row (hint, radius, light), collision, note
# light: (radius, (r, g, b)) or None. Rule 15 / H-114: only beacon lamps, signal lamps, wells (the taps are wells)
# and the door lamp carry one.
HONEY = (255, 196, 96)
SAP = (240, 172, 72)
DECORATIONS = [
    # --- The wells of wave 2 (environment.yml `wells`), route M (P-M)
    ('kr_honey_tap', 'kit', (320, 256, 448), 'box', ('Honey tap', 128, (384, HONEY)), 'radius',
     'environment.yml honey_tap (five: D05 Wax works; Firstleaf one at the foot of each Apiary spire; Lastleaf the '
     'Byre\'s yard): a bronze tap over a wax basin on a comb-ceramic pedestal, the honey glowing (proposed size); a well '
     'carries a light'),
    ('kr_sap_tap', 'kit', (288, 224, 416), 'box', ('Sap tap', 112, (384, SAP)), 'radius',
     'environment.yml sap_tap (three: D06 Root gallery and Sap cistern, Firstleaf beside Heartwood\'s door): a small '
     'bronze tap on a knot of grown wood, an amber sap bowl; its back flat so it stands against a wall or the trunk '
     '(proposed size)'),
    # --- D05 the Apiary (lane D), route M (P-M)
    ('kr_smoker', 'kit', (256, 256, 512), 'cyl', ('Smoker', 96, None), 'radius',
     'D05 dance floor, three (environment.yml smokers): a brass bee smoker with its bellows on a tripod, embers '
     'glowing in its grate (emissive, no light); a click calms the swarm (proposed size)'),
    ('kr_wax_vat', 'kit', (640, 640, 512), 'cyl', ('Wax vat', 288, None), 'radius',
     'D05 Wax works, three (lane D\'s request, 19:20): a round comb-ceramic vat of molten wax, honey-gold, a bronze '
     'rim (proposed size)'),
    ('kr_comb_chest', 'kit', (384, 256, 288), 'box', ('Comb chest', 128, None), 'radius',
     'D05\'s chest (lane D\'s request, 19:20): kr_canister\'s mesh and lid part (clips open/close) with a wax and comb '
     'paint; bind it at lane D\'s scale as kr_canister (1.5x)'),
    # --- D03 the Rimeworks (lane D), route M (P-M)
    ('kr_coolant_coupling', 'kit', (768, 768, 1024), 'cyl', ('Coolant coupling', 256, None), 'radius',
     'D03 Fin crown, four near the corners (600 hit points, tag tied; the Winter Warden docks there): a flanged '
     'coolant column rising from the floor, valves and frost, a cyan glow in its sight glass (proposed size)'),
    ('kr_valve_cover', 'kit', (384, 160, 384), 'box', ('Coolant valve cover', 0, None), 'none',
     'D03 room 2, two (80 hit points, tag tied; breaking one shuts a channel): an alloy cover over a coolant valve, '
     'its back on the wall (proposed size)'),
    # --- D06 Heartwood (lane D), route M (P-M) and route B (main worker)
    ('kr_cable_anchor', 'kit', (448, 448, 2560), 'cyl', ('Cable anchor', 192, None), 'radius',
     'D06 the crown, four (500 hit points, tag tied; Arborists come down its cable): a bronze anchor block 512 tall '
     'on the bough platform, its cable (64 thick) rising 2,560 to the room\'s top (proposed size)'),
    ('kr_petal_storm', 'structures', (6144, 6144, 2816), 'cyl', ('', 0, None), 'none',
     'D06 the crown: the petal storm, three thin shells round the bough platform (4,608 across, the nearest shell '
     '4,992 across, the farthest 6,144) with lane T\'s petal_storm.png scrolling down (openyamm_uv_scroll): origin at '
     'the bottom centre, place it 256 under the platform\'s top at its middle; no collision, unlit'),
    ('kr_fungus_cap', 'structures', (1280, 1024, 448), 'box', ('Shelf fungus', 0, None), 'none',
     'D06 the Hollow\'s four landings (lane D\'s request, 19:45): a bracket fungus 1,280 along the wall and 1,024 out '
     'from it, its back flat on the wall (front +Z out of the wall), its top flat at 448: place it with its top just '
     'under the landing\'s slab so the slab reads as the cap; no collision (the slab carries the party)'),
    ('kr_impeller', 'structures', (1024, 256, 1024), 'cyl', ('Impeller', 0, None), 'none',
     'D03 Pump hall, four (lane D\'s request, 19:40; W-6\'s fallback): a five-bladed alloy impeller 1,024 across in its '
     'recess, turning by its looping idle clip `spin` about its front axis (glTF +Z); origin at its rim\'s bottom'),
    # --- Trees (P-T), route T
    ('kr_tree_blossom', 'trees', (760, 760, 700), 'cyl', ('Blossom tree', 80, None), 'radius',
     'P_INVENTORY.md 4: the Blossom Orchards\' tree (241 on a 2.5-cell grid), pink and white blossom'),
    ('kr_tree_willow', 'trees', (900, 900, 960), 'cyl', ('Willow', 96, None), 'radius',
     'P_INVENTORY.md 4: willow on the River Meads\' banks (71)'),
]

# Rows whose finished model is installed over the box: no box, and the binding comment says `model`.
FINISHED = {'kr_petal_storm', 'kr_fungus_cap', 'kr_impeller', 'kr_tree_blossom', 'kr_tree_willow'}
