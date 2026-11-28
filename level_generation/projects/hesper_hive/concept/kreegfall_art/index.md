# Kreegfall concept art (lane K2, 2026-11-25)

Visual targets for map 1 (Kreegfall) and its dungeons, all from Codex image generation. Every brief is written by
`make_briefs.py` into `<batch>/BRIEF.md` (shared rules: STYLE.md, buildable shapes, light from below, a "Never" list);
`run_batch.sh <batch>` runs one; `contact_sheet.py <batch>` makes the sheet. References attached to every brief:
`concept/art/ref_mm6_hive.png`, `concept/art/raw/s02_kit.png`, `concept/two_maps/art/war_camp.png`, plus the matching
slice-1 painting from `concept/art/raw/`. Codex's own notes per batch are in `<batch>/DONE.md`.

Metrics: `tools/look_metrics.py` on every image. All eleven landmark views meet the outdoor targets of CALIBRATION.md
(mean 34-46, 51-74 % dark, saturation 0.54-0.75, sky R/GB 2.1-2.8); Glassfall's mean of 33.8 is just under 36.
Indoors, the misses are noted per image below (target: mean 26-46, at least 55 % dark, darkest cell at most 24).

## Contact sheets

| Batch | Sheet |
| --- | --- |
| Overhead map | `map/contact_sheet.jpg` (labelled layout left, painting right) |
| Landmarks, Cinder lowlands | `landmarks_a/contact_sheet.jpg` |
| Landmarks, middle and Creepmire | `landmarks_b/contact_sheet.jpg` |
| Landmarks, Creepmire and east | `landmarks_c/contact_sheet.jpg` |
| D04 Spawning Pits | `d04/contact_sheet.jpg` |
| D06 The Gullet | `d06/contact_sheet.jpg` |
| D07 Ossuary of the Eaten | `d07_v2/contact_sheet.jpg` (first attempt `d07/contact_sheet.jpg`) |
| Hall of Sins wings | `hall_a/contact_sheet.jpg`, `hall_b/contact_sheet.jpg` |
| Material boards | `materials/contact_sheet.jpg` |

## 1. Overhead map

| Image | File | Targets | How it is built |
| --- | --- | --- | --- |
| Kreegfall atlas | `map/kreegfall_atlas.png` | The whole map, north up, cells 12-148 of the 160 grid | Composition reference `map/layout_render.png` drawn from design.py's MAP by `map/render_layout.py` (`layout_labelled.png` has names). The painting keeps every position: K9 reads it for terrain tints, edge shapes and landmark footprints. |

## 2. Landmarks (eye height, 1536x1024)

| Image | File | Camera | How it is built |
| --- | --- | --- | --- |
| Gate Mesa | `landmarks_a/l01_gate_mesa.png` | From the gate ring on Gate Mesa (33, 120) looking ENE over the lowlands | Basalt table as a raised terrain block with a sheer cliff to the lava sea; the ring a torus BModel on a plinth; the road a ramp. Weak point: the mesa does not read as 25 m high and Ashgate sits too close; build the height from the layout, not this picture. |
| Fallen Pod | `landmarks_a/l02_fallen_pod.png` | From the crater rim (56, 102) looking south into it | Terrain bowl with a rubble ramp; the pod a split hull BModel (chitin plates) with an emissive flesh interior; lava ring as an emissive terrain crack texture. |
| Ashgate square | `landmarks_a/l03_ashgate_square.png` | Inside the camp, square centre (76, 94) looking north | Well of Fury prop (K6 ichor well, scaled), brood domes and kennel hall as rib-and-membrane BModels, crucible chimney a flared chitin tower, tusk palisade as repeated tusk props, seven cask props. |
| Strike Field | `landmarks_a/l04_strike_field.png` | On the shore road (100, 116) looking east | Crater bowls in the heightmap with emissive centres, two cold pod husks, Furnace Well prop on the shore, an island rock BModel in the lava sea with a chest. |
| Glassfall | `landmarks_b/l05_glassfall.png` | South edge of Glassfall (38, 88) looking north | Obsidian shards as 4-8-face prism decorations (glossy material), the Glass Wall as cliff terrain plus faceted BModel facing, Ashjaw's den a rib-framed cave mouth. Sparser than "a forest": place more shards than shown. |
| The Derelict | `landmarks_b/l06_derelict.png` | Approach road (114, 90) looking east to the Rift | Hull as a panelled BModel overhanging the rift edge; flesh-creep as a draped mesh and terrain texture; casks and brazier as props. One of the clearest targets. |
| Hall of Sins | `landmarks_b/l07_hall_of_sins.png` | Forecourt, road from Ashgate (81, 77) looking north | Front gable, jaw door, steps, moat and rib bridge as BModels; nave ribs repeated; four horn spires. Shows the front as a broad symmetric facade: the L plan and the side wing are not visible, so K8 takes the L from K3's plan. |
| Ichor Mere | `landmarks_b/l08_ichor_mere.png` | South shore (76, 50) looking north | Ichor liquid tile in a terrain hollow; sinew bridge as a BModel deck on bone struts; the fossil as repeated rib arches and a skull BModel with a doorway; fount prop on the far shore. |
| Clutch Fields | `landmarks_c/l09_clutch_fields.png` | From the road (112, 58) looking north | Creep terrain texture with vein decals; egg-pod cluster props in rows with lanes; the D04 mound a chitin BModel with an iris door; Brood Well prop. Fewer pods than "hundreds": place more clusters. |
| Brimstone Gap fort | `landmarks_c/l10_gap_fort.png` | Approach road in the canyon (124, 44) looking NE | Canyon walls as terrain cliffs; curtain wall, two horn towers and the jaw gate as one BModel set; sulphur crust as a ground texture. The strongest silhouette of the set. |
| Rift edge | `landmarks_c/l11_rift_edge.png` | On the lip (130, 70) looking east across the Rift | Lip as cracked basalt terrain ending in a cliff; chasm walls in the rim; lava river far below; snapped sinew cable as a prop; the Derelict on the left. |

## 3. Dungeon key rooms (interior, eye height)

| Image | File | Room | How it is built |
| --- | --- | --- | --- |
| D04 descent | `d04/d04_a_descent.png` | Entry ramp from the Clutch Fields | A sloped corridor sector, girder pilasters as recessed faces, egg niches as wall alcoves with a pod sprite or model, lava trough a sunken liquid strip, iris door at the end. |
| D04 spawning hall | `d04/d04_b_spawning_hall.png` | Main hall, four pits | Square hall, four octagonal sunken liquid sectors with pod clusters, cross walkways at floor level, rear gallery ledge plus stair. Corners too bright (darkest cell 29): light it darker than the picture. |
| D04 brood nest | `d04/d04_c_brood_nest.png` | Boss room (Brood Mother) | Round room with a ribbed dome, central raised-rim pool, ring of tusk props, hanging egg sacs as decorations, rear dais. |
| D06 throat | `d06/d06_a_throat.png` | The long breathing passage | Octagonal corridor of flat flesh faces, rib rings every 3 m, raised chitin walkway, bile trough along one side, sphincter door. |
| D06 stomach | `d06/d06_b_stomach.png` | The bile hall | Bile liquid floor, causeway and raised platforms as sectors, rib bridges, tooth props at the rim. Brighter than the target (mean 47): the bile glow should pool, not fill. |
| D06 maw chamber | `d06/d06_c_maw_chamber.png` | Boss room (Gullet Maw) | Round room; the Maw a toothed ring and flesh iris on the far wall (face textures plus tooth props); Black Ichor Pool as a rimmed liquid sector; horn braziers. |
| D07 skull hall | `d07_v2/d07_a_skull_hall.png` | Entrance inside the skull | Bone vault, emissive eye sockets, jaw door, gallery ramp, rib bridge over ichor (D07 note below). |
| D07 ossuary nave | `d07_v2/d07_b_ossuary_nave.png` | The long hall of skull niches | Three tiers of skull alcoves, upper walkway, central ichor trough, jaw door at the end. |
| D07 Ward chamber | `d07_v2/d07_c_ward_chamber.png` | Ward II and the Tyrant's throne | Caged Heart on a stepped dais, empty bone throne, rimmed black pool, wall niches with lamps. |
| Gallery Ring | `hall_a/h01_gallery_ring.png` | Hall of Sins nave from the upper gallery | Two gallery levels as sectors along both nave walls, horn-pillar arcades, bone railings, brazier line to the altar. Extends the slice-1 nave. |
| Pyre Chapel | `hall_a/h02_pyre_chapel.png` | One of the four side chapels | 10 m square room, stepped dais, large horn-brazier prop with fire, two empty guardian pedestals, membrane panel framed by horns. |
| Catacombs | `hall_a/h03_catacombs.png` | Lower level crossing with the Black Ichor Pool | Low corridors with three tiers of burial niches (alcove faces with bone decorations), square vault, rimmed black pool. Slightly darker than the target mean (25.2); fine for a crypt. |
| Brood Cloister | `hall_b/h04_brood_cloister.png` | Court open to the sky | Arcade of rib arches round a court whose ceiling is the sky (a sky-textured or open sector; check the BLV renderer, K3/K5 decide); pod beds as raised flesh-floored sectors with pod props. |
| Sanctum | `hall_b/h05_sanctum.png` | Final boss room, the Sin-Harvester | Round rib-domed room, altar dais with a glowing ring channel, braziers; the Sin-Harvester as the target for K7 (four arms, two blades, horn crown, chitin mantle). He stands on the dais rather than behind it. |
| Archive of the Eaten | `hall_b/h06_archive.png` | Implant cradles, where Implants is learned | Long rib-vaulted hall; cradles as pale Ancient capsule props in chitin rack frames, a lit cradle on a plinth at the end; ichor channels along the walls. |

**D07 note.** The first attempt (`d07/`) was lit evenly like daylight, with plastic untextured faces, and drew the Ward
Heart as a heart symbol (d07_b measured mean 50, darkest cell 30). It was regenerated once as `d07_v2/` with the light
restricted to the channels, lamps and the Heart, textured bone and chitin, and a crystal organ for the Heart.
The second attempt is the target: textured, lit from below, the Heart an anatomical crystal organ (darkest cells 9-10,
means 22.7-30.7; the skull hall is a little darker than the 26 floor, which suits a crypt). How it is built: the skull
hall is a vault of bone-textured faces with two emissive eye-socket faces, a ramp to a gallery and a rib-bridge prop
over an ichor trough; the nave is two long walls of square skull alcoves (skull props, small lamp lights) with an upper
walkway and a central ichor trough; the Ward chamber is a round room with the caged Heart on a stepped dais, the
bone throne and a rimmed black pool.

## 4. Material boards

| Image | File | Targets | How it is built |
| --- | --- | --- | --- |
| Terrain board | `materials/m01_terrain_board.png` | Six ground tiles: charcoal ash, basalt, ember crust, creep, ichor shore, glass shards | Each swatch is a starting point for a tiled terrain material (K9 / `tools/terrain_materials.py`); ember crust needs an emissive mask from its cracks. |
| Dungeon wall | `materials/m02_dungeon_wall.png` | The face set on one wall: triangle chitin, girder-framed membrane, bone rib, bone plate with niches, iris door, lava channel, triangle floor | A face-texture reference for K5 and the BLV builders; each bay is one face texture. |

## Regenerations

- D07 (all three rooms): regenerated once, reason above.
- No other image showed a box, daylight, blue sky, people, text or an unbuildable shape. The weak points are noted
  in the tables (Gate Mesa's height, the Hall of Sins' L, Glassfall and the Clutch Fields' density, two bright rooms).
