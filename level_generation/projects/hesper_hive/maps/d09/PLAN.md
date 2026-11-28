# D09 Hellwyrm Roost (`hh_d09.blv`, map 9219): plan

Lane K3b, 2026-11-25. Build source for `maps/d09/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "A lava cave
where demon dragons nest on high ledges beside lava falls. Optional and the hardest medium dungeon." Fight: the
Cinder Matriarch moves between ledges, and the ledges crumble under fire (destructibles), so the fight floor shrinks
as it goes on. Reward: Matriarch's Heartscale (artifact). Optional Directive "Slay the Matriarch". Entrance: a cave
mouth in the Wyrm cliffs under the Ashen Heights, facing south (map-2 cell (44, 32), concept/map2/design.py).

![plan](plan.png)

## Purpose and size

- **Size class M, optional, the hardest M** (H-72: the Shelf's top: Whelps 105, Drakes 115, the Elder 125, the Matriarch 140). Target
  30-45 minutes; nothing on the main line needs it.
- <!-- stats -->
23 rooms (2 secret), 25 links; footprint 8,736 × 9,216 units; floor area 38.9 million square units; floor heights -1280, -1024, -512, -256, 0.
<!-- /stats -->
- **Three walked levels round one hole:** the keepers' caves at the mouth (0), the Roost's rock at -512 with the
  warrens and the brood ledge above it (-256), the falls grotto under it (-1024); the lava lake (-1280) is the floor
  nobody wants.
- **The shape:** the cave runs west from the cliff. The keepers' camp (Harrowers who tame whelps for the Crown) fills
  the front caves; the Ember Gallery runs along the Roost's east wall with barred windows into it, so the party sees
  the Matriarch asleep on her crown ledge before it steps out. North of the Roost are the warrens and the brood
  ledge, south the falls grotto.
- **Loops:** Camp → Keepers' Watch → Pens Ramp → Taming Pens → Whelp Warrens → Warren Tunnel → Ember Gallery → Cinder
  Slope → Camp; Ember Gallery → Roost (shore) … crown ledge → Crown Passage → Brood Ledge → Warrens; Ember Gallery →
  Falls Descent → Falls Grotto → Slag Tunnel → Roost (lake floor).
- **Vertical moments:** the barred windows over the Roost; stepping out on the shore 768 above the lava; the rock
  bridges; a fall into the lake and the wade to the Slag Tunnel.
- **Secrets:** the Bone Cache (off the brood ledge) and the Obsidian Grotto (behind the westmost lava fall).
- **No softlock:** the shore, bridge b1, perch C and the crown ledge never crumble; the crown ledge (with the Hoard's
  door) is always reached on foot by the Crown Passage from the north, whatever has fallen; the lake always drains
  out through the Slag Tunnel.
- **Lava walk (H-59):** with Ember Skin the lake floor is harmless, but it leads only to the Slag Tunnel and the Falls
  Grotto (both open on foot anyway); the shore, perches, crown ledge and Hoard stand 768 above it with no ramp up.

## Themes

The painting (concept/site/art/d09_hellwyrm_roost.webp): columnar black basalt over lava falls, cracked crust
floors, bone nests with lava eggs, a Kreegan chitin-and-flesh arch on the way in. Caves would be one texture
top to bottom; the 45 % rule (lanes KD2) splits every cave wall into three bands: a glowing crust foot, rough basalt,
dressed (columnar) basalt above. The ramps are ramps, not steps (risers count as wall); the Crown Passage's 8 steps
get basalt side panels.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `cave` | `hh_basraw`, `rough: {step: 128, depth: 48}` | foot band 160 `hh_lavacrt` (glows); top band 192 `hh_basblk` | `hh_lavacrt` / `hh_basraw` | `hh_basraw` | - / `hh_basblk` |
| `camp` | `hh_basraw`, rough 128/48 | foot band 128 `hh_basblk`; Kreegan bracing: `hh_chitgir` frieze, `hh_chitpan` panels at the doorways (the painting's chitin arch) | `hh_basraw` | `hh_basraw` with `hh_chitgir` beams | `hh_skin` (hide flap) / `hh_chitgir` |
| `nest` | `hh_basraw`, rough 128/48 | foot band 160 `hh_bone` (the nests' rims); top band 128 `hh_basblk` | `hh_lavacrt`; nest hollows `hh_bone` | `hh_basraw` | - |
| `glass` | `hh_obsflr` (black glass) | foot band 128 `hh_basraw`; top band 192 `hh_basblk` | `hh_obsflr` | `hh_basraw` | - |
| `roost` | `hh_basblk` (columnar basalt piers every 384, `ngon_piers` style) with `hh_basraw` between | foot band 256 `hh_lavacrt` over the lake; lava falls as liquid wall panels (`lavatyl`) | lava `lavatyl` (the lake); levels and perches `hh_lavacrt` tops, `hh_basraw` sides; bridges `hh_basraw` with `hh_lavacrt` edges | `hh_basraw` with hanging basalt columns | bone door `hh_bone` / `hh_horn` |
| `hoard` | `hh_basblk` | band 96 `hh_bone`; ends 64 `hh_chitgir` | `hh_obsflr` | `hh_basraw` | - |

Mist (scene `mist`, devdocs/MIST.md): heat haze over the lake (top 160 over it) and the falls' channel; ember particles
rising off the lake.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:mouth` | Cave Mouth | 1280 × 896 | 0 | 640 | cave | Arrival; exit in the east wall to the Wyrm Cliffs. Black glass shards and wyrm-gnawed Kreegan armour (dressing). A wyrm skull half buried by the exit (K6 `hh_beast_skull` ×2). 1 Harrower pack (slot 2). Lights: daylight from the exit (the storm), 1 lava seam in the floor (rect(-900, -320, -700, 320), `hh_lavacrt` panel, 400). |
| 2 | `room:camp` | Keepers' Camp | 1312 × 1664 | 0 | 576 | camp | The wyrm keepers' camp: Harrowers who tame whelps for the Crown. Membrane tents (K6 `hh_brood_tent`, two), a horn palisade across the middle (props) with a gap. 2 Harrower packs (slot 2), 1 Blooded Harrower (HH Harrower B, placed, group 92). Hoard Gizzard (treasure 6). Lights: 3 fire bowls (600). |
| 3 | `room:slope` | Cinder Slope | 1248 × 512 | 0 → -512 (w) | 384 | cave | Ramp down to the west (no steps), ash and cinders; ceiling slopes with it. Unlit: the glow ahead. |
| 4 | `room:hub` | Ember Gallery | 640 × 3072 | -512 | 128 | cave | A long gallery along the Roost's east wall; three windows in its west wall (openings 384 wide, sill 96 over the floor, basalt bars) look into the Roost before the party enters it. A lava runnel along the east wall (sunken strip rect(-4032, -1536, -3936, 1536) at -544, lava). 1 Hellwyrm Whelp group (slot 1). Lights: the runnel (3 × 500), the Roost's glow through the windows. |
| 5 | `room:roost` | The Roost **(boss)** | 3072 × 4608 | -1280 | 1024 | roost | Painting d09 (the concept). A lava lake (floor -1280, `lavatyl`, lava damage) under walkable rock at -512: the east shore (level rect(-5248, -2304, -4608, 2304), never crumbles), the crown ledge along the west wall (level rect(-7680, -1600, -7040, 2304), never crumbles; the Hoard's bone door in the west wall at y 0) and three basalt perches (8-gon r 320 levels at -512): C (-5888, 0), N (-5888, 1152), S (-5888, -1152). Five rock bridges (floating platforms, base -544, rise 32, 256 wide, basalt arches under them): b1 shore→C rect(-5600, -128, -5248, 128), b2 C→N rect(-6016, 288, -5760, 864), b3 C→S rect(-6016, -864, -5760, -288), b4 N→crown rect(-7040, 1024, -6176, 1280), b5 S→crown rect(-7040, -1280, -6176, -1024). **Crumbling pieces** (scene `destructibles`, see the boss section): b2, b3, b4, b5, perch N, perch S. Never crumbling: the shore, b1, perch C, the crown ledge. Whelp nests (bone rings with lava eggs, K6) on perches N and S. Lava falls down the north and south walls into the lake (liquid wall panels, x -7040 … -6400). The Cinder Matriarch (HH Cinder Matriarch, group 90, flying, leash 1800 to (-6144, 0)) asleep on the crown ledge at (-7360, 600). Ceiling: rough rock with hanging basalt columns (horn-like stalactites in `hh_basblk`). Lights: the lake (6 at height -1250, 1200, [255, 100, 30], pulse 0.15), the falls (2 × 1000), the nest eggs (2 × 400, [255, 150, 60]). |
| 6 | `room:hoard` | Matriarch's Hoard | 1024 × 896 | -512 | 192 | hoard | Sealed until the Matriarch dies (a bone door of fused wyrm ribs). The hoard of a hundred raids: gold heaps (props), 2 War Coffers (treasure 6, 5 items, 15,000 gold each) and a Spoils Cage (treasure 6). Lights: the gold's glow from a lava crack under it (2 × 500). |
| 7 | `room:warren_tunnel` | Warren Tunnel | 384 × 1280 | -512 → -256 (n) | -128 | cave | Ramp up to the north (no steps); claw marks and shed scales. 1 Hellwyrm Whelp group (slot 1). Unlit. |
| 8 | `room:warrens` | Whelp Warrens | 1856 × 1280 | -256 | 384 | nest | Nest hollows in the floor (sunken levels 8-gon r 224 at -320, bone rings, lava eggs) at (-4700, 3300), (-3800, 3300), (-4250, 3800). 3 Hellwyrm Whelps (HH Hellwyrm A, placed, group 93) asleep in them; 1 Hellwyrm Drake (HH Hellwyrm B, placed, group 93). Hoard Gizzard (treasure 6). Lights: the eggs (3 × 400, pulse). |
| 9 | `room:brood_ledge` | Brood Ledge | 2176 × 832 | -256 | 448 | nest | A shelf cave above the Roost's north wall: a lava fall down its north wall (liquid wall panel) into a channel (sunken strip rect(-6912, 3584, -5824, 3712) at -320, lava). The Elder Hellwyrm (HH Hellwyrm C, placed, group 94) guards the way to the crown. The Bone Cache's secret leaf is in the north wall west of the fall. Lights: the fall (900), the channel (2 × 500). |
| 10 | `room:crown_pass` | Crown Passage | 256 × 512 | -256 → -512 (s) | 128 | cave | 8 steps of 32 down to the south onto the crown ledge (the way to the Hoard that never crumbles). Unlit. |
| 11 | `room:watch` | Keepers' Watch | 1312 × 896 | 0 | 448 | camp | The keepers' captain's post: a horn throne, whelp chains and goads on the walls. Wyrm Keeper Ssarn (HH Harrower C, named, hp ×2, group 95) and 2 Blooded Harriers (HH Harrower B, group 95). Ichor cask (Might, blood red). Lights: 2 fire bowls (600). |
| 12 | `room:larder` | Keepers' Larder | 896 × 640 | 0 | 320 | camp | Carcasses hung for the whelps: hounds, a Gloamer, Kreegan Drudges. 1 Harrower pack (slot 2). Spoils Cage (treasure 6). 1 fire bowl (450). |
| 13 | `room:pens_ramp` | Pens Ramp | 384 × 1056 | 0 → -256 (n) | 320 | cave | Ramp down to the north (no steps). Unlit. |
| 14 | `room:pens` | Taming Pens | 1280 × 960 | -256 | 320 | camp | Three bone pens along the north wall (hinged bone gates, open) where whelps are broken. 2 Hellwyrm Drakes (HH Hellwyrm B, placed, chained, group 96), 1 Harrower pack (slot 2). Lights: 2 fire bowls (500). |
| 15 | `room:moult` | Moulting Grotto | 1152 × 864 | -256 | 256 | glass | Where the old wyrms shed: glassy black scales in drifts (props), obsidian walls. 1 Hellwyrm Drake (placed, asleep, group 97). Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items). Light: a crack of lava in the floor (500). |
| 16 | `room:bone_cache` | Bone Cache *(secret)* | 768 × 608 | -256 | 128 | nest | Secret. An old nest the wyrms forgot. Hoard Gizzard (treasure 6, 3 items, 5,000 gold); a wyrm egg (prop). 1 lava crack (400). |
| 17 | `room:falls_descent` | Falls Descent | 384 × 1248 | -512 → -1024 (s) | -192 | cave | Ramp down to the south (no steps), the roar of the falls ahead. 1 Cinderling pack (slot 3). Unlit. |
| 18 | `room:falls` | Lava Falls Grotto | 3200 × 1312 | -1024 | 512 | cave | Four lava falls down the south wall into a channel along it (sunken strip rect(-6464, -4160, -3264, -3904) at -1088, lava). Columnar basalt pillars (6-gon r 112) at (-6500, -3500), (-5600, -3350), (-4700, -3550), (-3900, -3400). Three cinder vents (Cinderlings, slot 3, `hh_imp_vent` props). 2 Pyre Zealots (HH Pyre-Gog C, placed, group 98) on a basalt step (level rect(-5056, -3872, -4416, -3392) at -896, a flight from (-4736, -3200)). The Obsidian Grotto's secret leaf is behind the westmost fall. Lights: the falls (4 × 900, pulse 0.2), the channel (3 × 600). |
| 19 | `room:slag_tunnel` | Slag Tunnel | 384 × 480 | -1280 → -1024 (s) | -704 | cave | The way out of the lava: a ramp from the Roost's lake floor (-1280, its north end) up to the Falls Grotto (-1024). A party that falls from a crumbling piece wades here (lava damage until it is out). Its floor is `hh_lavacrt`, not lava. |
| 20 | `room:obsidian` | Obsidian Grotto *(secret)* | 1024 × 768 | -1024 | -640 | glass | Secret, behind a lava fall (the fall is a liquid wall panel the party walks through after the secret leaf opens). A black glass geode. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). Light: the fall behind (600). |
| 21 | `room:seep` | Black Ichor Seep | 1024 × 1024 | -1024 | -512 | glass | The Black Ichor Pool: sunken level 12-gon r 320 at (-2720, -3520), floor -1088, black ichor (liquid), the pool-rim prop (deco:x_pool_black); click: Hive Sight + a brood wave (here Brood come up from the seep: the hive reaches even the Roost). Ichor cask (Endurance, sickly green). Light: the pool's glow (900, [120, 200, 60], pulse 0.15). |
| 22 | `room:vents` | Cinder Vents | 800 × 896 | 0 | 384 | cave | Hot vents in the floor (`hh_grate` panels over embers): 2 cinder vents (Cinderlings, slot 3). Unlit except the grates (2 × 400). |
| 23 | `room:midden` | Kill Midden | 896 × 928 | 0 | 384 | cave | The whelps' midden: gnawed bones of hounds and Kreegan. 1 Hellwyrm Whelp group (slot 1). Spoils Cage (treasure 6). Light: a lava seam (400). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-1280, -448], [0, -448], [0, 448], [-1280, 448]]` |
| 2 | `[[-2624, -832], [-1312, -832], [-1312, 832], [-2624, 832]]` |
| 3 | `[[-3904, -256], [-2656, -256], [-2656, 256], [-3904, 256]]` |
| 4 | `[[-4576, -1536], [-3936, -1536], [-3936, 1536], [-4576, 1536]]` |
| 5 | `[[-7680, -2304], [-4608, -2304], [-4608, 2304], [-7680, 2304]]` |
| 6 | `[[-8736, -448], [-7712, -448], [-7712, 448], [-8736, 448]]` |
| 7 | `[[-4448, 1568], [-4064, 1568], [-4064, 2848], [-4448, 2848]]` |
| 8 | `[[-5184, 2880], [-3328, 2880], [-3328, 4160], [-5184, 4160]]` |
| 9 | `[[-7392, 2880], [-5216, 2880], [-5216, 3712], [-7392, 3712]]` |
| 10 | `[[-7360, 2336], [-7104, 2336], [-7104, 2848], [-7360, 2848]]` |
| 11 | `[[-2880, 864], [-1568, 864], [-1568, 1760], [-2880, 1760]]` |
| 12 | `[[-1536, 864], [-640, 864], [-640, 1504], [-1536, 1504]]` |
| 13 | `[[-2784, 1792], [-2400, 1792], [-2400, 2848], [-2784, 2848]]` |
| 14 | `[[-3296, 2880], [-2016, 2880], [-2016, 3840], [-3296, 3840]]` |
| 15 | `[[-4832, 4192], [-3680, 4192], [-3680, 5056], [-4832, 5056]]` |
| 16 | `[[-6912, 3744], [-6144, 3744], [-6144, 4352], [-6912, 4352]]` |
| 17 | `[[-4448, -2816], [-4064, -2816], [-4064, -1568], [-4448, -1568]]` |
| 18 | `[[-6464, -4160], [-3264, -4160], [-3264, -2848], [-6464, -2848]]` |
| 19 | `[[-6336, -2816], [-5952, -2816], [-5952, -2336], [-6336, -2336]]` |
| 20 | `[[-7520, -3904], [-6496, -3904], [-6496, -3136], [-7520, -3136]]` |
| 21 | `[[-3232, -4032], [-2208, -4032], [-2208, -3008], [-3232, -3008]]` |
| 22 | `[[-2368, -1760], [-1568, -1760], [-1568, -864], [-2368, -864]]` |
| 23 | `[[-1152, -1408], [-256, -1408], [-256, -480], [-1152, -480]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Cave Mouth | 2 Keepers' Camp | opening **critical** | 384 | -1296, 0 |  |
| 1 Cave Mouth | 23 Kill Midden | opening | 256 | -704, -464 |  |
| 2 Keepers' Camp | 22 Cinder Vents | opening | 256 | -1968, -848 |  |
| 2 Keepers' Camp | 3 Cinder Slope | opening **critical** | 384 | -2640, 0 |  |
| 2 Keepers' Camp | 11 Keepers' Watch | opening | 288 | -2096, 848 |  |
| 11 Keepers' Watch | 12 Keepers' Larder | door | 224 | -1552, 1184 | Hide flap on a bone frame, opens both ways. |
| 11 Keepers' Watch | 13 Pens Ramp | opening | 256 | -2592, 1776 |  |
| 13 Pens Ramp | 14 Taming Pens | opening | 256 | -2592, 2864 |  |
| 3 Cinder Slope | 4 Ember Gallery | opening **critical** | 384 | -3920, 0 |  |
| 4 Ember Gallery | 5 The Roost | opening **critical** | 384 | -4592, 0 | Onto the east shore (-512); the hub's three windows are barred openings, not links. |
| 4 Ember Gallery | 7 Warren Tunnel | opening | 288 | -4256, 1552 |  |
| 7 Warren Tunnel | 8 Whelp Warrens | opening | 288 | -4256, 2864 |  |
| 8 Whelp Warrens | 14 Taming Pens | opening | 256 | -3312, 3360 |  |
| 8 Whelp Warrens | 15 Moulting Grotto | opening | 256 | -4256, 4176 |  |
| 8 Whelp Warrens | 9 Brood Ledge | opening | 320 | -5200, 3296 |  |
| 9 Brood Ledge | 16 Bone Cache | secret door | 192 | -6528, 3728 | Scorched bone leaf; perception 15. |
| 9 Brood Ledge | 10 Crown Passage | opening | 256 | -7232, 2864 |  |
| 10 Crown Passage | 5 The Roost | opening | 256 | -7232, 2320 | Onto the crown ledge's north end (-512). |
| 5 The Roost | 6 Matriarch's Hoard | sealed until the boss dies **critical** | 320 | -7696, 0 | Bone door in the crown ledge's west wall; opens when group 90 dies. |
| 4 Ember Gallery | 17 Falls Descent | opening | 288 | -4256, -1552 |  |
| 17 Falls Descent | 18 Lava Falls Grotto | opening | 288 | -4256, -2832 |  |
| 5 The Roost | 19 Slag Tunnel | opening | 384 | -6144, -2320 | From the lake floor (-1280): the way out of the lava. |
| 19 Slag Tunnel | 18 Lava Falls Grotto | opening | 384 | -6144, -2832 |  |
| 18 Lava Falls Grotto | 20 Obsidian Grotto | secret door | 192 | -6480, -3520 | Behind the westmost fall; perception 15. |
| 18 Lava Falls Grotto | 21 Black Ichor Seep | opening | 288 | -3248, -3520 |  |
<!-- /links -->

Graph (critical path in bold):

```
**1 Mouth → 2 Camp → 3 Cinder Slope → 4 Ember Gallery → 5 The Roost (shore … perch C … crown ledge) → (sealed) 6 Hoard**
1 ↔ 23 Kill Midden;  2 ↔ 22 Cinder Vents;  2 ↔ 11 Keepers' Watch ↔ (door) 12 Larder;  11 ↔ 13 Pens Ramp ↔ 14 Taming Pens
4 ↔ 7 Warren Tunnel ↔ 8 Whelp Warrens ↔ 14;  8 ↔ 15 Moulting Grotto;  8 ↔ 9 Brood Ledge ↔ (secret) 16 Bone Cache
9 ↔ 10 Crown Passage ↔ 5 (crown ledge: the way to the Hoard that never crumbles)
4 ↔ 17 Falls Descent ↔ 18 Falls Grotto ↔ (secret) 20 Obsidian Grotto;  18 ↔ 21 Black Ichor Seep
5 (lake floor) ↔ 19 Slag Tunnel ↔ 18 (the way out of the lava)
```

## Monsters

Map slots (W): slot 1 `HH Hellwyrm` tier 1 (Whelps), 2-3, weight 40; slot 2 `HH Harrower` tier 2 (A and B), 2-3,
weight 35; slot 3 `HH Cinderling` tier 3 (the vents), 4-6, weight 25. Placed: the keepers (a Blooded Harrower in the
camp, Wyrm Keeper Ssarn and two Blooded Harrowers at the watch), 3 sleeping Whelps and 4 Drakes in the warrens, pens
and moult, the Elder on the brood ledge, 2 Pyre Zealots in the falls grotto, the Matriarch. Summoned: whelps from the
Roost's nests during the fight. Levels per H-72 (packs 100-110 and up, bosses
125-145); existing map-1 rows (Cinderlings, Pyre Zealots) keep their levels and LowerToEqual bolstering raises them.

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Harrower` A/B/C | Harrower, Blooded Harrower, Crown Harrower | 105 / 112 / 120 | the wyrm keepers: twin hookblades, fast, frenzy below 1/3 |
| `HH Hellwyrm` A/B/C | Hellwyrm Whelp, Hellwyrm Drake, Elder Hellwyrm | 105 / 115 / 125 | fly; Fire breath cone; fire-immune hellbeasts |
| `HH Cinder Matriarch` (boss) | the Hellwyrm ×1.6, broken horn crown, molten belly | 140, hp ×8, xp ×8 | flies perch to perch (behaviour), telegraphed breath cone, never staggers; leash 1800 to (-6144, 0) |
| Wyrm Keeper Ssarn | named `HH Harrower C` (`name:` on the placed monster) | 120, hp ×2 | the keepers' captain; carries the watch's cask key text only (no item) |

About 60 monsters when the map fills (16 spawn markers, 16 placed, the boss), plus up to 8 whelps from the nests.

## The boss: the Cinder Matriarch, step by step

1. **The read.** From the Ember Gallery's barred windows: the lake, the perches and bridges, and the Matriarch asleep
   on her crown ledge. Stepping onto the shore (floor plate rect(-4864, -256, -4640, 256), the shore is a solid level,
   so the plate fires): "The Cinder Matriarch lifts her head. The rock round the lake is cracked and black with old
   fire; yours will crack it as surely as hers." She wakes and takes off; `in_roost` set.
2. **Perch hops.** Her behaviour (lane K10, actor scripting): five perches (the crown ledge (-7360, 600), perch N,
   perch S, perch C, the shore's north end (-4928, 1900)). Every 14 s she flies to another perch that sees the party,
   lands (land clip), glows for 1.5 s (the breath telegraph: her belly light brightens) and breathes a Fire cone at
   the party (dragon breath). A perch whose piece has fallen is struck off her list. Leashed 1800 to the Roost's
   middle: she never follows into the tunnels.
3. **The ledges crumble.** Six pieces are destructibles (scene `destructibles`): bridges b2-b5 and perches N and S.
   Each piece's faces (the platform's top, sides and the arch under it) carry their own cog; entry `hp: 400`,
   `damage_enabled: true`, `trigger_destroy_only: false`, a rock-break sound and effect, `destroyed_event`
   `evt:piece_<k>_fell`. After each breath, `evt:crumble` checks which piece the party stands on by the party's
   position against each piece's box (x, y and z, as D04's burn timer: KD found step events on floating platform tops
   never fire); if it stands on one: shake 0.3, that piece's crack light (off until now, red-orange, pulse 3) turns on,
   text the first time "The rock under you glows and splits. Move!", and 2 s later `evt.DestroyDestructible(k)`.
   Faces of a broken piece turn invisible and untouchable and whatever stands on them falls (devdocs/
   INDOOR_DESTRUCTIBLES.md): into the lake, lava damage until the party wades out through the Slag Tunnel. Monsters do
   not damage destructibles, so the script is what makes her fire crack them; the party's own blasts (Fireball,
   Meteor Shower) crack them too by area impact, which the shore text says.
4. **The nests.** At two thirds and one third of her hit points she screams (`Hesper.matriarchScream()`, K10): each
   nest whose perch still stands hatches 2 Hellwyrm Whelps (group 91) at its eggs. Breaking perch N or S early (by the
   party's own fireballs) removes a whelp source but shrinks the floor: the fight's choice, as D05's cradles.
5. **Safe floor.** The shore, b1, perch C and the crown ledge never crumble; ranged parties fight from the shore, melee
   parties meet her where she lands. A party in the lake wades south to the Slag Tunnel (lava damage on the way) and
   comes back by the Falls Descent and the Ember Gallery.
6. **Death.** `evt:matriarch_dead` (timer 2 s, once, `kills: {group: 90}`): heavy shake (1.0 for 2 s), the lake's
   lights dim to half, the Hoard's bone door grinds open ("Behind the crown ledge, the Matriarch's hoard lies
   open."). If she dies over the lake her body sinks; her loot never depended on it: lane W's kill hook completes
   **Slay the Matriarch**, sets `d09_cleared` (120039) and pays the Matriarch's Heartscale (H-12).

## Wiring list

`evt:arrive` (load, once: "Hellwyrm Roost. The air tastes of sulphur and old blood. Something enormous breathes
below."), `evt:exit`, `evt:shore` (plate on the shore, once), `evt:crumble` (after each breath, from her behaviour or a
1 s timer while `in_roost`), `evt:piece_1..6_fell` (destroyed events: strike the perch off her list, light off),
`evt:scream` (at 2/3 and 1/3), `evt:matriarch_dead`, `evt:hoard` (locked text "A door of fused wyrm ribs. It does
not move while she lives."), `evt:lava_on/off/lava` (the lake, the hub's runnel, the falls channel, the brood ledge's
channel: lava damage while in them), `evt:black_pool` (`Hesper.blackIchorPool()`), chests, the four casks
(`Hesper.drinkCask('might' | 'intellect' | 'endurance' | 'luck')`, rows `hh_ichor_cask_<stat>`).

Doors: `door:larder` (hide flap, open both ways), `door:hoard` (bone, sealed), `door:bone_cache`, `door:obsidian`
(`secret: true`; the Obsidian Grotto's leaf opens through the lava fall panel, which is not solid). Destructibles:
`destructible:b2..b5`, `destructible:perch_n`, `destructible:perch_s`.

## Directive hooks

- **Slay the Matriarch** (W, optional, the design page's OPTIONAL list): `when: {killed: [cinder_matriarch]}`,
  Matriarch's Heartscale, experience 250k, sets `d09_cleared` 120039.
- Black Ichor Pool: `Hesper.blackIchorPool()` (its brood wave comes up from the seep).

## Paint targets (lane K2)

The concept painting is the Roost seen from a ribbed Kreegan tunnel; the builder blocks out these three:

1. **The Roost** (5) from the Ember Gallery's middle opening at (-4700, 0, -512 + eye) looking west: the shore, perch
   C and its bridges, the lava lake, the falls on the north and south walls, the Matriarch asleep on the crown ledge
   (= the concept painting).
2. **The Whelp Warrens** (8) from the Warren Tunnel's top at (-4256, 2950, -256 + eye) looking north: the nest
   hollows with glowing eggs, the sleeping whelps.
3. **The Lava Falls Grotto** (18) from the Falls Descent's foot at (-4256, -2950, -1024 + eye) looking south: the four
   falls, the basalt columns, the Pyre Zealots' step.

## Outdoor entrance (for the map-2 layout)

- **Facing:** south (the exit face looks south down the cliff road, which ends about 8 cells south at (46, 40);
  the party walks north into the rock). The BLV's own axes are not the map's: the outdoor transition turns the
  party.
- **Footprint:** a cave mouth BModel in the Wyrm Cliffs' black glass face: an opening 1,024 wide and 640 high round
  the BLV exit (192 × 288), the mouth's surround 2 × 2 cells; a wyrm skull and scattered Kreegan armour in front (K6
  `hh_beast_skull`), a lava fall down the cliff beside it. A 3-cell ledge path climbs to it from the Shelf.
- **Cell:** (44, 32) on the 160 grid (map 2's layout, concept/map2/design.py, is authoritative).
- **Outside:** the region's circling Hellwyrm lands on the ridge above the mouth; 2 Harrowers at the ledge path.

## Requests and open questions

- **W/K10:** map row 9219 and slots; rows `HH Hellwyrm` A-C, `HH Cinder Matriarch`, `HH Harrower` A-C; the named
  keeper; the optional Directive and bit; the Matriarch's perch behaviour (perch list, hop timer, land/breath/take-off
  clips, strike a fallen perch), `Hesper.matriarchScream()`, the crumble timer and position check, lava damage; cask
  and pool hooks. **K7 (map 2):** the Hellwyrm family and the Matriarch (new, MAP2_CREATURES.md: MM9 Dragon King
  rig) with land, take-off and breath clips; the Harrowers (H-4). **K6:** wyrm nest with lava eggs, gold hoard heaps,
  shed-scale drifts, basalt column cluster, cinder vents (`hh_imp_vent` exists), horn palisade (exists).
- **Taken without asking:** the ledges crumble by script after the Matriarch's breath (monsters cannot damage
  destructibles in the engine) plus the party's own blasts (area impacts), with a 2 s warning; six pieces, four
  never-crumbling floors, so the arena shrinks but the Hoard and the exits stay reachable; she flies (Hellwyrms are
  flyers) on a 1,800 leash rather than walking between perches; the keepers are Harrowers (MAP2_CREATURES.md) so the
  Roost has a Kreegan side as well as the wyrms.
