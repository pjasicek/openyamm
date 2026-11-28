# D08 The Hellforge (`hh_d08.blv`, map 9218): plan

Lane K3b, 2026-11-25. Build source for `maps/d08/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "The Kreegan
war-forge: molten channels in the floor, hammers and crucibles on chains, racks of green-edged blades and heavy
blasters." Fight (decider H-74, replacing the concept's shield): the Forgemaster has no shield; each living capacitor column
heals him every few seconds along its cable, so every column the party kills shortens the fight. Reward: a guaranteed Kreegan weapon. Directive "Bank the Forge".
Entrance: a horn gate in the Shelf's west cliff, facing east onto the cliff road (map-2 cell (38, 68),
concept/map2/design.py).

![plan](plan.png)

## Purpose and size

- **Size class M**, the Shelf's first dungeon (Threat III). Target 35-50 minutes.
- <!-- stats -->
28 rooms (2 secret), 30 links; footprint 10,898 × 11,808 units; floor area 41.9 million square units; floor heights -1152, -768, -384, 0.
<!-- /stats -->
- Floor area is a little over the M band (D07 35.9 M) because the Smelting Floor and the Anvil Hall are the forge's
  two big set pieces; the cheapest cut is the Arming Yard (3,072 → 2,560 wide) and the Slag Pits (1,600 → 1,280).
- **Four levels, three walked:** the works (0: gate, ore, bellows), the forge (-384: the Smelting Floor and its two
  wings), the yard (-768: Arming Yard, Proving Range, Anvil Hall); the Slag Pits under the west wing (-1152).
- **The shape:** the forge runs from the cliff face deep into the rock (the BLV's south; the transition turns the party). A straight spine
  (Gate → Ore Hall → Slag Ramp → Smelting Floor → Hall Stair → Arming Yard → Anvil Hall) with a wing either side at
  each level. The four capacitor bays sit at the four ends of the wings: **North** (east of the Ore Store, 0),
  **West** (off the Quench Pools, -384), **East** (off the Armoury, -384), **South** (off the Slag Pits, -1152).
- **Loops:** Ore Hall → Bellows → Bellows Ramp → Quench Pools → West Conveyor → Smelting Floor, and the same on the
  east through the Ore Store, Ore Chute and Armoury; Arming Yard → Slag Stair → Slag Pits → Quench Drain → Quench
  Pools → Smelting Floor → Hall Stair → Arming Yard.
- **Vertical moments:** the Slag Ramp's first view of the Smelting Floor's channels and crucibles; the drop hammers
  and the pouring crucibles; the Quench Drain's long fall to the Slag Pits.
- **Secrets:** the Soot Cache (behind the bellows) and the Reject Bin (behind the Proving Range's targets).
- **No softlock:** every door opens both ways; the only sealed door is the vault's, behind the boss. The Forge Lift in
  the vault returns the party to the gate.
- **Lava walk (H-59):** every lava surface (the Smelting Floor's channels, the slag pools, the forge mouth behind its
  grate) lies inside a room the party walks anyway; no gate, column or chest is reached only across lava, so Ember
  Skin skips nothing.

## Themes

The painting (concept/site/art/d08_hellforge.webp): triangle-tiled chitin floors with glowing crust seams, red flesh
panels framed by purple-black chitin with bone horn tusks on the piers, iron machinery, green capacitor glass. Kit
(maps/kit.py, lanes KD/KD2): `hive_bays` with `pier_base` and `split`, `rib_vault`, `horn`; no texture over 45 % of a
room's wall area. The ramps are ramps, not steps (stair risers count as wall).

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `forge_gate` | `hh_basblk` | band 128 `hh_basraw`; ends 64 `hh_horn` | `hh_obsflr` | `hh_chitpan` | (exit only) / `hh_horn` |
| `works` | `hh_chitpan` | band 96 `hh_basraw`; ends 64 `hh_chitgir`; `hh_wariron` panels between the piers | `hh_chitfl`; belt tops `hh_grate` | `hh_wariron` between `hh_chitgir` beams | `hh_wariron` / `hh_chitgir` |
| `foundry` | `hh_fleshcm` panels in `hh_chitpan` bays | band 128 `hh_basblk`; frieze `hh_chitgir` | `hh_chitfl`, edges `hh_lavacrt`; channels lava `lavatyl` | `hh_chitpan` with `hh_chitgir` rib vault | - / `hh_chitgir` |
| `quench` | `hh_chitpan` | band 128 `hh_basblk`; panels `hh_fleshcm` | `hh_chitfl`; troughs `hh_ichor` | `hh_wariron` | `hh_wariron` / `hh_chitgir` |
| `capacitor` | `hh_chitpan` | band 128 `hh_wariron`; frieze 64 `hh_chitgir` | `hh_grate` | `hh_chitgir` ribs over `hh_chitpan` (dome_ribs) | `hh_wariron` / `hh_chitgir` |
| `armoury` | `hh_wariron` | band 96 `hh_basblk`; `hh_chitpan` piers | `hh_obsflr` | `hh_chitpan` | `hh_wariron` / `hh_chitgir` |
| `yard` | `hh_basblk` | band 128 `hh_basraw`; `hh_chitgir` frieze | `hh_chitfl` | `hh_basraw` (cut rock) with `hh_chitgir` beams | `hh_jawdoor` / `hh_horn` |
| `slag` | `hh_basraw`, `rough: {step: 128, depth: 48}` | band 160 `hh_lavacrt` (glowing foot); top band 128 `hh_basblk` | `hh_lavacrt`; pools lava `lavatyl` | `hh_basraw` | `hh_wariron` / `hh_basblk` |
| `cistern` | `hh_basblk` | band 64 `hh_chitgir`; `hh_wariron` pipe panels | `hh_chitfl` | `hh_fleshcm` | - |
| `anvil` | `hh_fleshcm` panels in `hh_chitpan` bays | band 128 `hh_basblk`; piers with `hh_horn` tusks | `hh_obsflr`; trenches `hh_grate` | `hh_chitpan` with a bone and chitin rib vault | `hh_jawdoor` / `hh_horn`; vault shutter `hh_wariron` |

Mist (scene `mist`, devdocs/MIST.md): steam over the Quench Pools' troughs, a low heat haze over the Smelting Floor's
channels and the slag pools.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:gate` | Gate of Horns | 896 × 704 | 0 | 512 | forge_gate | Arrival; exit in the north wall to the Shelf (the gate in the cliff). A horn arch over the exit (four `horn` tusks 280 high, two each side). 2 Kreegan Troopers (placed, guard post, group 50). 2 fire bowls by the exit (600, orange). |
| 2 | `room:ore_hall` | Ore Hall | 2560 × 896 | 0 | 640 | works | Four conveyor belts E-W (platforms rise 48, `hh_grate` tops, iron sides): rect(±384 … ±1280, -1120, -992) and rect(±384 … ±1280, -1440, -1312); the middle aisle x -384 … 384 stays free from the gate to the Slag Ramp. Star-iron ore crates on the belts (K6 star-iron shard props, static: the engine has no moving belts). Two Siege Turrets (HH Siege Turret A, group 51) on horn plinths (platforms 192 square, rise 64) at (-1100, -1520) and (1100, -1520), facing north up the hall. 1 Kreegan pack (slot 1). Lights: 4 fire bowls (500) at the belt ends, the ore glow (2 × 400, [255, 140, 60]). |
| 3 | `room:bellows` | The Bellows | 1440 × 768 | 0 | 512 | works | Two great bellows (membrane bags `hh_skin` on chitin frames, K6 dressing) breathing into iron pipes that run south through the floor; the forge's wheeze is loudest here (sound loop). 1 Cinderling pack (slot 3, the stokers). The Soot Cache's secret leaf is in the west wall. Lights: 2 ember grates in the floor (`hh_grate` panels 256 square, 450, [255, 120, 40]). |
| 4 | `room:soot` | Soot Cache *(secret)* | 608 × 480 | 0 | 288 | works | Secret. A stoker's hoard behind the bellows. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, 3,000 gold). 1 ember grate (350). |
| 5 | `room:bellows_ramp` | Bellows Ramp | 320 × 1952 | 0 → -384 (s) | 320 | works | Ramp down to the south (no steps), ceiling slopes with it; the bellows pipes run along its east wall. 1 Cinderling pack (slot 3). Unlit except the pipes' glowing seams (2 × 300). |
| 6 | `room:ore_store` | Ore Store | 1440 × 768 | 0 | 448 | works | Heaps of star-iron ore (props) and broken crucibles. Hoard Gizzard (treasure 6). 1 Kreegan pack (slot 1). 2 fire bowls (500). |
| 7 | `room:conduit_n` | North Conduit Run | 1184 × 256 | 0 | 320 | capacitor | A cable gallery: the North Column's green cable trench along the floor's south edge. 1 Lancer pack (slot 2). Lit by the trench (2 × 300, green). |
| 8 | `room:bay_n` | North Capacitor Bay | 946 × 946 | 0 | 576 | capacitor | Column 1: the capacitor column (HH Capacitor Column A, group 41) on a 3-step grate plinth (platforms 384, 256, 160 square, rise 32 each) at the centre: a crackling chitin-and-alloy pillar 448 high, green-white arcs to two horn electrodes on the walls. Its light (900, [140, 255, 120], pulse 1.6) goes out when it dies; a green cable trench (sunken level 96 wide, -32, `hh_grate` over a green glow) runs out of the bay toward the Anvil Hall. 1 Heavy Lancer (HH Lancer B, placed) guards it. |
| 9 | `room:ore_chute` | Ore Chute | 320 × 1952 | 0 → -384 (s) | 320 | works | Ramp down to the south beside a dry ore chute (a sloping iron trough on the west wall). 1 Kreegan pack (slot 1). Unlit. |
| 10 | `room:slag_ramp` | Slag Ramp | 512 × 1472 | 0 → -384 (s) | 384 | foundry | The main way down: a ramp to the south (no steps), its edges crusted `hh_lavacrt`; ceiling slopes with it. Heat shimmer and the Smelting Floor's glow ahead. |
| 11 | `room:smelting` | The Smelting Floor | 2304 × 2720 | -384 | 768 | foundry | Painting d08 (the concept). A raised chitin walkway (platform rect(-256, -5888, 256, -3168), rise 32, `hh_chitfl`, triangle-tiled) down the middle between two molten channels (sunken levels rect(-640, -5632, -288, -3424) and rect(288, -5632, 640, -3424) at -448, lava `lavatyl`: Fire damage as lava). Side floors at -384 with four anvils under drop hammers (movers: iron blocks 256 square hanging on chain decorations, travel [0, 0, -320] and back every 5 s, `hh_wariron`) at (±832, -3800) and (±832, -5200). Two crucibles on chains over the channels at (±464, -4500) (rotating movers: tilt 35° every 12 s and pour; a lava-fall wall panel shows for 3 s). Horned arches (rib vault in `hh_chitgir`, horn tusks on the piers) under a raised ceiling (level 1024 over the walkway). Capacitor lanterns (green glass in chitin cages, K6) on the four corner piers. 2 Lancer packs (slot 2), 1 Kreegan pack (slot 1), Cinderlings in the channels (slot 3, fire-immune). Lights: the channels (4 at height -420, 800, [255, 110, 30], pulse 0.2), the crucible pours (2 × 900 while pouring), the lanterns (4 × 400, [140, 255, 120]). |
| 12 | `room:conveyor_w` | West Conveyor | 1120 × 384 | -384 | -64 | works | Belt tunnel to the Quench Pools (a belt platform along the north wall, rise 48). 1 Cinderling pack (slot 3). Unlit. |
| 13 | `room:quench` | Quench Pools | 1216 × 1728 | -384 | 384 | quench | Three quench troughs of hive ichor (sunken levels at -448, `hh_ichor`, harmless and glowing; steam mist volume over them, devdocs/MIST.md): rect(-3328, -4224, -2592, -3968), rect(-3328, -4768, -2592, -4512) and rect(-3328, -5248, -2592, -5056); blades cool on racks between them. Ichor cask (Endurance, sickly green) on a quench plinth (platform 192 square, rise 96) at (-3424, -3776). 1 Kreegan pack (slot 1) and 2 Pyre-Magogs (HH Pyre-Gog B, placed, group 52). Lights: the troughs (3 × 500, [255, 70, 40], pulse 0.15). |
| 14 | `room:bay_w` | West Capacitor Bay | 946 × 946 | -384 | 192 | capacitor | Column 2: the capacitor column (HH Capacitor Column A, group 42) on a 3-step grate plinth (platforms 384, 256, 160 square, rise 32 each) at the centre: a crackling chitin-and-alloy pillar 448 high, green-white arcs to two horn electrodes on the walls. Its light (900, [140, 255, 120], pulse 1.6) goes out when it dies; a green cable trench (sunken level 96 wide, -32, `hh_grate` over a green glow) runs out of the bay toward the Anvil Hall. 1 Lancer pack (slot 2). |
| 15 | `room:drain` | Quench Drain | 384 × 1440 | -384 → -1152 (s) | -64 | slag | Ramp down to the south (no steps) along a runnel of spent ichor (a 96 wide liquid strip down its west side, glowing). Falls 768 over 1,440: the steepest walk in the forge. Unlit except the runnel (2 × 300). |
| 16 | `room:conveyor_e` | East Conveyor | 1120 × 384 | -384 | -64 | works | Belt tunnel to the Armoury, finished blades in crates on the belt. 1 Lancer pack (slot 2). Unlit. |
| 17 | `room:armoury` | The Armoury | 1216 × 1728 | -384 | 384 | armoury | Racks of green-edged blades and heavy blasters along all four walls (wall decorations; forge-locked: "The racks are sealed with forge-locks. Only the Forgemaster carries the key."). Ichor cask (Might, blood red). War Coffer (treasure 6, 4 items). 3 Heavy Lancers (HH Lancer B, placed, group 53) arming. Lights: 4 capacitor lanterns (400, green), 2 fire bowls (500). |
| 18 | `room:bay_e` | East Capacitor Bay | 946 × 946 | -384 | 192 | capacitor | Column 3: the capacitor column (HH Capacitor Column A, group 43) on a 3-step grate plinth (platforms 384, 256, 160 square, rise 32 each) at the centre: a crackling chitin-and-alloy pillar 448 high, green-white arcs to two horn electrodes on the walls. Its light (900, [140, 255, 120], pulse 1.6) goes out when it dies; a green cable trench (sunken level 96 wide, -32, `hh_grate` over a green glow) runs out of the bay toward the Anvil Hall. 1 Kreegan pack (slot 1, Overseers). |
| 19 | `room:hall_stair` | Hall Stair | 512 × 1440 | -384 → -768 (s) | -64 | foundry | Ramp down to the south (no steps: stair risers count as wall in the texture share), ceiling slopes with it. Lava runnels along both feet (32 wide, glowing). |
| 20 | `room:yard` | Arming Yard | 3072 × 1312 | -768 | 512 | yard | Where machines are armed: the Bulwark (HH Bulwark C, group 45) stands in a gantry cradle (chitin frame, K6 or platforms) at (0, -7950) and wakes when the party steps off the Hall Stair (floor plate rect(-256, -7648, 256, -7424)). 2 Hellmaws (HH Hound C, placed, chained by the east wall, group 54). 1 Lancer pack (slot 2). Unarmed turret shells as dressing. The Anvil Hall's jaw door in the south wall. Lights: 4 fire bowls (600), a gantry lamp over the cradle (700). |
| 21 | `room:range` | Proving Range | 1792 × 800 | -768 | -384 | armoury | A blaster test range: bone-husk target dummies along the east end, scorch marks. 1 Siege Turret (HH Siege Turret A, placed, group 55) on a plinth at (3200, -7984) facing west, 2 Crown Lancers (HH Lancer C, placed, group 55). The Reject Bin's secret leaf is behind the middle target in the east wall. Lights: 2 capacitor lanterns (400, green). |
| 22 | `room:reject` | Reject Bin *(secret)* | 576 × 544 | -768 | -480 | armoury | Secret. Misfired blasters and cracked blades. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). 1 lantern (300, green). |
| 23 | `room:slag_stair` | Slag Stair | 1472 × 384 | -768 → -1152 (w) | -448 | slag | Ramp down to the west (no steps), crusted `hh_lavacrt`; ceiling slopes with it. Unlit except the crust seams. |
| 24 | `room:slag_pits` | Slag Pits | 1600 × 2592 | -1152 | 128 | slag | Where the forge dumps its slag: two slag pools (sunken levels at -1216, lava `lavatyl`) rect(-4416, -9216, -3840, -8576) and rect(-3904, -7872, -3328, -7104) with basalt causeways round them (the rest of the floor). Cave walls (rough 128/48). 2 Pyre-Gogs (HH Pyre-Gog C, placed, group 56) on a ledge (level rect(-4672, -7520, -4224, -6880) at -960, reached by a flight from (-4448, -7790)), 1 Cinderling pack (slot 3). Spoils Cage (treasure 6). Lights: the pools (2 × 900, pulse 0.2). |
| 25 | `room:bay_s` | South Capacitor Bay | 946 × 946 | -1152 | -576 | capacitor | Column 4: the capacitor column (HH Capacitor Column A, group 44) on a 3-step grate plinth (platforms 384, 256, 160 square, rise 32 each) at the centre: a crackling chitin-and-alloy pillar 448 high, green-white arcs to two horn electrodes on the walls. Its light (900, [140, 255, 120], pulse 1.6) goes out when it dies; a green cable trench (sunken level 96 wide, -32, `hh_grate` over a green glow) runs out of the bay toward the Anvil Hall. 1 Kreegan pack (slot 1). |
| 26 | `room:cistern` | Coolant Cistern | 1248 × 1152 | -1152 | -384 | cistern | The Black Ichor Pool: sunken level 12-gon r 384 at (-5328, -8000), floor -1216, black ichor (liquid), the pool-rim prop (deco:x_pool_black) round it; click: Hive Sight + a brood wave. Coolant pipes (iron) down the walls into it. 1 Kreegan pack (slot 1). Light: the pool's sickly glow (height -1100, 900, [120, 200, 60], pulse 0.15). |
| 27 | `room:anvil` | The Anvil Hall **(boss)** | 2816 × 2272 | -768 | 896 | anvil | The Forgemaster (HH Forgemaster, group 40, leash 900 to the dais) at his anvil on a stepped dais (platforms rect(-768, -10624, 768, -10048) rise 64 and rect(-512, -10624, 512, -10304) base 64 rise 64). Four green cable trenches (sunken levels at -800, `hh_grate` over a green glow) run from four conduit sockets in the west and east walls into the dais: rect(-1408, -10176, -768, -10080), rect(-1408, -10496, -768, -10400) and their mirrors; each has its own light (500, [140, 255, 120]) that dies with its column. The Great Forge in the south wall: a forge mouth 768 wide (x -384 … 384) behind an `hh_grate` grille with a lava fall behind it (liquid wall panel, light 1400, [255, 100, 30], pulse 0.25). Two drop hammers over anvils at (±1000, -9400) (as the Smelting Floor's). 2 Siege Turrets (HH Siege Turret A, placed, group 57) on the south chamfers at (±1200, -10700), facing north. Horned arches over a raised ceiling (level 1280 over rect(-1024, -10624, 1024, -9120)). |
| 28 | `room:vault` | Forge Vault | 768 × 768 | -768 | -384 | armoury | Sealed until the Forgemaster dies. His own rack: the guaranteed Kreegan weapon (paid by W's kill hook, H-12) shown on a lit rack, War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage (treasure 6). The Forge Lift: a plate rect(832, -11744, 1088, -11488) that lifts the party back to the Gate (teleport to (0, -300, 0), facing north) once the Forgemaster is dead. 2 lanterns (400, green). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-448, -704], [448, -704], [448, 0], [-448, 0]]` |
| 2 | `[[-1280, -1632], [1280, -1632], [1280, -736], [-1280, -736]]` |
| 3 | `[[-2752, -1632], [-1312, -1632], [-1312, -864], [-2752, -864]]` |
| 4 | `[[-3392, -1504], [-2784, -1504], [-2784, -1024], [-3392, -1024]]` |
| 5 | `[[-2720, -3616], [-2400, -3616], [-2400, -1664], [-2720, -1664]]` |
| 6 | `[[1312, -1632], [2752, -1632], [2752, -864], [1312, -864]]` |
| 7 | `[[2784, -1376], [3968, -1376], [3968, -1120], [2784, -1120]]` |
| 8 | `ngon((4473, -1248), 512, 8)` |
| 9 | `[[2400, -3616], [2720, -3616], [2720, -1664], [2400, -1664]]` |
| 10 | `[[-256, -3136], [256, -3136], [256, -1664], [-256, -1664]]` |
| 11 | `[[-1152, -5888], [1152, -5888], [1152, -3168], [-1152, -3168]]` |
| 12 | `[[-2304, -4704], [-1184, -4704], [-1184, -4320], [-2304, -4320]]` |
| 13 | `[[-3552, -5376], [-2336, -5376], [-2336, -3648], [-3552, -3648]]` |
| 14 | `ngon((-4057, -4512), 512, 8)` |
| 15 | `[[-3456, -6848], [-3072, -6848], [-3072, -5408], [-3456, -5408]]` |
| 16 | `[[1184, -4704], [2304, -4704], [2304, -4320], [1184, -4320]]` |
| 17 | `[[2336, -5376], [3552, -5376], [3552, -3648], [2336, -3648]]` |
| 18 | `ngon((4057, -4512), 512, 8)` |
| 19 | `[[-256, -7360], [256, -7360], [256, -5920], [-256, -5920]]` |
| 20 | `[[-1536, -8704], [1536, -8704], [1536, -7392], [-1536, -7392]]` |
| 21 | `[[1568, -8384], [3360, -8384], [3360, -7584], [1568, -7584]]` |
| 22 | `[[3392, -8256], [3968, -8256], [3968, -7712], [3392, -7712]]` |
| 23 | `[[-3040, -8384], [-1568, -8384], [-1568, -8000], [-3040, -8000]]` |
| 24 | `[[-4672, -9472], [-3072, -9472], [-3072, -6880], [-4672, -6880]]` |
| 25 | `ngon((-3872, -9977), 512, 8)` |
| 26 | `[[-5952, -8576], [-4704, -8576], [-4704, -7424], [-5952, -7424]]` |
| 27 | `[[-1024, -11008], [1024, -11008], [1408, -10624], [1408, -9120], [1024, -8736], [-1024, -8736], [-1408, -9120], [-1408, -10624]]` |
| 28 | `[[576, -11808], [1344, -11808], [1344, -11040], [576, -11040]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Gate of Horns | 2 Ore Hall | opening **critical** | 320 | 0, -720 |  |
| 2 Ore Hall | 3 The Bellows | opening | 288 | -1296, -1248 |  |
| 3 The Bellows | 4 Soot Cache | secret door | 192 | -2768, -1264 | Soot-black iron leaf; perception 15. |
| 3 The Bellows | 5 Bellows Ramp | opening | 256 | -2560, -1648 |  |
| 5 Bellows Ramp | 13 Quench Pools | opening | 256 | -2560, -3632 |  |
| 2 Ore Hall | 6 Ore Store | opening | 288 | 1296, -1248 |  |
| 6 Ore Store | 7 North Conduit Run | door | 224 | 2768, -1248 | Iron door (`hh_wariron`), opens both ways. |
| 7 North Conduit Run | 8 North Capacitor Bay | opening | 224 | 3984, -1248 |  |
| 6 Ore Store | 9 Ore Chute | opening | 256 | 2560, -1648 |  |
| 9 Ore Chute | 17 The Armoury | opening | 256 | 2560, -3632 |  |
| 2 Ore Hall | 10 Slag Ramp | opening **critical** | 384 | 0, -1648 |  |
| 10 Slag Ramp | 11 The Smelting Floor | opening **critical** | 384 | 0, -3152 |  |
| 11 The Smelting Floor | 12 West Conveyor | opening | 288 | -1168, -4512 |  |
| 12 West Conveyor | 13 Quench Pools | opening | 288 | -2320, -4512 |  |
| 13 Quench Pools | 14 West Capacitor Bay | door | 224 | -3568, -4512 | Iron door, opens both ways. |
| 13 Quench Pools | 15 Quench Drain | opening | 256 | -3264, -5392 |  |
| 11 The Smelting Floor | 16 East Conveyor | opening | 288 | 1168, -4512 |  |
| 16 East Conveyor | 17 The Armoury | opening | 288 | 2320, -4512 |  |
| 17 The Armoury | 18 East Capacitor Bay | door | 224 | 3568, -4512 | Iron door, opens both ways. |
| 11 The Smelting Floor | 19 Hall Stair | opening **critical** | 384 | 0, -5904 |  |
| 19 Hall Stair | 20 Arming Yard | opening **critical** | 384 | 0, -7376 |  |
| 20 Arming Yard | 21 Proving Range | opening | 288 | 1552, -7984 |  |
| 21 Proving Range | 22 Reject Bin | secret door | 192 | 3376, -7984 | Behind the middle target; perception 15. |
| 20 Arming Yard | 23 Slag Stair | opening | 288 | -1552, -8192 |  |
| 23 Slag Stair | 24 Slag Pits | opening | 288 | -3056, -8192 |  |
| 15 Quench Drain | 24 Slag Pits | opening | 256 | -3264, -6864 |  |
| 24 Slag Pits | 25 South Capacitor Bay | door | 224 | -3872, -9488 | Iron door, opens both ways. |
| 24 Slag Pits | 26 Coolant Cistern | opening | 256 | -4688, -8000 |  |
| 20 Arming Yard | 27 The Anvil Hall | door **critical** | 512 | 0, -8720 | The jaw door (`hh_jawdoor`), opens both ways. |
| 27 The Anvil Hall | 28 Forge Vault | sealed until the boss dies **critical** | 384 | 800, -11024 | Iron shutter in the south wall east of the Great Forge; opens when group 40 dies. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Gate → 2 Ore Hall → 10 Slag Ramp → 11 Smelting Floor → 19 Hall Stair → 20 Arming Yard → (jaw door) 27 Anvil Hall → (sealed) 28 Forge Vault**
2 ↔ 3 Bellows ↔ (secret) 4 Soot Cache;  3 ↔ 5 Bellows Ramp ↔ 13 Quench Pools ↔ (door) 14 West Bay [column 2]
2 ↔ 6 Ore Store ↔ (door) 7 North Conduit Run ↔ 8 North Bay [column 1];  6 ↔ 9 Ore Chute ↔ 17 Armoury ↔ (door) 18 East Bay [column 3]
11 ↔ 12 West Conveyor ↔ 13;  11 ↔ 16 East Conveyor ↔ 17
13 ↔ 15 Quench Drain ↔ 24 Slag Pits ↔ (door) 25 South Bay [column 4];  24 ↔ 26 Coolant Cistern (Black Ichor Pool)
20 ↔ 23 Slag Stair ↔ 24;  20 ↔ 21 Proving Range ↔ (secret) 22 Reject Bin
```

## Monsters

Map slots (W): slot 1 `HH Kreegan` tier 3 (Troopers and Overseers), 2-3, weight 35; slot 2 `HH Lancer` tier 2 (A and
B), 2-3, weight 40; slot 3 `HH Cinderling` tier 3 (Crucible Imps, the stokers), 4-6, weight 25. Placed: the gate
guard (2 Troopers), five Siege Turrets (Ore Hall 2, Range 1, Anvil Hall 2), the Bulwark, 2 Hellmaws, 2 Pyre-Magogs,
2 Pyre Zealots, 3 Heavy Lancers in the Armoury, 2 Crown Lancers and 1 Heavy Lancer, the four columns, the
Forgemaster. Levels per H-72: the Shelf's first packs near map 1's top (100-110), bosses 125-145; existing map-1
rows (Kreegan, Cinderlings, Pyre-Gogs, hounds) keep their levels and LowerToEqual bolstering raises them.

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Lancer` A/B/C | Lancer, Heavy Lancer, Crown Lancer | 100 / 108 / 115 | reach-320 lance and lance bolt; Standard shield on B and C |
| `HH Siege Turret A` | stationary cannon on a plinth | 105 | slow Fire shell, blast 256; turns to the party |
| `HH Bulwark C` | walking siege machine | 120 | slow, never staggers, mine racks; Light-grade shield |
| `HH Capacitor Column A` | stationary, no attack | 110, hp ×3 | no shield link (H-74): while it lives the Forgemaster's heal timer counts it; Air-immune, fire 0 |
| `HH Forgemaster` (boss) | Lancer ×1.5, forge apron, thunder maul | 130, hp ×7, xp ×7 | grounded, slam with knockback (`charge` with `use_melee`); no shield; healed by living columns (Lua, below); leash 900 to the dais |

About 75 monsters when the map fills (18 spawn markers, 20 placed, the boss), plus the Lancers the forge sends during
the fight.

## The boss: the Forgemaster, step by step

1. **The read.** Through the jaw door from the Arming Yard (step plate inside the door, once): "The Forgemaster turns
   from his anvil. Green fire runs into him along four cables from the walls." Sets `in_anvil`. The four cable
   trenches glow green from the west and east walls into the dais; the Great Forge roars behind him.
2. **Fed by the forge.** He has no shield (H-74): every hit lands. Every 4 s while he lives, `evt:forge_heal`
   (Lua, K10 `Hesper.forgeHeal()`) heals him 1 % of his hit points for each living column (groups 41-44; four
   columns: 4 % every 4 s, faster than most parties hurt him). Each heal is shown: the trench of each living column
   flashes bright green (its light pulses to 900 for 0.5 s) and green arcs leap from the trench ends to him (a green
   light on him plus the spark particle effect, scale 1.5). He is leashed 900 to his dais (the Ossuary Tyrant lesson:
   a boss that chases stands in the doorway), so the party can always leave. His slam knocks back; the two turrets on the south chamfers shell the hall; the drop hammers fall every 5 s
   on their anvils (60 Physical to a party on the plate under one).
3. **The forge answers.** Every 20 s while `in_anvil` is set and he lives, each living column sends one fresh Lancer
   (`HH Lancer A`, group 46) through the jaw door from the yard's gantry (`evt:arm_1..4`, condition that column alive,
   `summon {slot: 2, count: 1}` at (0, -8500)). Four columns: four Lancers each time. The party learns that the
   columns are the real fight.
4. **Cutting the columns.** The four bays lie at the four ends of the forge. Each column death (`evt:column_<k>_dead`,
   timer 2 s, once, `kills: {group: 40 + k}`): camera shake (0.6 for 1 s), text "A capacitor column bursts. Far off,
   one of the Forgemaster's cables goes dark. (n of 4)", the bay's green light goes out, and so does that column's
   trench light in the Anvil Hall (the party sees his feed die from the door): his healing drops by a quarter.
5. **Starved.** With all four dead (`evt:forge_starved`, `kills` on groups 41-44): text "The last cable goes dark.
   Nothing mends the Forgemaster now." No more heals, no more Lancers. A party may also out-damage the heals with
   columns still standing; the fight is only longer.
6. **Death.** `evt:forgemaster_dead` (timer 2 s, once, `kills: {group: 40}`): heavy shake (0.9 for 1.5 s), the Great
   Forge's light drops to embers (light to 400), the vault's iron shutter rises ("The forge-lock on the vault
   falls open."). Lane W's kill hook completes **Bank the Forge**, sets `d08_cleared` (120038) and pays the
   guaranteed Kreegan weapon (H-12). The Armoury's racks stay dressing (their text changes to "The forge-locks hang
   open; the best blade is already in your hands."). The Forge Lift in the vault now works.

## Wiring list

`evt:arrive` (load, once: "The Hellforge. The rock itself is hot, and somewhere below, hammers fall."), `evt:exit`,
`evt:bulwark_wake` (plate at the Hall Stair's foot: the Bulwark leaves its cradle, text "The gantry releases its
machine."), `evt:hammer_1..6` (timer 5 s: mover down and up, 60 Physical to a party on the plate under it, the four
Smelting Floor hammers and the two in the Anvil Hall), `evt:crucible_1..2` (timer 12 s: tilt mover, pour panel 3 s,
light), `evt:anvil_enter`, `evt:arm_1..4` (timer 20 s), `evt:forge_heal` (timer 4 s), `evt:column_1..4_dead`, `evt:forge_starved`,
`evt:forgemaster_dead`, `evt:vault` (locked text "A forge-locked shutter. The lock glows with the Forgemaster's
mark."), `evt:racks` (Armoury text before and after), `evt:forge_lift` (plate in the vault, condition group 40 dead:
teleport to the Gate), `evt:lava_on/off/lava` (the channels and the slag pools: lava damage while standing in them),
`evt:black_pool` (`Hesper.blackIchorPool()`), chests, the four casks (`Hesper.drinkCask('might' | 'endurance' |
'accuracy' | 'speed')`, rows `hh_ichor_cask_<stat>`).

Doors: `door:conduit_n`, `door:bay_w`, `door:bay_e`, `door:bay_s` (iron, open both ways), `door:anvil` (jaw door,
open both ways), `door:vault` (iron shutter, sealed), `door:soot`, `door:reject` (`secret: true`). Movers:
`mover:hammer_1..6`, `mover:crucible_1..2`.

## Directive hooks

- **Bank the Forge** (W, new; design page Directive list): `when: {killed: [forgemaster]}`, a Kreegan weapon (the
  guaranteed reward), experience 150k, sets `d08_cleared` 120038.
- Black Ichor Pool: `Hesper.blackIchorPool()` as on map 1.

## Paint targets (lane K2)

The concept painting is the Smelting Floor; the builder blocks out these three and asks Codex for paint-overs:

1. **The Smelting Floor** (11) from the Slag Ramp's foot at (0, -3260, -384 + eye) looking south along the walkway:
   the channels either side, the crucibles on chains pouring, the drop hammers, the horned arches, the Hall Stair's
   glow at the far end (= the concept painting).
2. **The Anvil Hall** (27) from the jaw door at (0, -8850, -768 + eye) looking south: the dais and the Forgemaster,
   the four green trenches converging on him, the Great Forge's grate and lava fall behind.
3. **A capacitor bay** (the West Bay, 14) from its door at (-3600, -4512, -384 + eye) looking west: the column on its
   grate plinth arcing to the horn electrodes.

## Outdoor entrance (for the map-2 layout)

- **Facing:** east (the door's outside face looks east onto the road from the Shelf camp to the Wyrm cliffs, which
  passes about 2-4 cells east of it; the party walks west into the cliff). The BLV's own north is not the map's: the
  outdoor transition turns the party.
- **Footprint:** a forge facade BModel built into the Shelf's west cliff (the Hellforge cliff area): 1,536 wide × 768 deep (3 × 1.5 cells),
  14 m high, the horn gate (opening 192 × 288, the BLV exit's size) in its middle; a terrace road 4 cells long in
  front of it. Two smoke stacks (BModels, 256 across, 2,000 high) rise from the cliff top behind it; the molten
  runoff falls from the forge into the gorge to its east (map 2's "Hellforge runoff", cell (48, 70), crossed by the
  basalt bridge).
- **Cell:** (38, 68) on the 160 grid (map 2's layout, concept/map2/design.py, is authoritative).
- **Outside:** 2 Heavy Lancers and a Siege Turret on the terrace guarding the gate.

## Requests and open questions

- **W/K10:** map row 9218 and its slots; rows `HH Lancer` A-C, `HH Siege Turret A`, `HH Bulwark C`, `HH Capacitor
  Column A` (no shield link), `HH Forgemaster` (no shield, leash); `Hesper.forgeHeal()` (1 % per living column every
  4 s, the trench flashes and the arc effect); the Directive and bit; the hammer and lava
  damage; the cask and pool hooks. **K7 (map 2):** Lancers and the Forgemaster (H-4 from `hes_lancer_codex`), the
  Bulwark, the column, the turret (MAP2_CREATURES.md). **K6:** capacitor lantern, great bellows, crucible on chains,
  drop hammer and anvil, blade and blaster racks (wall decorations), turret plinth, gantry cradle, star-iron ore heap.
- **Decided (H-74):** no shield; the columns heal him. **Taken without asking:** the columns stay stationary monster
  rows (not destructible decorations) so their deaths drive `kills` conditions; heal 1 % per column every 4 s (a dial
  for W's balance pass); the
  conveyors are static (no moving belts in the engine); the guaranteed weapon is paid by the kill hook (H-12), the
  racks stay dressing; the boss room is open from the start (as D06's Stomach) so the party sees the cables heal him
  before it goes hunting.
