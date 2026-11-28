# Vharakesh concept art (lane K2b, 2026-11-25)

Visual targets for map 2 (Vharakesh) and its dungeons D08-D14, all from Codex image generation, made the way lane K2
made map 1's (`concept/kreegfall_art/`). Every brief is written by `make_briefs.py` into `<batch>/BRIEF.md` (shared
rules: STYLE.md, buildable shapes, light from below, the three looks of H-68, a "Never" list); `run_batch.sh <batch>`
runs one; `contact_sheet.py <batch>` makes the sheet; `export_webp.py` copies the accepted version of each image to
`concept/map2/art/` as 1200x800 WebP (the design page shows them) and draws `sky/sky_strip.jpg`. Codex's own notes per
batch are in `<batch>/DONE.md`.

References attached to every brief: `concept/art/ref_mm6_hive.png`, `concept/art/raw/s02_kit.png` and one approved
Kreegfall painting (Gap fort, Derelict, Hall of Sins, the atlas, the terrain board or the D04 spawning hall), plus the
matching slice-1 painting from `concept/art/raw/` (o03 Shelf, o04 Crown, o06 cleansed, d03 Derelict, d08-d14) and,
for the dungeons, this lane's own outdoor view of the same place.

**Metrics** (`tools/look_metrics.py`, targets in CALIBRATION.md: mean 36-54, at least 40 % dark, saturation at least
0.42). Outdoors, the accepted views have a mean of 38-51, 53-71 % dark and saturation 0.45-0.72, except the two
Ruins views (l05, l06: mean 56.5-56.7, 42-43 % dark; the pale alloy is the brightest material on the planet) and l07
(below). The storm views (l02, l04, l05, l06, l07) and the cleansed
stage s3 have a sky R/GB of 0.9-1.7, under the 1.7 target: H-68's storm is purple-black and the cleansed sky violet,
not oxblood, so this target does not apply to them; the
Crown views read 2.4-2.8. Indoors (mean 26-46, at least 55 % dark), all accepted rooms are in range except the ones
noted per image.

## Contact sheets

| Batch | Sheet |
| --- | --- |
| Overhead map | `map_v2/contact_sheet.jpg` (labelled layout left, painting right); first attempt `map/contact_sheet.jpg` |
| Shelf, west and north | `shelf_a/contact_sheet.jpg` |
| Shelf, east and south (the Ruins) | `shelf_b/contact_sheet.jpg` |
| Shelf, second attempts (l02, l07) | `fix_a/contact_sheet.jpg` |
| The Crown | `crown/contact_sheet.jpg` |
| Sky stages | `sky/contact_sheet.jpg`, strip `sky/sky_strip.jpg` |
| Ground materials | `materials/contact_sheet.jpg` |
| D08-D14 key rooms | `d08/`, `d09/`, `d10/` + `d10_v2/`, `d11/` + `d11_v2/`, `d12/`, `d13/`, `d14/` (`contact_sheet.jpg` in each) |

## 1. Overhead map

| Image | File | Targets | How it is built |
| --- | --- | --- | --- |
| Vharakesh atlas | `map_v2/vharakesh_atlas.png` | The whole map, north up, cells 12-148 of the 160 grid | Composition reference `map/layout_render.png` drawn from design.py's MAP by `map/render_layout.py` (`layout_labelled.png` has names). Every position is kept: Glass Teeth, Ashen Heights, Burning Sea, Sulphur Scarp, the Crown caldera with its lava ring, shield rim, two passes, Hornholt, six brood spires, hive-ship crater and Blooding Ring; the gun ridges' six turrets; the Ruins with the Archive spire; the rib causeway and Storm Spire; Hellforge and runoff; geyser field; Wyrm cliffs and lightning circles; roads, bridges, pods, wells. For terrain tints, edge shapes and footprints. Weak points: the Gap shows as the road entering from the west edge rather than a canyon cut, and the land still reads slightly raised above the lava; take both from the layout. |

## 2. Landmarks (eye height, 1536x1024)

Cells are (x, y) on the 160 grid, y south.

| Image | File | Camera | How it is built |
| --- | --- | --- | --- |
| Gap mouth arrival | `shelf_a/l01_gap_mouth.png` | Gap mouth (30, 123) looking NE to the Crown (102, 52) | Canyon walls as glass-cliff terrain (new glassy cliff tile); sulphur terraces as heightmap steps with short cliffs; the relay post two kit chimneys and a brazier; the Crown on the horizon as the caldera rim BModel and spires; the shield a translucent red dome mesh; the eclipse in the storm sky preset. The dome sits closer and larger than the true distance: keep the layout's distance. |
| Sulphur terraces and geyser field | `fix_a/l02_sulphur_terraces.png` | Road on a terrace edge (60, 90) looking N over the field | Terraces as heightmap steps; vents as cone props with a fire-column effect on a timer; the gorge a terrain cut; the basalt arch a BModel span; the Hellforge small on its cliff. Second attempt (first `shelf_a/`: mean 63, sulphur everywhere); the first shows the sulphur colour better, this one the light. |
| Hellforge | `shelf_a/l03_hellforge.png` | Geyser span (55, 72) looking W at D08 (38, 68) | Cliff as terrain; the forge one BModel set (rib hall, three kit chimneys with fire, jaw gate); the ramp road a terrain ramp with a horn railing; the molten fall an emissive animated wall panel into a lava river. Strong silhouette. |
| Wyrm cliffs | `shelf_a/l04_wyrm_cliffs.png` | Upper terraces (54, 48) looking NW to D09 (44, 32) | Three-step cliff in the heightmap with lava falls; the Roost a rib-framed cave mouth BModel; the Hellwyrm placed on the ridge (MAP2_CREATURES.md body); lightning circles as decals with a glassy rim. |
| Ruins of the Eaten, approach | `shelf_b/l05_ruins_approach.png` | Road entering the ruins (62, 104) looking SE | Buried hull plates as the new ground tile; five towers as chamfered alloy BModels (D03 alloy textures, blue window strips emissive, flesh-creep variants climbing); a broken hull wall with a door; the Archive spire behind. One of the clearest targets. |
| Archive spire | `shelf_b/l06_archive_spire.png` | Plaza at its foot (84, 116) looking SE at the spire (88, 120) | Round tapered alloy tower in banded panels with blue lamp rings; the swallowed half a draped flesh mesh over it, wrapped by bone ribs and chitin plates; a round vault door with blue seams. Blue against red, as H-68 asks. |
| Rib causeway and Storm Spire | `fix_a/l07_rib_causeway.png` | Causeway foot (110, 103) looking E to D10 (130, 103) | Flat chitin deck BModel on the lava; bone rib pairs arching over it, smaller with distance; the spire an alloy tower wrapped in chitin and horns on a rock island, lightning on its prongs. Second attempt (first `shelf_b/`: the deck rose into a hump). Bright (mean 61, 32 % dark) because the lava sea fills half the frame: build it darker. |
| Gun ridges | `shelf_b/l08_gun_ridges.png` | Road (96, 92) looking N at the ridges | Ridge as terrain; turrets as stationary actors (chitin mound, horn barrel) firing fireball projectiles; craters as decals; the caldera cliffs, spires, red shield dome and eclipse behind. |
| The Crown from the south pass | `crown/l09_crown_from_pass.png` | Crown beacon (102, 75) looking N after the shield falls | Resin paving road with lava gutters; the beacon a horn-framed pillar; Hornholt as repeated rib halls and six brood spires; the hive-ship a split chitin hull in the crater; eclipse sky preset. The city sits level with the pass, not below it: follow the heightmap. |
| Demon Gate yard | `crown/l10_demon_gate.png` | Yard (92, 46) looking WNW to D11 (86, 42) | Walled court of chitin bays with horn spines; the gate a horn ring BModel on a stepped dais with an animated green vortex face; lava gutters along the walls. |
| Forsaken Palace | `crown/l11_forsaken_palace.png` | Caldera floor (112, 42) looking N to D12 (114, 32) | Cliff as terrain with lava falls; the palace one BModel set (keep with a horn ring, two horn towers, jaw gate, membrane banners); the switchback ramp a BModel with horn posts. |
| Brood Throne descent | `crown/l12_brood_throne_descent.png` | Crater edge (116, 48) looking NE to D14 (120, 44) | Pit as a round terrain hole with a spiral ramp BModel and ribbed walls; two colossal horns and an opened iris as the gate. D14's plan now makes the entrance a shaft with a dig winch and lift cage beside the ship: use this for the material and scale, the plan for the shape. |

## 3. Sky stages (one view, three times)

| Image | File | What changes | How it is built |
| --- | --- | --- | --- |
| Storm | `sky/s1_storm.png` | Purple-black storm, green-white lightning, red shield dome, eclipse over the Crown | Terrace (60, 90) looking NE at the Crown. The storm preset plus lightning weather (H-70). |
| Eclipse | `sky/s2_eclipse.png` | Storm gone, dome gone, large black sun with an ember corona, crimson sky | Made as an edit of s1, so the ground is identical. The eclipse preset after Ward III (`evt.SetOutdoorSky` + weather off). |
| Cleansed | `sky/s3_cleansed.png` | Violet-to-amber dusk with stars, hive dark, lava crusted over | Edit of s1. The cleansed preset after the Queen; matches `o06_cleansed`. Strip of the three: `sky/sky_strip.jpg`. |

## 4. Ground materials

| Image | File | What | How it is built |
| --- | --- | --- | --- |
| New ground tiles | `materials/m01_new_ground.png` | Sulphur crust, glassy cliff, buried Ancient hull plates (flesh-creep in the joints) | Three top-down swatches, about 4 m each: the source for the three new terrain tiles of H-68. The hull swatch has one dead blue light strip; keep it rare in the tile. |

## 5. Dungeon key rooms (lane K3b's paint targets, interior, eye height)

Each dungeon's `maps/<key>/PLAN.md` names the rooms and cameras; ids follow the plans where they give them.

| Image | File | Room | How it is built |
| --- | --- | --- | --- |
| D08 Smelting Floor | `d08/d08_a_smelting_floor.png` | The concept view (room 11) | Raised triangle-tiled walkway between two sunken lava channels; drop hammers as chain-hung movers over anvils; tilting crucibles pouring; horned rib arches; green capacitor lanterns on the piers. |
| D08 Anvil Hall | `d08/d08_b_anvil_hall.png` | Boss room (27) | Stepped dais with the anvil and the Forgemaster in his green shield dome; green trenches under grates; the Great Forge a grille over a lava-fall panel; drop hammers and two turrets. Two trenches show where the plan has four. |
| D08 Capacitor bay | `d08/d08_c_capacitor_bay.png` | West Capacitor Bay (14) | Three-step grate plinth, the column with green glass, arcs to two horn electrodes, the green trench out of the door. |
| D09 The Roost | `d09/d09_a_roost.png` | Boss room (5), the concept view | Lava lake, three round perches and rock bridges on arches, the crown ledge with the Matriarch asleep, lava falls down columnar basalt. Seen from lower than the plan's gallery. |
| D09 Whelp Warrens | `d09/d09_b_whelp_warrens.png` | Room 8 | Three bone-ringed nest hollows with glowing eggs and sleeping whelps, a drake at the back. Dark (mean 25.4): light the eggs a little stronger. |
| D09 Lava Falls Grotto | `d09/d09_c_lava_falls_grotto.png` | Room 18 | Four lava falls into a channel along the south wall, four hexagonal pillars, the basalt step with its flight, cinder vents. |
| D10 Coil Well | `d10_v2/d10_a_coil_well.png` | Room 3, looking up | The coil (alloy drums with glowing strips, ring platforms, horn struts), balcony windows in the shaft, walls from alloy to flesh to chitin with height. Second attempt (first `d10/`: lit like daylight). |
| D10 Relay Room | `d10/d10_b_relay_room.png` | Room 10 | Octagonal alloy room, blue trim strip and lamp panels, the console between two Corrupted Sentinels: the Ancient reference. Evenly lit (mean 47.6): darken the ceiling and corners. |
| D10 Chitin Ramp | `d10/d10_c_chitin_ramp.png` | Room 20, the concept view | Sloped chitin ramp, slit windows onto the storm, horn-spiked parapet and balcony onto the coil, rib ceiling, fire bowls at the corner. The parapet is on the right here, on the left in the plan's camera: mirror it. |
| D10 Storm Crown | `d10_v2/d10_d_storm_crown.png` | Boss room (29), open to the storm | Round platform with a horn-spiked rim, the coil tip carrying Ward Heart III (an organ-shaped crystal in a bone cage) with its beam, eight strike plates, the stepped dais. Second attempt (first `d10/`: the heart symbol). Darker than the indoor target (mean 23.2): it is open sky, so fine. |
| D11 Gate Yard | `d11_v2/d11_a_gate_yard.png` | Room 5, the concept view, open to the eclipse | Chitin curtain walls with horn spines, lava runnels between obsidian paths, cradle ranks, a grown chitin siege engine, the twelve-step stair to the gate's fire vortex with the green world inside. Second attempt (first `d11/`: a wooden wheeled catapult). |
| D11 South-West Anchor | `d11/d11_b_anchor.png` | Room 8 | Lava-ringed socket with bone lip, the glowing veined anchor horn, its cable out through the corner slot, the Pit Lord guard. |
| D11 Cradle Hall | `d11_v2/d11_c_cradle_hall.png` | Room 19 | Three ranks of bone cradles with flesh slings and cords to the ceiling, four live with green egg clusters, walkways between, glow sacs. Second attempt (first `d11/`: too dark to read, mean 20.6). |
| D11 Portal Dais | `d11/d11_d_portal_dais.png` | Boss room (7), the plan's optional fourth | The gate ring with its horn crown and vortex filling the north wall, four cables to the walls, fire bowls. Shows the stair ahead of the camera; the plan's camera stands at its top. |
| D12 Court of Horns | `d12/d12_a_court_of_horns.png` | Boss room (4), the concept view | Mirror obsidian floor with the gilded star, dais with three horn thrones, rib vault with the membrane skylight ring, lava niches behind grilles (they read as windows: keep them shallow), banners. |
| D12 Bridge of Fangs | `d12/d12_b_bridge_of_fangs.png` | Room 2 | One fused-bone bridge with fang parapets over a lava chasm, Pit Lords on it, braziers at the ends. Move the near brazier off the bridge. |
| D12 Lord Mraal's Pit | `d12/d12_c_mraals_pit.png` | Room 21 | Sunken ash pit inside a ledge with bone railings, two corner stairs, brazier ring, chain hooks. |
| D13 Reactor Heart | `d13/d13_a_reactor_heart.png` | Boss room (50), the concept view | Causeway with spiked parapets over ichor pits, the round dais with the reactor orb in its horn cage, the Hierarch's throne, two green conduit pylons, three tiers of arcades, the shell tear with the eclipse. |
| D13 Bio-forge | `d13/d13_c_bio_forge.png` | Room 35 | Flesh anvil-organ on a platform under a horn hammer on sinew cables, ichor channels round it, carapace racks on the side walls. |
| D13 Hive corridor | `d13/d13_d_hive_corridor.png` | Room 7, the MM6 Hive homage | Flesh panels in chitin girder frames, a rib every 2 m, glow sacs, the hall's light at the end. |
| D13 Shell Crack | `d13/d13_e_shell_crack.png` | Room 9, open to the eclipse | Torn roof onto the eclipse, hull layers in section in the walls (read weakly: make the basalt, chitin and flesh bands clearer), rubble mounds, the ichor seep down the north wall. |
| D14 Brood Throne | `d14/d14_a_brood_throne.png` | Boss room (53), the concept view | Lava floor, the tusk-lined causeway to the round platform, four tusked egg niches on rib bridges, the Hive Queen fused to her flesh wall with roots into the ceiling. |
| D14 Root Nexus | `d14/d14_b_root_nexus.png` | Room 26 | Six root columns from ceiling into floor with ichor seeps, the knotted Root Gate in the north wall, glow sacs. |
| D14 Tar Fens | `d14/d14_c_tar_fens.png` | Room 29 | Tar lake with a rocky shore, root bridges with bone spines to the island, Root Heart I glowing, roots to the walls. |
| D14 Seam Hall | `d14/d14_d_seam_hall.png` | Room 5 | Lava channel crossing the hall with two basalt bridges, raw basalt walls with lava seams braced by chitin girder frames, the sinkhole beyond. |

Not painted: D13's galleries (d13_b, close to d13_a), D12's observatory and D14's Court of Husks (each plan's optional
extra).

## Checks and regenerations

Every image was checked by eye against the "Never" list (boxes, daylight, blue sky outside the Ruins' lamps, people,
text, unbuildable shapes) and against the metrics. Each regeneration was done once, as a `_v2` or `fix_` batch with
the first attempt attached; the first attempts stay in their folders:

- Atlas (`map` to `map_v2`): the Gap's canyon was missing and the land tilted like a diorama.
- l02 (`shelf_a` to `fix_a`): far too bright (mean 63).
- l07 (`shelf_b` to `fix_a`): the causeway deck rose into an unwalkable hump.
- d10_a, d10_d (`d10` to `d10_v2`): daylight-even light; a heart symbol.
- d11_a, d11_c (`d11` to `d11_v2`): a wooden catapult on spoked wheels; too dark to read.

## Notes for the builders and the layout lane

- D10's plan proposes its rock at cell (98, 134); design.py and these paintings put the Storm Spire at (130, 103) at
  the end of the rib causeway. The layout lane decides.
- D08's plan puts its entrance in the Shelf's south cliff (60, 124); design.py and l03 put the Hellforge on the west
  cliff (38, 68).
- D09's plan proposes (32, 56); design.py and l04 put the Roost under the Ashen Heights at (44, 32).
