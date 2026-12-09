# Lane P: the inventory (companion to `P.md`, 2026-12-04)

Every model lane P makes, with its route, size, source, first wave and planned Meshy credits. Read `P.md` first.

- **Names** are proposals in the `kr_*` form. A name is fixed once lane W numbers it (decoration rows 5001-5999)
  and lists it in `kore/world/NAMES.md`, which then wins; it never changes, because built maps store the numbers.
- **Sizes** are map units as the baseline gives them (the party is 192 tall, a cell is 512).
- **Wave** is the wave whose maps first place the model. Its blockout is due on the first day of that wave
  (`P.md` section 5).
- **Route:** `S` a structure GLB with flat faces and lane T's face textures, read by Map Studio (outdoors) ·
  `B` a Blender-script model, no Meshy · `M` the Meshy prop route (5 Smart Topology + 10 paint = 15 credits; a second
  paint of the same mesh 10) · `T` the tree pipeline · `I` the ground-item route (5 credits) · `R` an engine model
  reused as it is.

## 1. Outdoor structures (route S; placed by lane O)

Faces after the importer's joining; at most 1,000 a mesh.

| GLB | What, size | Source | Faces | Wave |
| --- | --- | --- | ---: | --- |
| `kr_hull_wall` | Hull wall module, 3,072 long (six cells), 4,096 tall; variants `_rib` (a rib every eight cells), `_door` (the stern's sealed loading door, three cells wide, six on Lastleaf's east wall), `_aqueduct` (the mouth 1,536 up, Firstleaf north, cell 68.5) | `outdoor.md` "How a deck is closed", the edge tables | 120 a module, 84 placed a deck (K-33's 180 grid) | 0 (plain, rib), 2, 3 |
| `kr_lock_wall`, `kr_lock_gate` | Season Lock wall module, 3,072 tall and thicker; the gate house with a gate 2,048 wide (four cells) and 2,048 tall and the river's sluice. Its door faces are their own mesh, hidden by event after Spring's Almanac. One model serves Firstleaf's east wall and Lastleaf's west wall | edge tables; "Landmarks" | 120; 600 | 2 |
| `kr_terrace_rail` | Balustrade of the Arrival Terrace and its ramp, with the lift door's frame | "Landmarks"; Firstleaf zones | 150 | 0 (slice 0's shelf), 1 |
| `kr_halt` | Halt platform 1,536 by 1,024 at ground level with its canopy (the canopy is shade from the Regard) | `outdoor.yml` `monorail`; painting p03 | 200 | 1 (two halts), 2, 3 |
| `kr_glasshouse_s`, `kr_glasshouse_l` | Iron frame (opaque mesh) and panes (a second mesh, `translucent: true`, graded-alpha texture). Small: 3,072 by 1,536, two on the Nursery Rows. Large: D04's, with the door mesh | "Landmarks"; `breakables.yml` `first` | 400; 700 | 1 |
| `kr_glasshouse_pane` | One breakable pane (30 hit points), a structure of its own; 18 placed on the two small houses | `breakables.yml` `first` | 4 | 1 (a destructible once W-9 lands) |
| `kr_ice_block` | Ice block round the Fall's canister, 150 hit points | `breakables.yml` `first` | 30 | 1 |
| `kr_fall_panel` | The broken sky panel high over the Fall, seen from below, with `kr_snow_column` under it (plan 10.11); dropped if P11 shows it cannot read | Firstleaf "The Fall"; `SLICE_0.md` P11 | under 1,000 | 0 (P11), 1 |
| `kr_first_tree_trunk` | Trunk and roots: 2,048 across, 4,096 tall, walked round. Heartwood's door between two roots, facing south | Firstleaf "The First Tree"; painting d06 | 900 | 2 |
| `kr_apiary_spire`, `kr_wax_cap` | Comb spire 3,584 tall (three; one carries D05's door); a breakable wax cap (80), six placed | "Landmarks"; `breakables.yml` | 500; 12 | 2 |
| `kr_aqueduct`, `kr_aqueduct_pier`, `kr_aqueduct_fallen` | The arch and its walk; the cracked pier (400); the fallen arch that is the ramp afterwards | `breakables.yml` `first` | 400; 40; 60 | 2 |
| `kr_aviary_dome` | Dome 5,120 across on the Aviary cliff, frame and panes, sealed (K-5) | Firstleaf zones | 600 | 2 |
| `kr_hedge_wall`, `kr_hedge_wall_thin` | Hedge 512 long, 256 thick, 384 tall, top edge cut by alpha; the thin one has brown leaves and 120 hit points. 208 placed (160 in the Parterre, 48 Nursery hedgerows), 12 of them thin. If slice 0's P9 fails: a 1,024 variant | `outdoor.md` "Vegetation"; `SLICE_0.md` | 10 each, 2,080 in all (budget 2,400) | 0 |
| `kr_combine`, `kr_combine_hatch` | The Combine: 6,144 by 3,072 by 3,584, in two or three meshes, with D12's door; its breakable side hatch (300) | Lastleaf "The Combine"; l01, d12 | 2,000; 8 | 3 |
| `kr_silo`, `kr_silo_cracked`, `kr_silo_seed_ramp` | Silo 1,536 across and 4,096 tall, seven in a ring, one with D08's door; the cracked wall panel (400, two placed); the poured seed that is the ramp afterwards | `breakables.yml` `last`; l03 | 300; 20; 40 | 3 |
| `kr_sun_rail_tower` | Tower 1,792 square on the Lock wall, rising past it, with D13's door | Lastleaf edges; l05 | 500 | 3 |
| `kr_rot_hatch`, `kr_stair_mouth`, `kr_byre_gate` | The Rot's hatch in the Midden; the cisterns' stair mouth in the third dike; the Byre's yard gate (sealed, K-5) | "Landmarks" | 150 each | 3 |
| `kr_crust_plate`, `kr_field_hatch` | Crust plate 1,024 across over a Midden pit (100, six placed); field hatch 1,536 by 2,048 (ambush L-1, two) | `breakables.yml` `last` | 20; 30 | 3 |
| `kr_brass_fence`, `kr_brass_fence_weak` | Byre yard fence panel (20 placed); the breakable one (200, eight of the 20) | `outdoor.yml` Lastleaf `hedges`; `breakables.yml` | 16 each | 3 |
| `kr_hollow_log`, `kr_fuel_cell` | Log across a ride (300, two); fuel cell 240 across and 256 tall (150, four) | `breakables.yml` `last` | 60; 40 | 3 |

## 2. Set pieces built in Blender (route B; decoration models)

Placed by lane D on the Rind and in dungeons, and by lane O where said. Those marked solid have `collision: model`.

| Model | What, size | Source | Wave |
| --- | --- | --- | --- |
| `kr_gate_ring` | The Web's gate ring on the Dock's pad. Built from the geometry scripts of Hesper's gate (`hh_kit_claude/scripts/web_gate_*.py`) as a new Kore file with its own paint (M, 15). Solid | `dungeons.yml` R00 room 1; r01 | 1 |
| `kr_antenna_mast`, `kr_antenna_dish` | Masts 1,536 to 3,072 tall (24, three heights of one script); the dish 4,096 across over the Lock's hatch. Solid | R00 room 6; r05 | 1 |
| `kr_radiator_fin` | Fin 5,120 tall with glowing edges (six: three in the court at x -3,072, 0 and 3,072, feet on y 10,000, the middle one framing D03's door; three behind the north ridge, over its 2,560). Solid | R00 room 8; r03 | 1 |
| `kr_spill_arch` | The frozen river's arch over the Spill canyon, translucent ice. No collision (the canyon's walls are lane D's) | R00 room 9; r02 | 1 |
| `kr_ice_shelf`, `kr_icicle`, `kr_ice_blister`, `kr_ice_case` | Ice shelf over a leak (8); icicle (18, hung at 640); blister dome 768 across and 320 high of clear ice (6); case round canisters 6 and 7 (2). Each is its decoration's destructible | `breakables.yml` R00, D01, D03 | 1 |
| `kr_first_tree_crown` | The First Tree's crown, to 6,400 over the hilltop. No collision. Tree pipeline's cards on a hand-built limb frame. A full-size box in wave 0 for lane O's far-crown check; if that fails, a walk-through structure of section 1 | Firstleaf heights | 0 (box), 2 |
| `kr_snow_column` | The Fall's column of snow: a shell with a scrolling texture (`openyamm_uv_scroll`) | "Landmarks" | 0 (P11), 1 |
| `kr_rail_pylon`, `kr_rail_beam` | Monorail pylon 768 tall (one every two cells; cylinder collision by its row's radius); beam of 1,024, out of reach. About 160 of each a deck (loops of 327 and 307 cells) | `outdoor.yml` `monorail` | 1 |
| `kr_fault_tag` | The fault tag: plate 96 by 128, one cyan lamp 16 across as an emissive pulse of 2 s (339 placed). One mesh, rows for wall, stake 128, stake 160 and hung, at 1, 1.5 and 2 times. Lane T paints the plate | `breakables.md` "K-25" | 0 |
| `kr_typebed_plate`, `kr_warning_post`, `kr_straw_bale`, `kr_giant_cap` | Type bed's brass plate; L-1's warning post; D11's bale; the Midden's mushroom at 768, 1,152 and 1,536 (20 placed) | `cradles.md` 5; `breakables.yml`; Lastleaf trees | 1; 3; 4; 3 |
| `kr_tiller_hulk` | Dead Tiller, solid, 512 by 768 and 448 tall (eight). Lane C's Tiller mesh posed dead, with a second paint (M, 10) | `environment.yml` `hulks` | 3, after lane C's Tiller (C-28) |
| `kr_hung_hive`, `kr_hung_hive_fallen` | D05's four hives (60 hit points, hung): the static mesh of lane C's Hung Hive actor (C-03 of `C_WORKLIST.md`), at rest and fallen. No Meshy | `breakables.yml` D05 | 2, after C-03 |
| `kr_mini_first`, `kr_mini_last` | Deck miniatures, section 5 | `ENGINE_WORK.md` W-3 | 0, 1, 3 |
| `kr_lamp_sphere` | The lamp in its dock: an emissive sphere 1,280 across with a strong decoration light, hung with its centre 960 over D14's Lamp Room floor in a cage of `kr_swgril` grilles; dimmed by the ending's script (W-2). No collision | `dungeons.yml` D14 room 1 | 4 |

## 3. Meshy props (route M; 37 kinds, and up to twelve of dressing)

A number in brackets is the kind's hit points: the decoration is what lane D or O makes the destructible. A
breakable whose `tag` in `breakables.yml` is `wall` or `pane` is a face of lane D's or a structure of section 1,
not a prop. `+broken` means a second row cut from the same mesh in Blender, shown by `evt.SetSprite` when the
first is broken.

| Model | What | Source | Wave | Credits |
| --- | --- | --- | --- | ---: |
| `kr_cradle_bed` | The Cradle's bed with its lamp. The arm is a Blender part with clips `fold` and `water`. Assembled into fifteen rows, section 4 | `cradles.md` 3, 7, 9; p01 | 1 | 15 |
| `kr_handcar`, `kr_signal_lamp` | A halt's handcar (the click) and signal lamp | `environment.yml` `handcar`; p03, p05 | 1 | 30 |
| `kr_beacon_lamp` | Beacon lamp, unlit and lit rows of one mesh | `environment.yml` `beacons` | 1 | 15 |
| `kr_canister`, `kr_canister_lid`, `kr_canister_stock` | Kore's chest and the Drift's canisters: body, lid part with `open` and `close`, and a frosted second paint for the six that hold stock | `environment.yml` `canister`; p05 | 1 | 40 |
| `kr_dew_basin`, `kr_honey_tap`, `kr_sap_tap` | The three wells | `environment.yml` `wells`; p05 | 1, 2, 2 | 45 |
| `kr_scan_emitter` | D01's scan-bar emitter (60) | `breakables.yml` D01 | 1 | 15 |
| `kr_specimen_tube` +broken | D02's tube (40), glass translucent | D02; p05 | 1 | 15 |
| `kr_index_lamp`, `kr_index_console` | D02's index lamp (400) and the console and manifest desk | D02 | 1 | 30 |
| `kr_orchid_bank`, `kr_planter_urn` +broken, `kr_hanging_basket`, `kr_spray_valve` | D04: orchid bank (400), urn (40), the baskets of D04-1, the spray valve (80; also D07's sprinkler valve) | D04 | 1 | 60 |
| `kr_coolant_coupling`, `kr_valve_cover` | D03: coupling (600), valve cover (80) | D03 | 2 | 30 |
| `kr_smoker` | D05's smoker (three) | `environment.yml` `smokers` | 2 | 15 |
| `kr_cable_anchor` | D06's cable anchor (500) | D06 | 2 | 15 |
| `kr_spark_lamp`, `kr_grain_sack`, `kr_chute_prop`, `kr_lever` | D08: spark lamp (20), sack (30), chute prop (150); one lever with a `pull` clip for D08's four, D12's start lever and D14's two case levers | D08, D12 | 3 | 60 |
| `kr_clay_jar`, `kr_hand_wheel`, `kr_brazier` | D09: jar (20), valve wheel with a `turn` clip (also D13's mirror wheels), brazier | D09, D13 | 3 | 45 |
| `kr_spore_sac` +burst, `kr_compost_bin`, `kr_midden_vent` | D10: sac (30), bin (40); the Midden's vent | D10; "Landmarks" | 3 | 45 |
| `kr_bale_crate`, `kr_starter_coil` | D12: crate (80), starter coil (300) | D12 | 3 | 30 |
| `kr_windfall_pile` +eaten | Lastleaf's windfall (12 piles) | `environment.yml` `windfall` | 3 | 15 |
| `kr_mirror_plate`, `kr_bloom_node`, `kr_pedestal` | D13's spare mirror plate (60); D14's bloom node (900) and pedestal | D13, D14 | 4 | 45 |
| `kr_feed_bin` | D07's feed bin (60) | D07 | end of 4 | 15 |
| Dressing on request | Up to twelve more kinds asked for by lanes O and D in Requests (hull, monorail, glasshouse and comb dressing), at most three a tile set. Asked so far: `kr_door_lamp` (lane W, revision 4): a small wall lamp with a cyan lens and its own decoration light, beside doors and gates in D08, D11, D12, D13, D14 and at the Rind's three hatches | the frame's "kits" | 1 to 4 | 180 |
| **Planned** | | | | **760** |

## 4. Trees, hedges and the Cradle's rows (route T unless said)

Nearest level at most 3,000 triangles, four levels, the last an impostor.

| Decoration | Kind, count | Made from | Wave |
| --- | --- | --- | --- |
| `kr_tree_blossom`, `kr_tree_sapling` | Blossom tree (241); the same at a third of its height (85) | `build_tree.py` (kind `clump`) with the pink and white leaf atlas (lane T's on request; the pipeline's `make_leaf_atlas.py` until then) | 2; 1 |
| `kr_tree_willow`, `kr_tree_willow_autumn` | Willow (71 and 60) | MM8's willow species `tree59` (`trees_broadleaf/scripts/make_willow.py`); the autumn cells of the shared leaf atlas | 2; 3 |
| `kr_tree_cypress`, `kr_tree_poplar` | Cypress (69); narrow poplar (107) | `conifer_build.py` | 0 (slice 0 needs ten cypresses); 3 |
| `kr_tree_bare` | Bare tree (40) | the `tree62c` species (kind `sculpt`) without its pads | 3 |
| `kr_tree_orchard_autumn` | Orchard tree with fruit (85) | the blossom species with the autumn cells and `add_fruit.py` | 3 |
| `kr_tree_broadleaf`; `tree62c`, `tree63b` | Broadleaf (218 on Firstleaf); russet maples (1,170) | The engine's broadleaf is 5,000 to 8,000 triangles: reduce one to 3,000 or build Kore's own skeleton (plan 10.13); P9's station A measures it. The maples: R, engine rows at 3,000 | 0 |
| `kr_cradle_empty`, `_sapling`, `_young`, `_ripe_<kind>` (seven), `_bare` | The Cradle's eleven rows: the bed, the arm, a tree at one of three ages, four fruit in the seed's colour (`items.yml` `fruit_colour`), the lamp white, cyan (pulsing), gold or green. One height, no jitter, so a swap changes only what should change. Each name is a literal in lane W's Lua (`cradles.md` 7): agree the fifteen with lane W first | `cradles.md` 3 and 7 | 0 (`w0`), 1 |
| `kr_typebed_empty`, `_growing`, `_ripe`, `_eaten` | The type bed's four rows: the same bed with the brass plate and a pale type tree. Beds 4 and 5 show `_empty` until D07 and D11 exist | `cradles.md` 5 | 0 (`w0`), 1 |

## 5. Deck miniatures

One GLB a deck from `kore/tools/mini_deck.py` (to write): under 15,000 triangles, one 4,096 picture, no collision. The
scales are K-33's: a 180 deck's walked square is 68,096 across, and the view rooms did not grow (`ENGINE_WORK.md` W-3).

| Row | Scale | Seen from | Wave |
| --- | --- | --- | --- |
| `kr_mini_standin` | 0.16 | slice 0, proofs P1 to P3 (from Kreegfall's `heights.json`) | 0 |
| `kr_mini_first_0135`, `kr_mini_first_45`, `kr_mini_first_45_crown` | 0.135; 1:4.5; 1:4.5 without the First Tree's blocks | the Great Skylight (`kr_rind.blv`); D01's window; D06's crown | 1 (from `outdoor.yml`), again at G2 from the built map |
| `kr_mini_first_10`, `kr_mini_last_10`, `kr_mini_first_16`, `kr_mini_last_16` | 1:10; 1:16 | D13's gantries; D14's bridge | 3 (Lastleaf's mesh), 4 (rows) |

Every row is self-lit (its 4,096 picture is also its emissive map) and kept out of its room's light bake; the land
outside the walls is flattened to the walls' foot; every copy lies with its deck's north at the map's north except
D13's pair, laid along the Sun Rail with north at the map's west (`ENGINE_WORK.md` W-3, revision 4).

## 6. Items on the ground (47 icons; `baseline/systems/items.yml`)

The engine binds a ground model by icon, and an icon without one draws a loud placeholder. In wave 1 every icon is
bound: to its own model, or until that exists to the engine ground model of its `like` item.

| Icons | Items | Route | Own model in wave | Credits |
| --- | --- | --- | --- | ---: |
| `kr_seed_*` (7) | Seeds 13001-13007 | I, one mesh in seven tints | 1 | 5 |
| `kr_typeseed_*` (5) | Type seeds 13011-13015 | I, one mesh in five tints | 1 | 5 |
| `kr_herb_sunhip`, `_dewbell`, `_goldcap`, `_moonflower` | Herbs 13021-13024 | I | 1, 2, 3, 4 | 20 |
| `kr_arm_shear_blade`, `_pole_pruner`, `_plough_share`, `_dew_lance` | Gardener arms 13201-13204 | I, hybrids: Blender blade and haft, Meshy head or hilt | 1 | 20 |
| `kr_livery_*` (9) | The Arborist's Livery 13300-13308 | I for helm, cloak, gauntlets, boots, cuirass, mail (30); icon relief for jerkin and shield, Blender for the girdle | 1 | 30 |
| `kr_relic_hatch_seal`, `_monocle`, `_petal`; `kr_graft_mycelial_net` | D01, D02 and D04's relics; the Thawed's graft | I (the seal as a Blender disc) | 1 | 15 |
| `kr_relic_rimefin`, `_jelly_crown`, `_heartwood_staff`; `kr_graft_pollinators_eye` | D03, D05 and D06's relics; the White Hart's graft | I | 2 | 20 |
| `kr_relic_coulter`, `_seventh_crown`, `_millers_stone`, `_mouldheart`, `_reapers_share`; `kr_graft_heartwood` | Old Share's, D09, D08, D10 and D12's relics; the Sire's graft | I | 3 | 30 |
| `kr_relic_lens`, `_shears` | D13 and D14's relics | I (the lens ring in Blender) | 4 | 5 |
| `kr_relic_plume`, `_bullhorn` | D07 and D11's relics | I | end of 4 | 10 |
| **Planned** | | | | **160** |

## 7. Credit plan (split 1,900)

| Part | Planned | Cap |
| --- | ---: | ---: |
| Props, sections 2 and 3 (37 kinds, dressing, the gate ring's and the hulk's paints) | 785 | 1,150 |
| Items on the ground | 160 | 250 |
| Held back in the lane (second draws of a paint, late requests) | | 500 |
| **Total** | **945** | **1,900** |

The caps allow for Hesper's measured 22 credits a prop (re-laid layouts, repaints) against the route's 15.
