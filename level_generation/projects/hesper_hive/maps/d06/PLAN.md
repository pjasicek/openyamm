# D06 The Gullet (`hh_d06.blv`, map 9216): plan

Lane K3, 2026-11-25. Build source for `maps/d06/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "The inside
of a colossal living burrower the Kreegan nest in. Ribbed throat tunnels, acid pools and tooth ridges. Iris doors close
behind you." Fight: the Gullet Maw, a stationary heart-mouth with tentacles, shielded until its four ganglia are cut;
the organism swallows (camera shake) each time one dies. Reward: Acidproof Hide. Directive "Cut out the Gullet".
Entrance: the Gullet's mouth in the Rib Forest (Kreegfall cell 44, 36).

![plan](plan.png)

## Purpose and size

- **Size class M.** Target 30-45 minutes.
- <!-- stats -->
28 rooms (2 secret), 31 links; footprint 7,488 × 10,240 units; floor area 30.1 million square units; floor heights -1536, -1376, -1216, -1152, -768, -384, 0.
<!-- /stats -->
- Three walking levels: the mouth (0), the throat with its two lobes (-384), the gut (-1152); the intestine falls on to
  -1536.
- **The shape:** the body lies south to north. A throat runs from the Lips to the Pharynx; from there the Windpipe
  (west) and the Salivary Duct (east) lead to the two front lobes, and the Esophagus goes straight on down to the
  Cardia. Behind the front lobes long ribbed stairs (Bronchus, Gland Duct) go down to the two nerve nodes beside the
  Stomach; behind the nodes lie the Liver and the Gall Bladder with the other two ganglia.
- **Loops:** Pharynx → Windpipe → Lung → Bronchus → West Node → Liver → Hepatic Duct → Stomach, and the same on the
  east. The two nerve sphincters (W, E) open from the Stomach's side only after their ganglion dies, as shortcuts.
- **Vertical moments:** the Cardia's floor opens and swallows the party into the Stomach (a 384 drop, one way); the two
  24-step ribbed stairs down to the nodes; the intestine coiling down to the hoard.
- **Secrets:** the Air Sac (west of the Lung) and the Diverticulum (off the coil).
- **No softlock:** a party that drops into the Stomach leaves by the Hepatic or Bile Duct (always open) and the lobes.

## Themes

`hh_fleshcm` is lane K5's calm flesh (art `hh_flesh_calm`, installed 2026-11-25). Ribs are `beams` of `hh_bone`
across the throat rooms every 256 (width 64, depth 48, 32 under the ceiling); where a room slopes, its ribs follow
the ceiling.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `maw` | `hh_fleshwl`, `rough: {step: 128, depth: 48}` | band 128 `hh_bone` (gums) | `hh_fleshfl` | `hh_skin` | (exit only) / `hh_horn` |
| `throat` | `hh_fleshcm` | band 64 `hh_fleshwl`; ends 32 `hh_bone` | `hh_fleshfl` | `hh_skin` + bone ribs | `hh_iris` / `hh_bone` |
| `lung` | `hh_skin` | band 96 `hh_fleshcm` | `hh_fleshfl` | `hh_skin` | `hh_iris` / `hh_bone` |
| `acid` | `hh_fleshcm` | band 192 `hh_basraw` (etched rock where the acid splashes) | `hh_fleshfl`, acid `7slimywtr` (liquid) | `hh_skin` | `hh_iris` / `hh_bone` |
| `gut` | `hh_fleshwl` (the busy flesh suits the gut) | band 96 `hh_basraw`; ends 64 `hh_chitpan` (Kreegan bracing) | `hh_fleshfl` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |
| `nerve` | `hh_skin` | band 64 `hh_chitgir` | `hh_fleshfl` | `hh_fleshwl` | `hh_iris` / `hh_chitgir` |
| `membrane` | `hh_skin` | none | `hh_fleshfl` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |

Mist (scene `mist`, devdocs/MIST.md): a green acid volume over the Salivary Gland's pool and the Stomach's bile
(top 96 over it), a faint maroon ground mist in the Lung.

K2's paintings (`concept/kreegfall_art/d06/`) set the mix: polished triangle-tiled chitin walkways (`hh_chitfl`)
over flesh, chitin pilasters framing flesh panels, pale bone rib rings every few metres, yellow-green bile as the
main light. Walkway and platform tops use `hh_chitfl`; the bile is `7slimywtr` tinted by the liquid table.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:lips` | The Lips | 1536 × 832 | 0 | 320 | maw | Arrival; exit in the south wall. Cave walls (rough 128/48). Four tooth ridges: horn pillars rect(x-48, 160, x+48, 256) at x = -576, -320, 320, 576. 2 Kreegan Overseers (placed, guard post) and 2 fire bowls by the exit (600, orange). |
| 2 | `room:tongue` | Tongue Ramp | 448 × 1280 | 0 → -384 (n) | 320 | throat | Ramp down to the north (no steps); ceiling slopes with it (ceiling_slope to -64). Ribs: bone beams across every 256. Unlit. |
| 3 | `room:pharynx` | The Pharynx | 1300 × 1300 | -384 | 256 | throat | Junction. Dome (ceiling level 448, top_scale 0.4), membrane ceiling. 1 Brood pack (slot 1), 1 Overseer (placed). 2 fire bowls (600). The breath is loudest here (sound hh_amb_gullet, radius 3000). |
| 4 | `room:windpipe` | Windpipe | 918 × 416 | -384 | -64 | throat | Ribbed tunnel west (bone beams every 256). 1 crawler pack (slot 2). Unlit. |
| 5 | `room:lung` | The Lung | 1760 × 2304 | -384 | 256 | lung | Spongy chamber: five alveolus pillars (rock-island outlines, 8-gon r 192) at (-2900, 2400), (-2200, 2500), (-2600, 3150), (-3000, 3800), (-2050, 3700). 2 Bile Bloats (slot 3) and 1 Brood pack (slot 1). Hoard Gizzard (treasure 5) at (-3200, 2100). 3 glow sacs (K6 prop, 450, pale [255, 150, 150]). The Air Sac's secret leaf is in the west wall. |
| 6 | `room:air_sac` | Air Sac *(secret)* | 608 × 576 | -384 | -64 | membrane | Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 3,000 gold). 1 glow sac (400). |
| 7 | `room:sal_duct` | Salivary Duct | 918 × 416 | -384 | -64 | throat | Ribbed tunnel east. 1 crawler pack (slot 2). Unlit. |
| 8 | `room:gland` | Salivary Gland | 1760 × 2304 | -384 | 256 | acid | Acid pool: sunken level rect(1888, 2176, 3136, 3968) at -448, acid (7slimywtr, liquid; 10 Body damage every 2 s while in it), green mist volume over it. Bone causeway (platform rect(1888, 2960, 2368, 3088), rise 64) to an island (platform rect(2368, 2880, 2656, 3168), rise 64): ichor cask (Accuracy, cold blue) and Hoard Gizzard (treasure 6). 2 crawler packs (slot 2) on the rim. Lights: the acid (2 at height -420, 900, [150, 255, 90], pulse). |
| 9 | `room:esophagus` | Esophagus | 448 × 1536 | -384 → -768 (n) | -64 | throat | Painting d06_a. Build as a path room [[0, 3124], [0, 4660]] with the octagonal section given under Paint targets, falling to -768 (slope {to: -768}); square ends. Floor bile with a raised chitin walkway (platform 192 wide, rise 32) down the middle; bone rib rings every 256 (decorations or beams at the square ends only). Iris at its south end closes 4 s after the party passes (opens again from either side). 1 Brood pack. Lights: the bile (2, height -40 over the floor, 600, [200, 230, 60]). |
| 10 | `room:cardia` | Cardia | 768 × 768 | -768 | -384 | membrane | The sphincter: a hole in the floor (8-gon r 192 at the centre) drops to the Swallow Shaft. Text on stepping to its rim: "The floor ripples and opens. The Gullet wants to swallow." 1 glow sac (400). |
| 11 | `room:shaft` | Swallow Shaft | 576 × 672 | -1152 | -800 | membrane | Under the Cardia (its floor is this room's roof). The party lands here (384 drop, no damage) and walks north into the Stomach. |
| 12 | `room:stomach` | The Stomach **(boss)** | 2816 × 2304 | -1216 | 128 | gut | Paintings d06_b (the bile hall) and d06_c (the Maw on the far wall). Dome (ceiling level 512 over rect(-960, 5940, 960, 7348), top_scale 0.4), bone ribs E-W every 384. Floor: bile (7slimywtr, liquid; 10 Body every 2 s in it) at -1216. Walkable levels at -1152: the south landing rect(-576, 5492, 576, 6100), the causeway rect(-192, 6100, 192, 7000), the north ledge (the stomach north of y 7000), the west and east platforms rect(-1408, 5972, -832, 6968) and rect(832, 5972, 1408, 6968). Rib bridges (floating platforms, base -1184, rise 32, bone arches under them) rect(-832, 6436, -192, 6564) and rect(192, 6436, 832, 6564). Tooth props (K6) along the platform edges. The Gullet Maw (boss, group 60, immobile) at (0, 7600) against the north wall, framed by a toothed ring (horn panels round a flesh iris, as d06_c) 1024 across. Lights: the Maw's throat (height 160, 1500, [255, 40, 30], pulse 0.3), the bile (4 at height -1190, 700, [200, 230, 60], pulse 0.2), 2 horn fire bowls on the north ledge (600). |
| 13 | `room:bronchus` | Bronchus | 320 × 1256 | -384 → -1152 (n) | -64 | throat | 24 steps of 32 down to the north; ceiling slopes to -832. 1 Brood pack (slot 1). |
| 14 | `room:node_w` | West Nerve Node | 1112 × 1112 | -1152 | -640 | nerve | Ganglion W (HH Ganglion, group 61) hangs from the roof at the centre; pulsing violet light (700, [190, 80, 255], pulse 1.2) from it, off when it dies. 1 Brood pack guards it. |
| 15 | `room:nerve_w` | West Nerve | 608 × 256 | -1152 | -864 | nerve | Short nerve tunnel; a sphincter iris at its stomach end, shut until Ganglion W dies. |
| 16 | `room:liver_duct` | Hepatic Duct | 352 × 256 | -1152 | -896 | throat | Open both ways: the way out of the Stomach for a party that dropped in. |
| 17 | `room:liver` | Liver Lobe | 1632 × 1312 | -1152 | -512 | gut | Dark red lobe. Ichor cask (Might, blood red). Hoard Gizzard (treasure 6). 2 Bile Bloats (slot 3), 1 crawler pack (slot 2). 2 glow sacs (500). |
| 18 | `room:liver_node` | Liver Node | 640 × 512 | -1152 | -640 | nerve | Ganglion NW (group 62), violet light (600, pulse). |
| 19 | `room:gland_duct` | Gland Duct | 320 × 1256 | -384 → -1152 (n) | -64 | throat | 24 steps of 32 down to the north; ceiling slopes to -832. |
| 20 | `room:node_e` | East Nerve Node | 1112 × 1112 | -1152 | -640 | nerve | Ganglion E (group 63), violet light (700, pulse). 1 crawler pack guards it. |
| 21 | `room:nerve_e` | East Nerve | 608 × 256 | -1152 | -864 | nerve | Sphincter iris at its stomach end, shut until Ganglion E dies. |
| 22 | `room:gall_duct` | Bile Duct | 352 × 256 | -1152 | -896 | throat | Open both ways. |
| 23 | `room:gall` | Gall Bladder | 1632 × 1312 | -1152 | -384 | gut | The Black Ichor Pool: sunken level 12-gon r 384 at (2640, 7344), floor -1216, black ichor (liquid), the pool-rim prop (K6) round it; click: Hive Sight + a brood wave. Hoard Gizzard (treasure 6). 2 Bile Bloats (slot 3). Light: the pool's own sickly glow (height -1100, 900, [120, 200, 60], pulse 0.15). |
| 24 | `room:gall_node` | Gall Node | 640 × 512 | -1152 | -640 | nerve | Ganglion NE (group 64), violet light (600, pulse). |
| 25 | `room:pylorus` | Pylorus | 384 × 384 | -1152 | -832 | membrane | Iris sealed until the Maw dies ("The Pylorus is clenched shut."). |
| 26 | `room:coil` | Intestine Coil | 2496 × 1100 | -1152 → -1536 (along path) | -832 | throat | Path room [[640, 8244], [640, 9216], [-1600, 9216], [-1600, 8800]], width 256, bend_radius 256, floor falls along the path to -1536 (slope {to: -1536}); square ends. Section tunnel (the Hive's: outline [[-96, 0], [96, 0], [128, 96], [96, 320], [-96, 320], [-128, 96]]) if the side doorway to the Diverticulum is allowed on that stretch; else a plain path. 2 crawler packs. Unlit except 2 glow sacs. |
| 27 | `room:divert` | Diverticulum *(secret)* | 576 × 480 | -1376 | -1056 | membrane | Secret pouch off the coil. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items). |
| 28 | `room:hoard` | Swallowed Hoard | 896 × 640 | -1536 | -1088 | gut | What the Gullet could not digest: an eaten adventuring party's gear. War Coffer (treasure 6, 4 items, 8,000 gold) and a Spoils Cage (treasure 6). The Spit Vent: a plate rect(-1728, 8256, -1472, 8448) that throws the party back to the Lips (teleport to (0, 200, 0), facing south) once the Maw is dead. 1 glow sac (500). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-768, -384], [768, -384], [704, 256], [256, 448], [-256, 448], [-704, 256]]` |
| 2 | `[[-224, 480], [224, 480], [224, 1760], [-224, 1760]]` |
| 3 | `ngon((0, 2442), 704, 8)` |
| 4 | `[[-1600, 2234], [-682, 2234], [-682, 2650], [-1600, 2650]]` |
| 5 | `[[-3392, 1920], [-1632, 1920], [-1632, 4224], [-3392, 4224]]` |
| 6 | `[[-4032, 2560], [-3424, 2560], [-3424, 3136], [-4032, 3136]]` |
| 7 | `[[682, 2234], [1600, 2234], [1600, 2650], [682, 2650]]` |
| 8 | `[[1632, 1920], [3392, 1920], [3392, 4224], [1632, 4224]]` |
| 9 | `[[-224, 3124], [224, 3124], [224, 4660], [-224, 4660]]` |
| 10 | `ngon((0, 5076), 416, 8)` |
| 11 | `[[-288, 4788], [288, 4788], [288, 5460], [-288, 5460]]` |
| 12 | `[[-960, 5492], [960, 5492], [1408, 5940], [1408, 7348], [960, 7796], [-960, 7796], [-1408, 7348], [-1408, 5940]]` |
| 13 | `[[-2796, 4256], [-2476, 4256], [-2476, 5512], [-2796, 5512]]` |
| 14 | `ngon((-2636, 6100), 576, 12)` |
| 15 | `[[-2048, 5972], [-1440, 5972], [-1440, 6228], [-2048, 6228]]` |
| 16 | `[[-1792, 7060], [-1440, 7060], [-1440, 7316], [-1792, 7316]]` |
| 17 | `[[-3456, 6688], [-1824, 6688], [-1824, 8000], [-3456, 8000]]` |
| 18 | `[[-2960, 8032], [-2320, 8032], [-2320, 8544], [-2960, 8544]]` |
| 19 | `[[2476, 4256], [2796, 4256], [2796, 5512], [2476, 5512]]` |
| 20 | `ngon((2636, 6100), 576, 12)` |
| 21 | `[[1440, 5972], [2048, 5972], [2048, 6228], [1440, 6228]]` |
| 22 | `[[1440, 7060], [1792, 7060], [1792, 7316], [1440, 7316]]` |
| 23 | `[[1824, 6688], [3456, 6688], [3456, 8000], [1824, 8000]]` |
| 24 | `[[2320, 8032], [2960, 8032], [2960, 8544], [2320, 8544]]` |
| 25 | `[[448, 7828], [832, 7828], [832, 8212], [448, 8212]]` |
| 26 | `path [[640, 8244], [640, 9216], [-1600, 9216], [-1600, 8800]], width 256` |
| 27 | `[[-1088, 9376], [-512, 9376], [-512, 9856], [-1088, 9856]]` |
| 28 | `[[-2048, 8128], [-1152, 8128], [-1152, 8768], [-2048, 8768]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 The Lips | 2 Tongue Ramp | opening **critical** | 256 | 0, 464 |  |
| 2 Tongue Ramp | 3 The Pharynx | opening **critical** | 256 | 0, 1776 |  |
| 3 The Pharynx | 4 Windpipe | opening | 256 | -666, 2442 |  |
| 4 Windpipe | 5 The Lung | opening | 256 | -1616, 2442 |  |
| 5 The Lung | 6 Air Sac | secret door | 192 | -3408, 2848 | Soft flesh leaf; perception 15. |
| 3 The Pharynx | 7 Salivary Duct | opening | 256 | 666, 2442 |  |
| 7 Salivary Duct | 8 Salivary Gland | opening | 256 | 1616, 2442 |  |
| 3 The Pharynx | 9 Esophagus | iris door **critical** | 256 | 0, 3108 | Closes behind the party (auto 4 s). |
| 9 Esophagus | 10 Cardia | opening **critical** | 256 | 0, 4676 |  |
| 10 Cardia | 11 Swallow Shaft | hole in the floor (one way down) **critical** | 0 | 0, 5076 | Hole 8-gon r 192 in the Cardia floor; one way down. |
| 11 Swallow Shaft | 12 The Stomach | opening **critical** | 288 | 0, 5476 |  |
| 5 The Lung | 13 Bronchus | opening | 256 | -2636, 4240 |  |
| 13 Bronchus | 14 West Nerve Node | opening | 224 | -2636, 5528 |  |
| 14 West Nerve Node | 15 West Nerve | opening | 224 | -2064, 6100 |  |
| 15 West Nerve | 12 The Stomach | gate (lever or event) | 224 | -1424, 6100 | Sphincter: opens when Ganglion W dies. |
| 14 West Nerve Node | 17 Liver Lobe | opening | 224 | -2636, 6672 |  |
| 17 Liver Lobe | 16 Hepatic Duct | opening | 224 | -1808, 7188 |  |
| 16 Hepatic Duct | 12 The Stomach | opening | 224 | -1424, 7188 |  |
| 17 Liver Lobe | 18 Liver Node | opening | 224 | -2640, 8016 |  |
| 8 Salivary Gland | 19 Gland Duct | opening | 256 | 2636, 4240 |  |
| 19 Gland Duct | 20 East Nerve Node | opening | 224 | 2636, 5528 |  |
| 20 East Nerve Node | 21 East Nerve | opening | 224 | 2064, 6100 |  |
| 21 East Nerve | 12 The Stomach | gate (lever or event) | 224 | 1424, 6100 | Sphincter: opens when Ganglion E dies. |
| 20 East Nerve Node | 23 Gall Bladder | opening | 224 | 2636, 6672 |  |
| 23 Gall Bladder | 22 Bile Duct | opening | 224 | 1808, 7188 |  |
| 22 Bile Duct | 12 The Stomach | opening | 224 | 1424, 7188 |  |
| 23 Gall Bladder | 24 Gall Node | opening | 224 | 2640, 8016 |  |
| 12 The Stomach | 25 Pylorus | sealed until the boss dies **critical** | 256 | 640, 7812 | Iris in the north wall east of the Maw (along 0.83); opens when the Maw (group 60) dies. |
| 25 Pylorus | 26 Intestine Coil | opening **critical** | 256 | 640, 8228 | The coil's square start. |
| 26 Intestine Coil | 27 Diverticulum | secret door | 192 | -800, 9360 | Side doorway in the coil's north wall; perception 15. |
| 26 Intestine Coil | 28 Swallowed Hoard | opening **critical** | 256 | -1312, 8928 | The coil's square end. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Lips → 2 Tongue → 3 Pharynx → (iris) 9 Esophagus → 10 Cardia ⇓ 11 Shaft → 12 Stomach (landing, causeway, north ledge) → (sealed) 25 Pylorus → 26 Coil → 28 Hoard**
3 ↔ 4 Windpipe ↔ 5 Lung ↔ (secret) 6 Air Sac;  5 ↔ 13 Bronchus ↔ 14 West Node ↔ 15 West Nerve ↔ (gate) 12
14 ↔ 17 Liver ↔ 18 Liver Node;  17 ↔ 16 Hepatic Duct ↔ 12
3 ↔ 7 Salivary Duct ↔ 8 Gland ↔ 19 Gland Duct ↔ 20 East Node ↔ 21 East Nerve ↔ (gate) 12
20 ↔ 23 Gall Bladder ↔ 24 Gall Node;  23 ↔ 22 Bile Duct ↔ 12
26 ↔ (secret) 27 Diverticulum
```

## Monsters

Map slots: slot 1 `HH Brood` tier 3, 3-5, weight 45; slot 2 `HH Crawler` tier 3, 2-4, weight 40; slot 3 `HH Bile
Bloat` tier 2, 1-2, weight 15. Placed: three Kreegan Overseers (Lips, Pharynx), the four ganglia, the Maw.

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Bile Bloat` A/B/C | floating flesh sac | 55 / 65 / 75 | drifts at the party, bursts into a poison cloud on death (Body damage in 384); kill at range |
| `HH Ganglion` | stationary nerve knot hanging from the roof | 70, hp ×3 | no attack; the Maw's shield links (shields.yml, like the Custodian's drones) |
| `HH Gullet Maw` (boss) | heart-mouth with tentacles, immobile | 105, hp ×6, xp ×6 | tentacle melee (reach 400) and acid spit; shield 4 × 25 % from the ganglia |

About 70 monsters when the map fills (16 spawn markers, 3 Overseers, 4 ganglia, the Maw), plus regurgitated crawlers.

## The boss: the Gullet Maw, step by step

1. **Swallowed.** Stepping onto the Cardia's rim: "The floor ripples and opens. The Gullet wants to swallow." The
   party drops into the Swallow Shaft and walks out onto the Stomach's south landing (step event on the landing,
   once): "Across the bile, the Gullet Maw gapes in the far wall. Four nerves pulse into it from the walls." Sets
   `in_stomach`. The causeway runs straight at the Maw; the side platforms and rib bridges are the ways round.
2. **Shielded.** The Maw is immune while a ganglion lives (lane W: `shields.yml` links its shield to groups 61-64,
   each worth a quarter, as the Custodian's to his drones). Hits show the shield. Its tentacles reach 400 from the
   north wall (the north ledge is its reach); its acid spit reaches the whole hall. Falling into the bile costs 10
   Body every 2 s; the bridges' ends and the landing have flights back up (one at each, 64 rise).
3. **Feeding.** Every 15 s while `in_stomach` is set and the Maw lives, each living ganglion makes the Maw retch up one
   Acid Crawler onto the north ledge (`evt:retch_<k>`, condition that ganglion alive, `summon {slot: 2, count: 1,
   group: 65}`). Four living ganglia: four crawlers each time. The party learns to leave and cut the nerves.
4. **Cutting the nerves.** The party leaves by a duct (the nerve sphincters are shut), climbs through a lobe and finds
   each ganglion in its node. Each death (`evt:ganglion_<k>_dead`, timer 2 s, once): camera shake (0.8 for 1.2 s),
   text "The Gullet convulses and swallows. (n of 4)", the ganglion's violet light goes out; for W and E the nerve
   sphincter into the Stomach opens, so the way back is short.
5. **Exposed.** With all four dead the shield is gone (text "The Maw's shield is gone. It is only meat now.") and the
   retching stops. The Maw dies to steady damage; stay out of tentacle reach.
6. **Death.** `evt:maw_dead` (timer 2 s, once, `kills: {group: 60}`): heavy shake (1.0 for 2 s), the throat light
   goes out, the Pylorus iris opens ("The Pylorus slackens."), the breathing stops (map variable `AmbientSound1` to
   the still loop). Lane W's kill hook completes Cut out the Gullet, sets `d06_cleared` (120036) and pays the
   Acidproof Hide. The Spit Vent in the Hoard now works.

## Wiring list

`evt:arrive` (load, once: "The Gullet. It breathes. Every breath smells of acid."), `evt:exit`, `evt:breath` (timer
20 s while the Maw lives: shake 0.15 for 1.5 s, the exhale sound), `evt:cardia_rim` (step on the Cardia, text),
`evt:enter_stomach`, `evt:retch_1..4`, `evt:ganglion_1..4_dead`, `evt:maw_dead`, `evt:pylorus` (locked text),
`evt:nerve_w` / `evt:nerve_e` (locked text "The sphincter is clenched. Something in the walls keeps it shut."),
`evt:acid_on/off/acid` for the Gland pool and the Stomach's bile (10 Body every 2 s while in them), `evt:spit_vent`
(step on the plate, condition Maw dead: teleport to the Lips, text "The Gullet heaves and spits you out."),
`evt:black_pool` (click: lane W's `Hesper.blackIchorPool()`, once a day), chests, the four casks
(`Hesper.drinkCask('luck' | 'accuracy' | 'might' | 'speed')`).

Doors: `door:esophagus` (iris, `auto_close_seconds: 4`, opens both ways), `door:nerve_w`, `door:nerve_e` (iris,
locked until their ganglion dies), `door:pylorus` (iris, sealed), `door:air_sac`, `door:divert` (`secret: true`,
the room's flesh surface).

## Directive hooks

- **Cut out the Gullet** (W, new): `when: {killed: [gullet_maw]}`, items Acidproof Hide, sets `d06_cleared` 120036.
- Black Ichor Pool: `Hesper.blackIchorPool()` (W/K10): Hive Sight (every monster on the minimap for 2 hours) and a
  brood wave of 6-8 `HH Brood` summoned round the party; once a day.

## Paint targets (lane K2)

K2 has painted three (`d06_a-c`); the builder blocks out their rooms from these cameras:

1. **d06_a, the throat** = the Esophagus (9): from its iris at (0, 3200, -384 + eye) looking north. To match it the
   Esophagus is a section tunnel (octagonal: `outline [[-160, 0], [160, 0], [224, 96], [224, 256], [160, 352],
   [-160, 352], [-224, 256], [-224, 96]]`) on its path [[0, 3124], [0, 4660]] falling to -768, its floor bile with a
   raised chitin walkway (platform 192 wide, rise 32) down the middle, bone rib rings every 256, the Cardia's
   sphincter at the end.
2. **d06_b, the bile hall** = the Stomach (12) from the south landing at (0, 5700, -1152 + eye) looking north along
   the causeway: the side platforms and rib bridges, tooth props on the rims.
3. **d06_c, the Maw chamber** = the Stomach's north end from the causeway's north end at (0, 6900, -1152 + eye):
   the toothed ring and flesh iris in the far wall, horn fire bowls. The painting also puts the Black Ichor Pool
   in front of the Maw; the plan keeps it in the Gall Bladder (23), away from the boss, so the pool's brood wave never
   lands in the fight. The Lung (5) is worth a fourth painting from (-1700, 2442, -384 + eye) looking west.

## Requests and open questions

- **W:** map row 9216, the slots, `HH Bile Bloat`, `HH Ganglion`, `HH Gullet Maw`, the shield links, the Directive,
  the cask and pool hooks. **K7:** Bile Bloat, ganglion, the Maw. **K6:** `hh_glow_sac` (a hanging luminous membrane
  sac, the throat's only light source besides acid and the Kreegan's fire bowls), the Black Ichor Pool rim.
- **Taken without asking:** the ganglia are actors with a shield link (the concept's "hes_ganglion family" and the
  Custodian precedent), so no new engine work; the Cardia drop is the critical path but never the only way back.
