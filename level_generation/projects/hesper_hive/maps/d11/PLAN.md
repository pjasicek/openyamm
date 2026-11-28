# D11 The Demon Gate (`hh_d11.blv`, map 9221): plan

Lane K3b, 2026-11-25. Build source for `maps/d11/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "The gate-yard
around a colossal portal of horn and chitin, a fire vortex showing another world beyond, and ranks of spawning
cradles." Fight: "Waves pour from the portal until its four anchor horns are broken. Then the Gatekeeper steps
through. The gate collapses in a cinematic and the Crown's gate surges stop." Reward: Gatekeeper's Gorget. Directive
"Shut the Gate" (sets `d11_cleared` 120041). Entrance: the gate yard's curtain wall in the Crown caldera, west of the
Hive-Ship crater (map-2 cell (86, 42), concept/map2/design.py); see Outdoor entrance.

![plan](plan.png)

## Purpose and size

- **Size class M.** Target 35-50 minutes. The Crown's first dungeon after Break the Crown, and the one that makes the
  caldera quiet: the outdoor gate surges stop when it is shut.
- <!-- stats -->
26 rooms (2 secret), 32 links; footprint 9,536 × 8,096 units; floor area 39.0 million square units; floor heights -384, 0, 384.
<!-- /stats -->
- Three levels: the yard and its gatehouse (0), the ramparts, the north anchors and the Portal Dais (384), the cradle
  works under the east side (-384).
- **The shape:** a walled court open to the eclipsed sky. The gatehouse in the south, the yard in the middle, the
  portal on its dais in the north up a twelve-step stair. Four anchor bastions at the yard's corners hold the horns
  whose chitin cables hold the portal open: two at ground level off the yard (SW, SE), two at 384 beside the dais
  (NW, NE), reached by the tower stairs and the wall-walks.
- **Loops:** yard → SW anchor → West Tower Stair → West Rampart → NW anchor → (rib gate, lever) dais → yard, and the
  same on the east; the cradle works make a second east loop: East Guardroom → Cradle Stair → Cradle Hall → Hatch Ramp
  → SE anchor → yard. The ramparts' balconies drop back into the yard.
- **The pressure:** while the party is in the gate's reach (yard, ramparts, anchors, dais), the portal surges every
  30 s (The surges). Every broken anchor makes the surges smaller. The gatehouse and the cradle works are quiet
  ground to rest in.
- **MM puzzle:** the north anchors' rib gates onto the dais open only from levers inside those bastions, so the north
  horns are reached the long way round the walls first; once pulled, the gates are shortcuts from the dais.
- **Secrets:** the Houndmaster's Den (behind a kennel pen) and the Cradle Cache (off the Hatchery).
- **No softlock:** the yard ↔ gatehouse passage never closes; the ramparts' balconies only drop down; every level has
  a stair back.

## Themes

The Crown is pure Kreegan (H-68): black-violet chitin, horn, basalt, lava; no flesh in the yard and the bastions, the
Hive's flesh only in the cradle works where the gate breeds its Host. The sky is the eclipse (H-70), the light is lava
and fire. Texture share stays under 45 % per room by the kit's `hive_bays` (chitin piers, framed panels, basalt foot);
stair risers count as wall, so the four tower stairs take the basalt band up to the step line.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `gatehouse` | `hh_basblk` | band 128 `hh_basraw`; ends 64 `hh_chitpan` | `hh_obsflr` | `hh_chitpan` between `hh_chitgir` beams | `hh_jawdoor` / `hh_chitgir` |
| `yard` | `hh_chitpan` (curtain walls in hive bays, piers 384) | band 192 `hh_basraw`; frieze 64 `hh_chitgir`; horn spines (`hh_horn`) on the wall top every 512 | `hh_lavacrt` beds between `hh_obsflr` paths (the painting's cracked plates); lava runnels `lavatyl` | sky (`sky: true`) | `hh_jawdoor` / `hh_horn` |
| `portal` | `hh_chitpan` | band 128 `hh_basblk`; ends 128 `hh_horn` | `hh_obsflr`; the stair `hh_basblk` treads | sky | - |
| `anchor` | `hh_chitpan` | band 128 `hh_basraw`; ends 64 `hh_horn` | `hh_lavacrt`, the socket's lip `hh_bone` | `hh_chitpan` between bone ribs | `hh_jawdoor`; rib gates `hh_bone` / `hh_chitgir` |
| `rampart` | `hh_basblk` | band 64 `hh_chitgir`; the balcony parapet `hh_horn` | `hh_chitfl` | `hh_chitpan` | `hh_jawdoor` / `hh_chitgir` |
| `kennel` | `hh_bone` | band 128 `hh_basraw`; ends 64 `hh_chitpan` | `hh_fleshfl` | `hh_chitpan` | `hh_jawdoor` / `hh_bone` |
| `cradle` | `hh_chitpan` with `hh_fleshcm` panels framed in `hh_chitgir` | band 96 `hh_basraw` | `hh_fleshfl`; walkways `hh_chitfl` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `hold` | `hh_chitpan` | band 96 `hh_basblk`; ends 128 `hh_horn` | `hh_obsflr` | `hh_chitpan` between bone ribs | (the dead ring) / `hh_horn` |

Map atmosphere: `open_sky` with the Crown's eclipse preset (T: `hh_crown_eclipse`, the outdoor map's own sky,
H-70); a faint red ground mist over the yard's lava beds (scene `mist`), a hot shimmer volume in front of the vortex.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:gate` | Outer Gatehouse | 1280 × 896 | 0 | 640 | gatehouse | Arrival; exit in the south wall. A horn portcullis (dressing, raised) over the exit. 1 Kreegan pack (slot 1: Troopers and an Overseer). 2 horn fire bowls by the exit (600, orange), 2 at the north door (450). Plate `plate:gate` (the whole floor) clears `in_gate` (the surges stop while the party is out of the yard). |
| 2 | `room:passage` | Gate Passage | 512 × 704 | 0 | 448 | gatehouse | Vaulted passage north; murder slots in the ceiling (dressing). The eclipse glare at its north end. Plate `plate:yard_in` on its north 128 sets `in_gate`. 2 wall braziers (400). |
| 3 | `room:guard_w` | West Guardroom | 736 × 576 | 0 | 448 | gatehouse | Racks of horn pikes. 1 Lancer pack (slot 3). Hoard Gizzard (treasure 6). 1 fire bowl (450). |
| 4 | `room:guard_e` | East Guardroom | 736 × 576 | 0 | 448 | gatehouse | Weapon racks; the iris east to the Cradle Stair. 1 Kreegan pack (slot 1). 1 fire bowl (450). |
| 5 | `room:yard` | The Gate Yard | 3584 × 3072 | 0 | 1536 | yard | Painting d11 (the concept). Open to the eclipsed sky (`sky: true` ceiling, atmosphere `open_sky`). Floor lava-cracked plates: `hh_lavacrt` beds between `hh_obsflr` paths; four lava runnels (liquid lavatyl strips 64 wide, sunk 32) run north to the portal stair between the paths. Ranks of spawning cradles: eight K6 cradle props in two ranks (west and east, 384 x 192 each, y 2304-3648, clear of the bastion and kennel doors; the painting's left side). Two Kreegan siege engines (K6 catapult props, dressing) at (-900, 2600) and (900, 2300). The portal stair rises from the north wall. 2 Kreegan packs (slot 1), 1 Harrower pack (slot 2), 2 Hellmaws (HH Hound C, placed). Surges land on the dais and pour down the stair (see The surges). Lights: the lava runnels (4 at height 24, 500, [255, 110, 40], pulse 0.2), the portal's glow over the north wall (on the dais light), 4 horn fire bowls at the cradle ranks' ends (600). |
| 6 | `room:portal_stair` | Portal Stair | 896 × 640 | 0 → 384 (n) | 1536 | portal | Twelve steps of 32 up to the north (the painting's central stair), horn spines along both edges (K6 `hh_horn_spire` scaled 0.4, every 192). Open to the sky. Surges come down it. |
| 7 | `room:dais` | The Portal Dais **(boss)** | 3072 × 1344 | 384 | 1920 | portal | Boss room. Open to the sky. The Demon Gate fills the north wall: a ring of horn and chitin 1536 across (K8/K6 `hh_demon_gate`: horn crown 2048 high, chitin plates, bone hooks) round a fire-vortex face (an animated portal surface, `hh_portal` picture, 1280 x 1280, centre (0, 6120, 1100)) showing another world. Four chitin cables run from the ring to the four anchor bastions (beams in `hh_chitgir`, from the ring's quarters to slots in the bastion walls). The Gatekeeper (HH Gatekeeper, group 120) is placed hidden at the portal mouth (0, 5760) and revealed when the anchors break; leash 900. Lights: the vortex (height 1100, 2600, [255, 110, 40], pulse 0.4; its radius drops 400 per broken anchor; off after the collapse), 4 horn fire bowls at the corners (600). |
| 8 | `room:bastion_sw` | South-West Anchor | 1248 × 1280 | 0 | 1024 | anchor | Painting d11_b. Anchor horn 1 (destructible, `deco:anchor_1`, hp 1500, material horn/bone, 192 across, 896 high, K6 `hh_anchor_horn`) in a lava-ringed socket (sunken lava ring 8-gon r 320 at (-2448, 1664), floor -32, with a bone lip) at the room's centre; its chitin cable runs out through a slot high in the north-east corner toward the portal. Guard: 1 Pit Lord (HH Pit Lord A, group 110, leash 600). Lights: the lava ring (height 16, 700, [255, 100, 30], pulse 0.25), the horn's glowing veins (emission) and its light (height 700, 500, [255, 140, 60]), both off when it breaks. |
| 9 | `room:bastion_se` | South-East Anchor | 1248 × 1280 | 0 | 1024 | anchor | Anchor horn 2 as in the South-West Anchor (`deco:anchor_2`, socket at (2448, 1664)). Guard: 1 Pit Lord (HH Pit Lord A, group 111, leash 600). Ichor cask (Endurance, sickly green) in the south-east corner. Lights as the South-West Anchor. |
| 10 | `room:stair_w` | West Tower Stair | 416 × 768 | 0 → 384 (n) | 768 | rampart | 12 steps of 32 up to the north to the rampart. Panelled risers (basalt band to the step line). 1 wall brazier (400). |
| 11 | `room:rampart_w` | West Rampart | 416 × 1632 | 384 | 768 | rampart | Wall-walk over the yard: a balcony (opening 768 wide, parapet 96) along its east side looks down on the yard. 2 Siege Turrets (HH Siege Turret A, placed, facing the yard) at (-2032, 3400) and (-2032, 4400) shell the yard until destroyed. 1 Pyre-Gog pack (HH Pyre-Gog B, placed, 3). 2 fire bowls (450). |
| 12 | `room:bastion_nw` | North-West Anchor | 1504 × 1344 | 384 | 1408 | anchor | Anchor horn 3 (`deco:anchor_3`, socket at (-2320, 5472)), as the South-West Anchor at 384. Guard: 1 Pit Fiend (HH Pit Lord B, group 112, leash 600). The lever (`lever:gate_nw`, on the east wall by the rib gate) raises the rib gate onto the Portal Dais. Lights as the South-West Anchor. |
| 13 | `room:stair_e` | East Tower Stair | 416 × 768 | 0 → 384 (n) | 768 | rampart | 12 steps of 32 up to the north. 1 wall brazier (400). |
| 14 | `room:rampart_e` | East Rampart | 416 × 1632 | 384 | 768 | rampart | Wall-walk with a balcony (768, parapet 96) over the yard. 2 Siege Turrets (HH Siege Turret A) at (2032, 3400) and (2032, 4400). 1 Harrower pack (slot 2). 2 fire bowls (450). |
| 15 | `room:bastion_ne` | North-East Anchor | 1504 × 1344 | 384 | 1408 | anchor | Anchor horn 4 (`deco:anchor_4`, socket at (2320, 5472)). Guard: 1 Pit Fiend (HH Pit Lord B, group 113, leash 600). Lever `lever:gate_ne` raises its rib gate onto the dais. Lights as the South-West Anchor. |
| 16 | `room:kennels` | Gate Kennels | 1632 × 1376 | 0 | 640 | kennel | Bone pens along the west wall (cage doors, H-28: solid hinged doors with a barred picture, opened by the jaw gate's event). 3 Hellmaws (HH Hound C) and a Cerberus (HH Hound D) placed (group 116); they wake when the yard's jaw gate opens. Spoils Cage (treasure 6). Ichor cask (Might, blood red). Lights: 2 fire bowls (500); the pens dark (ambient 18). |
| 17 | `room:den` | Houndmaster's Den *(secret)* | 512 × 576 | 0 | 384 | kennel | Secret (bone leaf behind a pen, perception 15). Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 fire bowl (350). |
| 18 | `room:cradle_stair` | Cradle Stair | 960 × 384 | 0 → -384 (e) | 448 | cradle | 12 steps of 32 down to the east; ceiling falls with it. Iris at its west end. Plate at its foot clears `in_gate`. Unlit except 1 glow sac (400). |
| 19 | `room:cradles` | Cradle Hall | 1664 × 1888 | -384 | 448 | cradle | Painting d11_c. The gate's spawning works: twelve spawning cradles (the yard's props) in three ranks of four down the hall, flesh cords from each into the ceiling. Four cradles are live: HH Egg Cluster A (group 117) hatching 3 Brood Stalkers (HH Brood C) each when the party comes within 640 (D04's hatch). 1 Brood pack (placed, HH Brood B, 4), 1 Overseer. War Coffer (treasure 6). Lights: 4 glow sacs (450), the cradles' sickly green bile (2 at height 48, 500, [160, 210, 70], pulse). |
| 20 | `room:pool` | Spawning Font | 896 × 1024 | -384 | 192 | cradle | The Black Ichor Pool: sunken 12-gon r 320 at (4576, -384), floor -448, black ichor (liquid), the pool rim (K6, `deco:x_pool_black`); click: `Hesper.blackIchorPool()` (Hive Sight + a brood wave), once a day. 1 Bile Bloat (HH Bile Bloat B). Light: the pool's sickly glow (height -320, 800, [120, 200, 60], pulse 0.15). |
| 21 | `room:hatchery` | Hatchery | 896 × 832 | -384 | 192 | cradle | Egg racks of fresh-poured cradle husks (dressing). 2 HH Egg Cluster A (group 117). Hoard Gizzard (treasure 6). 2 glow sacs (400). The secret leaf to the Cradle Cache is in the east wall. |
| 22 | `room:hatch_ramp` | Hatch Ramp | 384 × 1280 | -384 → 0 (n) | 640 | cradle | Ramp up to the north (no steps; the last 256 is a flat landing at 0); the doorway to the South-East Anchor is in its west wall at that landing. Ceiling slopes with it. 1 Brood pack (placed, 3). |
| 23 | `room:cache` | Cradle Cache *(secret)* | 512 × 512 | -384 | -64 | cradle | Secret (flesh leaf, perception 15). Breach Cache (treasure 6, 3 items, 3,000 gold). 1 glow sac (350). |
| 24 | `room:hold` | The Gatekeeper's Hold | 1536 × 1024 | 384 | 1024 | hold | Behind the gate: the collapsed ring's dead arch is its doorway (sealed by the vortex until the collapse). The Gatekeeper's rack and the Host's war chest: War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage (treasure 6). Ichor cask (Personality, sulphur yellow). The Exit Brand: a plate rect(-128, 6976, 128, 7168) that returns the party to the Outer Gatehouse once the gate is shut. Lights: 2 horn fire bowls (600), the dying vortex's embers (height 400, 500, [200, 80, 40]). |
| 25 | `room:armoury` | Host Armoury | 864 × 960 | 384 | 768 | rampart | Racks of lances and storm rifles for the Host that never came through. 1 Lancer pack (HH Lancer B, placed, 3). Hoard Gizzard (treasure 6). 2 fire bowls (450). |
| 26 | `room:muster` | Muster Hall | 864 × 960 | 384 | 768 | rampart | Where the surges form up: 1 Harrower pack (HH Harrower B, placed, 3), 1 Overseer. Hoard Gizzard (treasure 6). 2 fire bowls (450). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-640, -640], [640, -640], [640, 256], [-640, 256]]` |
| 2 | `[[-256, 288], [256, 288], [256, 992], [-256, 992]]` |
| 3 | `[[-1408, -384], [-672, -384], [-672, 192], [-1408, 192]]` |
| 4 | `[[672, -384], [1408, -384], [1408, 192], [672, 192]]` |
| 5 | `[[-1792, 1024], [1792, 1024], [1792, 4096], [-1792, 4096]]` |
| 6 | `[[-448, 4128], [448, 4128], [448, 4768], [-448, 4768]]` |
| 7 | `[[-1536, 4800], [1536, 4800], [1536, 6144], [-1536, 6144]]` |
| 8 | `[[-3072, 1024], [-1824, 1024], [-1824, 2304], [-3072, 2304]]` |
| 9 | `[[1824, 1024], [3072, 1024], [3072, 2304], [1824, 2304]]` |
| 10 | `[[-2240, 2336], [-1824, 2336], [-1824, 3104], [-2240, 3104]]` |
| 11 | `[[-2240, 3136], [-1824, 3136], [-1824, 4768], [-2240, 4768]]` |
| 12 | `[[-3072, 4800], [-1568, 4800], [-1568, 6144], [-3072, 6144]]` |
| 13 | `[[1824, 2336], [2240, 2336], [2240, 3104], [1824, 3104]]` |
| 14 | `[[1824, 3136], [2240, 3136], [2240, 4768], [1824, 4768]]` |
| 15 | `[[1568, 4800], [3072, 4800], [3072, 6144], [1568, 6144]]` |
| 16 | `[[-3072, -384], [-1440, -384], [-1440, 992], [-3072, 992]]` |
| 17 | `[[-3616, -128], [-3104, -128], [-3104, 448], [-3616, 448]]` |
| 18 | `[[1440, -384], [2400, -384], [2400, 0], [1440, 0]]` |
| 19 | `[[2432, -896], [4096, -896], [4096, 992], [2432, 992]]` |
| 20 | `[[4128, -896], [5024, -896], [5024, 128], [4128, 128]]` |
| 21 | `[[4128, 160], [5024, 160], [5024, 992], [4128, 992]]` |
| 22 | `[[3104, 1024], [3488, 1024], [3488, 2304], [3104, 2304]]` |
| 23 | `[[5056, 320], [5568, 320], [5568, 832], [5056, 832]]` |
| 24 | `[[-768, 6176], [768, 6176], [768, 7200], [-768, 7200]]` |
| 25 | `[[3104, 4800], [3968, 4800], [3968, 5760], [3104, 5760]]` |
| 26 | `[[-3968, 4800], [-3104, 4800], [-3104, 5760], [-3968, 5760]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Outer Gatehouse | 2 Gate Passage | opening **critical** | 384 | 0, 272 |  |
| 1 Outer Gatehouse | 3 West Guardroom | door | 224 | -656, -96 |  |
| 1 Outer Gatehouse | 4 East Guardroom | door | 224 | 656, -96 |  |
| 2 Gate Passage | 5 The Gate Yard | opening **critical** | 384 | 0, 1008 | Jaw-arched mouth; no door. |
| 5 The Gate Yard | 6 Portal Stair | opening **critical** | 768 | 0, 4112 |  |
| 6 Portal Stair | 7 The Portal Dais | opening **critical** | 768 | 0, 4784 |  |
| 5 The Gate Yard | 8 South-West Anchor | door **critical** | 320 | -1808, 1664 | Horn door (jaw), open both ways. |
| 5 The Gate Yard | 9 South-East Anchor | door | 320 | 1808, 1664 | Horn door (jaw), open both ways. |
| 8 South-West Anchor | 10 West Tower Stair | opening **critical** | 256 | -2032, 2320 |  |
| 10 West Tower Stair | 11 West Rampart | opening **critical** | 256 | -2032, 3120 |  |
| 11 West Rampart | 5 The Gate Yard | opening | 768 | -1808, 3616 | Balcony, parapet 96, sill 384 over the yard (down only). |
| 11 West Rampart | 12 North-West Anchor | opening **critical** | 256 | -2032, 4784 |  |
| 12 North-West Anchor | 7 The Portal Dais | gate (lever or event) **critical** | 320 | -1552, 5472 | Rib gate; its lever is in the bastion (lever:gate_nw). |
| 9 South-East Anchor | 13 East Tower Stair | opening | 256 | 2032, 2320 |  |
| 13 East Tower Stair | 14 East Rampart | opening | 256 | 2032, 3120 |  |
| 14 East Rampart | 5 The Gate Yard | opening | 768 | 1808, 3616 | Balcony, parapet 96, sill 384 (down only). |
| 14 East Rampart | 15 North-East Anchor | opening | 256 | 2032, 4784 |  |
| 15 North-East Anchor | 7 The Portal Dais | gate (lever or event) | 320 | 1552, 5472 | Rib gate; lever:gate_ne in the bastion. |
| 3 West Guardroom | 16 Gate Kennels | door | 224 | -1424, -96 |  |
| 16 Gate Kennels | 5 The Gate Yard | door | 256 | -1616, 1008 | Jaw gate; opening it wakes the pens. |
| 16 Gate Kennels | 17 Houndmaster's Den | secret door | 192 | -3088, 160 | Bone leaf behind a pen; perception 15. |
| 4 East Guardroom | 18 Cradle Stair | iris door | 256 | 1424, -192 |  |
| 18 Cradle Stair | 19 Cradle Hall | opening | 256 | 2416, -192 |  |
| 19 Cradle Hall | 20 Spawning Font | iris door | 256 | 4112, -384 |  |
| 19 Cradle Hall | 21 Hatchery | iris door | 256 | 4112, 576 |  |
| 20 Spawning Font | 21 Hatchery | opening | 256 | 4576, 144 |  |
| 19 Cradle Hall | 22 Hatch Ramp | opening | 256 | 3296, 1008 |  |
| 22 Hatch Ramp | 9 South-East Anchor | opening | 224 | 3088, 1664 | In the ramp's west wall at its top landing (along 0.85), floor 0. |
| 21 Hatchery | 23 Cradle Cache | secret door | 192 | 5040, 576 | Flesh leaf; perception 15. |
| 7 The Portal Dais | 24 The Gatekeeper's Hold | sealed until the boss dies **critical** | 512 | 0, 6160 | Through the dead ring after the collapse (the vortex face is hidden, the arch opens). |
| 15 North-East Anchor | 25 Host Armoury | door | 224 | 3088, 5280 |  |
| 12 North-West Anchor | 26 Muster Hall | door | 224 | -3088, 5280 |  |
<!-- /links -->

Graph (critical path in bold; the four anchors in any order, the north two only round the walls):

```
**1 Gatehouse → 2 Passage → 5 Yard → 8 SW Anchor → 10 West Stair → 11 West Rampart → 12 NW Anchor → (lever gate) 7 Dais → (sealed) 24 Hold**
5 ↔ 6 Portal Stair ↔ 7 Dais;  5 ↔ 9 SE Anchor ↔ 13 East Stair ↔ 14 East Rampart ↔ 15 NE Anchor ↔ (lever gate) 7
11 ⇣ 5 and 14 ⇣ 5 (balconies, down only);  12 ↔ 26 Muster Hall;  15 ↔ 25 Host Armoury
1 ↔ 3 West Guardroom ↔ 16 Kennels ↔ (jaw gate) 5;  16 ↔ (secret) 17 Den
1 ↔ 4 East Guardroom ↔ (iris) 18 Cradle Stair ↔ 19 Cradle Hall ↔ 20 Spawning Font (pool), 21 Hatchery ↔ (secret) 23 Cache
19 ↔ 22 Hatch Ramp ↔ 9 SE Anchor
```

## Monsters

Map slots (W): slot 1 `HH Kreegan` tier 3 (Troopers, Overseers), 2-3, weight 35; slot 2 `HH Harrower` tier 2, 2-3,
weight 35; slot 3 `HH Lancer` tier 2, 2-3, weight 30. Placed: four anchor guards (Pit Lord A ×2, Pit Fiend ×2, groups
110-113), the kennels' 3 Hellmaws and a Cerberus (group 116), 2 Hellmaws in the yard, four Siege Turrets on the
ramparts, Pyre-Magogs on the West Rampart, Lancers in the armoury, Harrowers in the Muster Hall, six egg clusters and
a Brood pack in the cradle works (group 117), the Gatekeeper (group 120, hidden until the anchors break).

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Harrower A/B` | winged melee caste, two hookblades | 95 / 105 | Crown tiers 90-125 (H-72); MAP2_CREATURES.md; the surges' main body |
| `HH Lancer A/B` | lance caste, Standard shield on B (opt-in grade in Hesper's own shields.yml only, H-76) | 90 / 100 | Crown tiers (H-72); MAP2_CREATURES.md |
| `HH Siege Turret A` | stationary cannon, Fire blast 256 | 95 | on the ramparts, facing the yard; destructible |
| `HH Pit Lord A/B` | anchor guards | 90 / 100 (Crown placement, H-72: W raises these rows or adds Crown tiers) | leash 600 to their socket, so a party can pull them off the horn but not out of the bastion |
| `HH Gatekeeper` (boss) | Court Noble ×1.2, horn halberd | 135 | MAP2_CREATURES.md; never staggers; leash 900 to the portal mouth |

About 75 monsters when the map fills (about 18 spawn markers, 30 placed), plus the surges: at most 12 surge monsters
alive at once.

## The surges

- `in_gate` (map variable) is set by the plate at the passage's north end and the Hatch Ramp's top, cleared by the
  gatehouse's plate and the Cradle Stair's foot. `evt:surge` (timer 30 s, condition `in_gate` and the gate not shut
  and fewer than 12 surge monsters alive, counted by Lua over group 115): the vortex flares (its light pulses to 1.5
  for 2 s, the sound `hh_gate_surge`), then `anchors_left + 1` monsters step out at the portal mouth (0, 5760, 384):
  Harrowers B and Kreegan C in turn, every third surge a Cerberus (HH Hound D), group 115, hostile, aware of the party.
  They pour down the Portal Stair into the yard.
- Four anchors standing: 5 per surge; one left: 2. All broken: no more surges; the Gatekeeper comes.
- The surges are the dungeon's clock: a party that fights in the yard drowns; a party that goes for the horns
  through the side rooms and the walls wins.

## The boss: the Gatekeeper, step by step

1. **The anchors.** Each horn is a destructible (hp 1500, horn) in a lava-ringed socket, guarded by a Pit Lord. On
   breaking (`evt:anchor_<k>_broken`, its `on_destroyed`): the horn's light and veins go out, its cable falls (the
   cable beam faces hidden, a fallen-cable prop shown on the dais), shake 0.6 for 1 s, the vortex light shrinks by
   400, text "The anchor horn shatters. The gate shudders on its chains. (n of 4)" (the count by Lua, map variable
   `anchors`).
2. **He steps through.** `evt:anchors_broken` (timer 2 s, once, `map_var: {name: anchors, at_least: 4}`): the vortex
   turns from orange to white-violet (light colour [220, 160, 255]), shake 0.8 for 2 s, the Gatekeeper's group is
   shown at the portal mouth with the arcane-pulse effect (placed hidden, MM's Invisible group bit off), text "With
   its anchors gone the gate tears wider, and something steps through it to hold it open: the Gatekeeper." Short
   cinematic `cinematic:gatekeeper` (two shots, 4 s: the vortex from the dais, then his step onto the dais) if the
   party stands on the dais or the stair; text only otherwise.
3. **The duel.** He fights on the dais and the stair (leash 900 to the portal mouth, as KD2 leashed the Tyrant):
   halberd sweeps (reach 320), Fire and Dark spells. Every 20 s while he lives the dead-anchored gate flickers and two
   Harrowers B step out (group 121; capped at 4 alive). At half health he roars (the `frenzy` modifier if E has built
   it, else haste through his row) and the flicker comes every 12 s.
4. **Death and the collapse.** `evt:gatekeeper_dead` (timer 2 s, once, `kills: {group: 120}`): `evt.PlayCinematic
   ("gate_collapse")` (`hh_d11.cinematics.yml`, devdocs/mm9_rework/MM9_CUTSCENES.md: three shots, 9 s: the ring
   from the yard's centre cracking, the vortex imploding into a point, the horn crown's spines falling onto the dais;
   cues hide the vortex face and its light, show the dead-ring prop and the fallen spines, shake 1.0 for 2 s). After
   it: the arch to the Hold is open, text "The Demon Gate collapses into itself. Beyond the dead ring lies the
   Gatekeeper's hold." Every surge monster still alive stays (no free kill).
5. **The Crown.** Lane W's kill hook completes **Shut the Gate**, pays the Gatekeeper's Gorget and sets
   `d11_cleared` (120041); its done bit stops the caldera's outdoor gate surges (map 2 reads it) and swaps the
   outdoor gate ring to its dead state.

## Wiring list

`evt:arrive` (load, once: "The Demon Gate. Its fire breathes like a furnace, and the yard shakes with every
breath."), `evt:exit`, `evt:in_gate_on` / `evt:in_gate_off` (plates), `evt:surge` (timer 30 s), `evt:anchor_1..4_broken`,
`evt:anchors_broken`, `evt:gk_flicker` (timer 20 s / 12 s), `evt:gatekeeper_dead`, `evt:hold` (locked text "The
vortex fills the arch. Nothing passes it but the Host."), `evt:lever_nw` / `evt:lever_ne` (switch: opens the rib
gate, text "A rib gate grinds up onto the dais."), `evt:gate_nw` / `evt:gate_ne` (locked text from the dais side:
"Barred from the bastion."), `evt:kennel_gate` (opening the jaw gate: the pens' doors open, group 116 wakes),
`evt:cradle_hatch_1..6` (egg clusters, as D04), `evt:exit_brand` (plate in the Hold, condition the gate shut:
teleport to (0, -400, 0) facing south), `evt:gate_spent` (load: with the Directive done, hide the vortex and show the
dead ring, no surges), `evt:black_pool` (`Hesper.blackIchorPool()`), chests, the four casks
(`Hesper.drinkCask('might' | 'endurance' | 'personality' | 'luck')`).

Doors: `door:guard_w`, `door:guard_e`, `door:sw`, `door:se` (jaw doors, open both ways), `door:kennel_gate` (jaw
gate), `door:pens` (four hinged barred-picture doors, H-28), `door:gate_nw`, `door:gate_ne` (rib gates, lever only),
`door:cradle_stair`, `door:pool`, `door:hatchery` (irises), `door:armoury`, `door:muster`, `door:den`, `door:cache`
(`secret: true`), `door:hold` (the vortex face; opens by the collapse).

## Directive hooks

- **Shut the Gate** (W, new): `when: {killed: [gatekeeper]}`, items Gatekeeper's Gorget, sets `d11_cleared` 120041;
  its done bit is the map-2 outdoor surge switch.
- Black Ichor Pool: `Hesper.blackIchorPool()` in the Spawning Font.

## Paint targets (lane K2)

1. **d11_a, the Gate Yard** (5) = the concept painting: from the passage's mouth at (0, 1100, eye) looking north:
   the cradle ranks left, the siege engines, the lava-cracked floor, the stair rising to the vortex in its horn
   crown, the eclipse above.
2. **d11_b, an anchor** = the South-West Anchor (8) from its yard door at (-1900, 1664, eye) looking west: the horn in
   its lava socket, the Pit Lord, the cable rising through the wall slot.
3. **d11_c, the Cradle Hall** (19) from the Cradle Stair's foot at (2500, -192, -384 + eye) looking east down the
   ranks of cradles.
   Worth a fourth: the Portal Dais (7) from the stair's top at (0, 4850, 384 + eye) looking up at the ring.

## Outdoor entrance

- **Where:** map 2's Crown caldera, west of the Hive-Ship crater, cell (86, 42) (map 2's layout,
  concept/map2/design.py, is authoritative).
- **Facing:** the door faces **south**, onto the caldera road from the west pass, which passes about 2 cells south-east
  of it at (88, 44) on its way to the north rim; the party walks north into the gatehouse.
- **Footprint:** the gatehouse front: a curtain wall of black chitin and horn 6 cells wide × 2 deep (3,072 × 1,024)
  with a horn-toothed arch 384 wide in its middle; behind it the portal's horn crown, 2 cells across, rises above the
  wall (BModel, about 2,400 high, K8) with the vortex glow on the clouds, so the gate reads from the Shelf through the
  Crown Shield (H-71). Keep 8 × 6 cells clear behind the front for the crown's silhouette.
- **State:** after Shut the Gate the outdoor ring swaps to its dead state (no glow) and the surges stop.

## Requests and open questions

- **W:** map row 9221, the slots, rows Harrower, Lancer, Siege Turret, Gatekeeper (MAP2_CREATURES.md), the Directive,
  the surge Lua (`Hesper.gateSurge()`: count group 115, pick the next pair), the cask and pool hooks. **K7 (map 2):**
  the Gatekeeper, Harrowers, Lancers, Siege Turret (H-4 routes). **K6:** `hh_spawn_cradle` (a ribbed bone cradle with a
  flesh sling, the painting's left; dressing and the cradle hall's ranks), `hh_anchor_horn` (destructible horn with
  glowing veins, intact and broken), the Kreegan siege engine (dressing), the fallen cable. **K8:** `hh_demon_gate`
  (the ring and horn crown, indoor and outdoor, intact and dead) and the portal face. **T:** `hh_portal` (an animated
  fire-vortex picture showing a green-sky world, as the painting).
- **Taken without asking:** the surges are timed summons capped at 12 alive, not a spawn slot (cheapest, and a
  scenario can count them); the north anchors need the ramparts first (lever gates) so the party learns the walls; the
  Gatekeeper is placed hidden and revealed (no summon), so his leash and name come from the placement; the cinematic
  plays only for the collapse (one new cinematic), the step-through is text plus a short optional one.
