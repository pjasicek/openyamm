# D14 The Brood Throne (`hh_d14.blv`, map 9224): plan

Lane K3b, 2026-11-25. Build source for `maps/d14/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening the way the Studio builds one, redraws `plan.svg`/`plan.png` and rewrites the tables
below). Concept: "The Descent through the planet's crust to the core, where the Hive Queen is rooted into the world.
Three levels: the crust tunnels, the root caverns, the throne." Fight: "The Hive Queen in three phases: brood waves,
then a shield fed by egg sacs, then the enraged queen. Her death is the finale cinematic, and the sky clears on all
four maps." Reward: the Queen's Eye (artifact), Hesper cleansed. Directive **End the Brood** (sets `cleansed` 120060
and `d14_cleared` 120044). Entrances: from D13's reactor room, and the Descent shaft in the caldera's north-east (map-2
cell (120, 44), concept/map2/design.py), sealed until Kill the Ship.

![plan](plan.png)

The drawing has one panel per level (plan_draw `panels`): rooms that change level (stairs, ramps, the throat) appear
in both panels they touch.

## Purpose and size

- **Size class L**, the planet's finale and its deepest place. Target 90-120 minutes.
- <!-- stats -->
55 rooms (4 secret), 58 links; footprint 12,672 × 15,680 units; floor area 88.1 million square units; floor heights -4736, -4608, -3840, -3072, -2304, -2048, -1536, -896, -384, 0.
<!-- /stats -->

| | Baa (6t6) | D05 Hall of Sins (L) | D14 (plan) |
| --- | --- | --- | --- |
| Rooms | 66 | 69 | 55 |
| Footprint | 14,688 × 11,136 | 13,504 × 11,659 | 12,672 × 15,680 (three levels stacked in part) |
| Floor area | 48.4 M | 69.5 M | 88.1 M, of which about 14 M is lava and tar (the throne's lava ring, the rift river, the fens) |
| Height range | about 3,000 (climbs) | 1,920 | 4,736 (descends) |

Fewer, larger rooms than the Hall: this is a descent through caverns, not a temple of chambers, and the finale's
arena alone is 9.5 M. Monster count follows D05's density (H-58: monsters per floor unit at Baa's rate); the
cheapest cuts if a play run finds empty floor are the Root Nexus (2816 → 2304 wide) and the two wing chambers
(Fens, Nurseries: 2048 × 2304 → 1792 × 1792).

### Levels

| Level | Floors | Rooms | What it is |
| --- | --- | --- | --- |
| 1 The crust | 0 → -384 (→ -896 at the stairs) | 1-16 | Basalt torn by the Hive-Ship's crash and the Kreegan dig: hull shards in the rock, lava seams and channels, the diggers' camp and bore. Three ways down: the Sinkhole (fast, one way, critical), the Bore's drill hole (one way) and the West Stair (walk, both ways) |
| 2 The root caverns | -896 → -2048 | 17-42 | The Queen's roots through rock and flesh. The Root Nexus at the centre, the Tar Fens (west, Gloamers), the Brood Nurseries (east, egg beds), the Marrow Pits (deep east, bones of eaten races). A Root Heart in each of the three wings; burning all three withers the Root Gate |
| 3 The throne | -1536 → -4736 | 43-55 | The Taproot Descent (two long runs and landings), the Root Throat through the last rock, the Court of Husks, the Queen's Stair and the Brood Throne over the planet's molten core; behind her the Heartroot (the way out) and her Hoard |

### The flow (MM style)

1. **Arrival** in the Reactor Breach from D13 (or at the Crater Shaft Foot from outside, once the ship is dead). The
   crust's halls are held by the Kreegan who dug the Queen's way up: Harrowers, Pit Lords, a dig camp.
2. **Down.** The Seam Hall's Sinkhole drops the party 512 into the Taproot Basin (one way, no damage). A party that
   wants the long way walks the West Lava Rift and the West Stair to the Rootfall Ledge; the Bore's drill hole is a
   third, one-way drop to the east wing. Every drop lands where an open walk leads back up (no softlock): the Basin
   → West Rootway → Rootfall Ledge → West Stair → Rift → Seam Hall.
3. **The roots.** The Root Slope leads down to the Root Nexus. Its north wall is the Root Gate, a knot of roots
   pumped by two Root Hearts. Text: "The roots knot shut to the north. Two hearts pump through them: one in the
   west, one in the east." Both sit in side caverns one passage off the Nexus, in either order: the **Tar Fens**
   (Heart I on an island, Gloamers rise from the tar) and the **Brood Nurseries** (Heart II among egg beds, Brood
   Mothers). Each is out and back through its own short passage; nothing else on the level is needed. The Black
   Ichor Pool sits off the Basin.
4. **The gate withers** (both Hearts destroyed): shake, text. Down the Taproot Descent, the Lower Descent and the
   Root Throat, 2,300 units of stairs and ramps, the rock turning to flesh and lava crust: the deepest walk in Hesper.
5. **The Court of Husks**, the Queen's Stair, the causeway, **the Hive Queen** (three phases).
6. **Her death:** the finale cinematic; the Heartroot and the Hoard open; the **Ascent Root** in the Heartroot carries
   the party up to the crater under the cleansed sky. No walk back.

**A descent, not a labyrinth (H-75).** The main line runs one way down: Breach → Seam Hall → Sinkhole → Basin →
Root Slope → Nexus → Root Gate → Descent → Throat → Court → Throne, and home by the Ascent Root (or back up by the
West Stair and out by the crater shaft). Everything else is a side cavern or a loop that rejoins the line further
down. Changed for H-75: the gate needed a third heart in the Marrow Pits, reached only through the Nurseries, the
Bloat Roost and the Root Knot Cave and then the whole way back across the level to the Nexus. That was the one
backtrack across a level. The Marrow Pits keep their rooms and loot as an optional side cavern with no heart, and
the gate needs two hearts, each in its own cavern off the Nexus. No outline moved.

Loops: crust Shard Gallery → Magma Chamber → East Drift → Bore → Seam Hall → Shard Gallery (via the Long Slope);
Seam Hall → Rift → West Stair → Rootfall Ledge → West Rootway → Basin; Basin → Root Slope → Nexus → Fen Passage →
Fens → Root Stair → Rootfall Ledge; Nexus → Nursery Passage → Nurseries → Bloat Roost → Root Knot Cave → Gnawed Drift
→ Bore Sump (up only by the Bore's drop, so the east wing is entered from either side but left by the Nexus).

## Themes

The Hive family over basalt: the crust is rock that the ship and the diggers broke; the roots bring flesh into it;
the throne is the hive at its most living. `hh_fleshcm` is K5's calm flesh. No texture over about 45 % of a room's
wall area (KD's rule; stair risers count as wall, so the long stairs get panels and bands on their side walls).

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `crust` | `hh_basraw`, `rough: {step: 128, depth: 48}` | band 96 `hh_lavacrt` (glowing seams at the foot); ends 64 `hh_basblk` | `hh_basraw`; seams `hh_lavacrt` | `hh_basraw` | (open) / `hh_basblk` |
| `breach` | `hh_wariron` (the ship's hull plates) | band 128 `hh_chitpan`; ends 64 `hh_chitgir` | `hh_chitfl` | `hh_skin` (the ship's torn flesh) | (exit) / `hh_wariron` |
| `dig` | `hh_basblk` (dressed by the diggers) | band 96 `hh_chitgir`; ends 64 `hh_wariron` | `hh_obsflr` | `hh_basraw` with chitin shoring beams (`hh_chitgir`) every 384 | `hh_wariron` door / `hh_chitgir` |
| `rootrock` | `hh_basraw` | band 96 `hh_fleshwl`; root panels of `hh_fleshcm` framed by `hh_bone` where roots break the rock | `hh_fleshfl` | `hh_basraw` | (open) / `hh_bone` |
| `flesh` | `hh_fleshcm` | band 128 `hh_basraw`; ends 128 `hh_chitpan` (hive_bays piers) | `hh_fleshfl` | `hh_skin` between bone rib beams | `hh_iris` / `hh_chitgir` |
| `tar` | `hh_basraw` | band 160 `hh_fleshwl` (tar line); ends 64 `hh_bone` | `hh_fleshfl`; tar `hh_tar` (liquid) | `hh_fleshcm` | (open) / `hh_bone` |
| `marrow` | `hh_bone` | band 128 `hh_basblk`; ends 64 `hh_chitpan` | `hh_chitfl`; pits `hh_bone` | `hh_fleshcm` | (open) / `hh_bone` |
| `taproot` | `hh_fleshcm` with `hh_horn` root ribs (beams) | band 128 `hh_basraw`; ends 96 `hh_chitpan` | `hh_chitfl` | `hh_fleshwl` | (open) / `hh_horn` |
| `throne` | `hh_chitpan` pilasters framing `hh_fleshwl` panels | band 192 `hh_lavacrt`; ends 128 `hh_horn` | `hh_obsflr`; lava `lavatyl` (liquid `lava`) | `hh_fleshcm` between bone rib beams | sphincters `hh_iris` / `hh_chitgir` |
| `core` | `hh_lavacrt` | band 128 `hh_basblk`; panels `hh_fleshwl` | `hh_obsflr` | `hh_basraw` | `hh_iris` / `hh_chitgir` |

Mist: a red heat haze over the arena's lava (scene `mist`, devdocs/MIST.md), maroon ground mist in the Nexus and the
Fens. Room `ambient` is darkness (KD2: higher is darker): the crust 14, the roots 18, the throne 10 (its lava lights
it). Liquids: `lavatyl` for lava (the kit's LAVA), `hh_tar`, `hh_bile`, the Black Ichor Pool's own liquid.

## Rooms

Heights are absolute z; a slope gives the floor at its far side (`→`). Contents name monsters by family
(`world/source/monsters.yml`, `maps/MAP2_CREATURES.md`), chests by model and treasure level, lights with their
source.

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:breach` | Reactor Breach | 1280 × 896 | 0 | 896 | breach | Arrival from D13: the party climbs down the dead reactor's torn floor (the transition back up to D13 is the slagged plate funnel in the south half of the ceiling, reached by a root ladder at (0, -6300)). Hull plates driven into the basalt by the crash. 2 HH Harrower C (placed, group 90) landed from the ship. Lights: the reactor's dying green glow through the funnel (height 860, 900, [120, 255, 140], pulse 0.2), 2 slag heaps (hh_lavacrt mounds, 400, orange). |
| 2 | `room:shaft_foot` | Crater Shaft Foot | 960 × 640 | 0 | 1536 | dig | The bottom of the Kreegan dig shaft from the crater: their lift cage (scorched iron, chains up into the dark) is the outdoor transition to the crater (sealed from outside until Kill the Ship; from inside it always works). Ceiling open to the sky 1536 up (sky: true, the eclipse). 1 Pit Lord B (placed, group 91) at the cage. Light: daylight shaft from above (height 1400, 700, [255, 110, 80]), 1 fire bowl (450). |
| 3 | `room:shard` | Shard Gallery | 2304 × 1152 | 0 | 640 | crust | The crash split the crust: three hull shards (chitin and scorched iron slabs, props 512 high) stand in the floor like teeth. Lava seams glow in the wall cracks (liquid wall strips 64 wide, 3 per long wall). 2 Harrower packs (slot 2). Lights: the seams (4 at height 96, 500, [255, 100, 40]), 2 fire bowls of the diggers (500). |
| 4 | `room:slope1` | The Long Slope | 448 × 1536 | 0 → -384 (n) | 384 | crust | Ramp down 384 to the north over 1536 (no steps); ceiling slopes with it. A lava runnel 64 wide down its west side is its only light (2 at height 32, 500). 1 Brood pack (slot 1) climbing up. |
| 5 | `room:seam` | Seam Hall | 2816 × 1536 | -384 | 448 | crust | Painting target. Ceiling level 768 over rect(-1024, -2464, 1024, -1440). A lava channel crosses the hall E-W (sunken -512, `lavatyl` liquid) with two basalt bridges (platforms 256 wide, rise 32) at x ±704. Kreegan shoring (chitin girder beams) every 384. 1 Pit Lord B (placed, group 92) on the north bridge, 1 Harrower pack (slot 2), 1 crawler pack (slot 3). Lights: the channel (4 at height -480, 800, [255, 90, 30], pulse 0.2). |
| 6 | `room:dig_camp` | Kreegan Dig Camp | 1888 × 1280 | 0 | 576 | dig | Where the Kreegan dug the Queen's way to the surface: spoil heaps, a winch, chitin shoring. 2 Kreegan Overseers (HH Kreegan C) and 3 Troopers (B), placed, group 93. War Coffer (treasure 6) by the winch. 4 fire bowls (550). |
| 7 | `room:ore_store` | Ore Store | 512 × 512 | 0 | 320 | dig | Ichor cask (Might, blood red). Hoard Gizzard (treasure 6). 1 fire bowl (400). |
| 8 | `room:barracks` | Diggers' Barracks | 1280 × 768 | 0 | 448 | dig | Bone bunks along the walls. 1 Kreegan pack (Troopers, placed 3, group 93). Breach Cache (treasure 6). 2 fire bowls (450). |
| 9 | `room:magma` | Magma Chamber | 1664 × 1152 | 0 | 768 | crust | A magma pool (sunken -128, `lavatyl` liquid) rect(1504, -5216, 2528, -4576) with a basalt rim walk 256 wide. 1 Pit Lord B (placed, group 94), 1 crawler pack (slot 3). Light: the pool (3 at height -100, 900, [255, 110, 40], pulse 0.15). |
| 10 | `room:slag` | Slag Pit | 896 × 640 | 0 | 384 | crust | Cooled slag in terraces (two levels rise 64 and 128 to the south). Spoils Cage (treasure 6) on the top terrace. 1 crawler pack. Light: a lava seep in the south wall (450). |
| 11 | `room:drift_e` | East Drift | 448 × 1338 | 0 → -384 (n) | 384 | crust | Ramp down 384 to the north over 1338; ceiling slopes with it. Unlit but for the Bore's glow ahead. |
| 12 | `room:bore` | The Kreegan Bore | 1932 × 1932 | -384 | 896 | dig | A round chamber the Kreegan drilled: the drill rig (scorched iron and chitin, K6 prop) hangs over a hole (8-gon r 320) in the middle that drops 512 into the Bore Sump (one way). Text at the rim: "The drill hole falls into the dark. You hear wet roots below." 1 Pit Lord C (placed, group 95), 1 Harrower pack. Lights: the drill head glows (hh_lavacrt, height 600, 700, [255, 120, 50]), 2 fire bowls (500). |
| 13 | `room:rift` | West Lava Rift | 2304 × 1664 | -384 | 704 | crust | A lava river runs N-S (sunken -512, `lavatyl`) rect(-2976, -2784, -2592, -1120); one basalt bridge (platform rect(-2976, -2080, -2592, -1824), rise 32). 1 Pit Lord B (placed, group 96) on the bridge, 1 Harrower pack (slot 2). Lights: the river (4 at height -480, 800, [255, 90, 30], pulse 0.2). |
| 14 | `room:hollow` | Last Native's Hollow *(secret)* | 544 × 704 | -384 | -64 | crust | Secret. The bones of one of Hesper's eaten natives who hid here, scratched star-maps on the wall (an autonote, W). Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). Light: a cold native lamp (pale blue, 350). |
| 15 | `room:stair_w` | West Stair | 448 × 1536 | -384 → -896 (n) | 0 | crust | 16 steps of 32 down to the north (plus landings); ceiling slopes to -512. Roots begin to show in the walls (flesh panels). 1 Brood pack (slot 1). |
| 16 | `room:sinkhole` | The Sinkhole | 1408 × 1280 | -384 | 512 | crust | Critical. The taproot pushed up through here and the floor gave way: a hole (8-gon r 400) at (0, -512), ringed by broken crust plates and root-ends, drops 512 into the Taproot Basin (one way; a flesh mound breaks the fall, no damage). Step on its rim (floor plate): "The crust is thin as eggshell here. Below, something vast is breathing." 1 Brood pack. Lights: lava seams round the rim (2, 600). |
| 17 | `room:rim_w` | Rootfall Ledge | 1024 × 768 | -896 | -256 | rootrock | The first roots of the Queen burst out of the rock walls as thick as pillars (2 root pillars). 1 Brood pack. 2 glow sacs (450, pale [255, 150, 150]). |
| 18 | `room:basin` | Taproot Basin | 1920 × 2368 | -896 | -416 | flesh | Painting target. Where the Sinkhole drops in: a flesh mound under the hole, the taproot plunging past it northward. Low under the Sinkhole (ceiling -416); ceiling level 64 over rect(-960, 160, 960, 1280) where nothing is above. 2 Brood packs (slot 1), 1 Bile Bloat C (placed, group 97). Lights: ichor seeps in the root bark (3, 600, [235, 52, 36]), 2 glow sacs (450). |
| 19 | `room:rootway` | West Rootway | 1984 × 384 | -896 | -448 | rootrock | Tunnel between root and rock; the way back up for a party that dropped. 1 crawler pack. 2 glow sacs. |
| 20 | `room:ichor` | Black Ichor Sump | 768 × 896 | -896 | -384 | flesh | The Black Ichor Pool: sunken level 12-gon r 288 at (1376, -320), floor -960, black ichor (liquid), the pool-rim decoration `x_pool_black`; click: Hesper.blackIchorPool() (Hive Sight + a brood wave of 6-8), once a day. Light: the pool's own sickly glow (height -880, 800, [120, 200, 60], pulse 0.15). |
| 21 | `room:sump` | Bore Sump | 640 × 640 | -896 | -416 | rootrock | Under the Bore's hole: a crushed digger's gear in the spoil. Breach Cache (treasure 6). 1 crawler pack. Light: the drill glow from above (through the hole). |
| 22 | `room:gnawed` | Gnawed Drift | 448 × 2112 | -896 → -1536 (n) | -448 | rootrock | Ramp down 640 to the north over 2112, the diggers' spoil tunnel the roots have taken over. 1 Brood pack. 2 glow sacs. |
| 23 | `room:knot` | Root Knot Cave | 2234 × 1024 | -1536 | -896 | rootrock | Roots knotted into a mass the size of a house (root pillars). 1 Brood Mother (HH Brood D, placed, group 98), 1 Brood pack. Hoard Gizzard (treasure 6). 3 glow sacs (500). |
| 24 | `room:gasbag` | Bloat Roost | 1280 × 1120 | -1536 | -512 | flesh | Tall gas chamber, flesh walls. 3 Bile Bloats C (placed, group 97) drifting at 300-600 over the floor. Bile pool (acid, sunken -1600) in the middle. Light: the bile (2, 700, [200, 230, 60]). |
| 25 | `room:root_slope` | The Root Slope | 512 × 1536 | -896 → -1536 (n) | -384 | taproot | Critical. Ramp down 640 to the north over 1536 along the taproot's flank (root ribs across as low steps); ceiling slopes with it. 1 Brood pack. 2 glow sacs. |
| 26 | `room:nexus` | The Root Nexus | 2816 × 1792 | -1536 | -256 | flesh | Painting target. Every root of the Queen converges here and plunges through the floor toward the throne: six root columns (pillars, 8-gon r 160) round the middle. The Root Gate (a knot of roots as thick as towers, mover) closes the north wall until the two Root Hearts burn. Text on entry (floor plate): "The roots knot shut to the north. Two hearts pump through them: one in the west, one in the east." 2 Brood packs, 1 Brood Mother (Brood D, placed). Lights: 4 glow sacs (600), ichor seeps on the root columns (2, 500, [235, 52, 36]). |
| 27 | `room:stair_rw` | Root Stair | 448 × 1440 | -896 → -1536 (n) | -384 | rootrock | 20 steps of 32 down to the north over 1184 into the Tar Fens; ceiling slopes. 1 crawler pack. |
| 28 | `room:fen_walk` | Fen Passage | 1472 × 448 | -1536 | -1088 | rootrock | Corridor west from the Nexus. 1 Brood pack. 2 glow sacs. |
| 29 | `room:fens` | The Tar Fens | 2048 × 2304 | -1536 | -640 | tar | Painting target. A tar lake (sunken -1664, `hh_tar` liquid, 12 Body every 2 s) inside a shore 256 wide; root bridges (platforms 256 wide, rise 32, bone) to an island (level 8-gon r 320 at (-3968, 3904), rise 32) from the east, north and west. Root Heart I (destructible, hp 1200, flesh, burns) on the island. Gloamers rise from the tar on each bridge step (`evt:fen_rise_*`, 2 HH Gloamer C each, group 100). Lights: the Heart's pulse (height 300, 900, [255, 60, 60], pulse 0.8), glow sacs on the roots (4, 450). |
| 30 | `room:fen_nest` | Gloamer Nest | 768 × 768 | -1536 | -1152 | tar | 3 Gloamers C (placed, group 100). Ichor cask (Endurance, sickly green). Hoard Gizzard (treasure 6). 1 glow sac (400). |
| 31 | `room:drowned` | Drowned Shrine *(secret)* | 640 × 576 | -1536 | -1152 | marrow | Secret. A native shrine the tar swallowed: a stone idol (prop) up to its chest in tar (tar floor except a ring level). Ichor cask (Luck, pale white). War Coffer (treasure 6, 4 items, 6,000 gold). Light: the idol's cold eyes (pale blue, 350). |
| 32 | `room:channel` | Tar Channel | 448 × 1024 | -1536 | -1152 | tar | Tar to the knee down the middle (tar 192 wide); a root walk each side. 1 Gloamer pack (placed, 2). |
| 33 | `room:spawn_pool` | Gloamer Spawning Pool | 1280 × 1024 | -1536 | -896 | tar | Where the Gloamers breed: a tar pool (sunken, 8-gon r 384) with egg strings on the roots. 4 Gloamers C (placed), 2 egg clusters (HH Egg Cluster A, burnable). Spoils Cage (treasure 6). 2 glow sacs. |
| 34 | `room:nurse_walk` | Nursery Passage | 1472 × 448 | -1536 | -1088 | rootrock | Corridor east from the Nexus. 1 Brood pack. 2 glow sacs. |
| 35 | `room:nursery` | The Brood Nurseries | 2048 × 2304 | -1536 | -640 | flesh | Six sunken flesh beds (levels -1600, 512 × 448) of egg clusters (8 HH Egg Cluster A, burnable; `evt:nursery_hatch` as D04), walks between them; Root Heart II (destructible, hp 1200) at the centre on a root dais (level rise 64). 2 Brood Mothers (Brood D, placed, group 101), 1 Brood pack. Lights: the Heart (900, pulse 0.8), bile in the beds (4, 500, [200, 230, 60]). |
| 36 | `room:egg_vault` | Egg Vault | 768 × 768 | -1536 | -1152 | flesh | Ichor cask (Personality, sulphur yellow). Hoard Gizzard (treasure 6). 1 Brood pack. 1 glow sac. |
| 37 | `room:creche` | Crèche Duct | 448 × 1024 | -1536 | -1152 | rootrock | Duct north. 1 crawler pack. |
| 38 | `room:den` | Mother's Den | 1280 × 1024 | -1536 | -896 | flesh | The oldest Brood Mother ("Mother of the Deep", Brood D named, level 130, hp ×2, placed, group 102) and 2 egg clusters. War Coffer (treasure 6). 2 glow sacs (500). |
| 39 | `room:marrow_stair` | Marrow Stair | 1280 × 448 | -1536 → -2048 (e) | -1024 | marrow | 16 steps of 32 down to the east over 1280; ceiling slopes. |
| 40 | `room:marrow` | The Marrow Pits | 1536 × 1920 | -2048 | -1280 | marrow | Painting target. Heaps of the bones of eaten races in four sunken pits (levels -2176), the Queen's feeding roots sunk into them (an optional side cavern; no Root Heart since H-75). 2 Pit Lords B (placed, group 103), 2 crawler packs. Lights: 2 fire bowls the Kreegan tenders left (500), ichor seeps on the feeding roots (2, 500, [235, 52, 36]). |
| 41 | `room:ossuary` | Ossuary of the Last Natives *(secret)* | 640 × 576 | -2048 | -1664 | marrow | Secret. The natives' bones laid out by someone who cared (Kreegan did not). Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items). Light: a native lamp (pale blue, 350). |
| 42 | `room:root_gate` | Root Gate | 768 × 512 | -1536 | -768 | taproot | Behind the Root Gate: the taproot's mouth. Text when the gate withers: "The roots of the gate blacken and part. The way down to the Queen is open." |
| 43 | `room:descent1` | Taproot Descent | 640 × 2304 | -1536 → -2304 (n) | -1024 | taproot | Critical. 24 steps of 32 down to the north along the taproot (landing every 8 steps); ceiling slopes. Root columns in the walls. 1 Brood pack, 1 Harrower pack. 3 glow sacs. |
| 44 | `room:landing1` | Rootcoil Landing | 1408 × 1024 | -2304 | -1536 | taproot | The taproot coils round the landing's middle (pillar 8-gon r 256). 1 Pit Lord C (placed, group 104). 2 ichor seeps (500). |
| 45 | `room:sheds` | Moulting Hollow | 768 × 768 | -2304 | -1856 | flesh | Shed brood skins in heaps. 2 Bile Bloats C. Hoard Gizzard (treasure 6). 1 glow sac. |
| 46 | `room:descent2` | Lower Descent | 2048 × 640 | -2304 → -3072 (w) | -1792 | taproot | Ramp down 768 to the west over 2048; ceiling slopes. 1 Brood pack. |
| 47 | `room:landing2` | Deep Landing | 1024 × 1024 | -3072 | -2304 | taproot | The heat of the core starts here: lava seams in the floor (liquid strips). 1 Harrower pack. Lights: seams (2, 600). |
| 48 | `room:weeping` | Weeping Root | 768 × 640 | -3072 | -2624 | core | A root that weeps hot ichor into a basin (prop). 1 Pit Lord B (placed). Hoard Gizzard (treasure 6). Light: the ichor (600, [235, 52, 36]). |
| 49 | `room:throat` | The Root Throat | 640 × 2560 | -3072 → -3840 (s) | -2560 | core | Critical. Ramp down 768 to the south over 2560 through the last rock; the walls turn to flesh and lava crust. 1 Brood pack, 1 Harrower pack. Lights: lava seams (3, 600). |
| 50 | `room:court` | Court of Husks | 1792 × 1280 | -3840 | -2816 | throne | Painting target. The Queen's antechamber: the husks of champions of eaten worlds hang in the walls' flesh. Text on entry (floor plate): "The floor beats. Ahead, down the stair, the Queen of the hive is waiting." 2 Brood Mothers (placed), 1 Brood pack, 1 Harrower pack. 4 horn fire bowls (600). |
| 51 | `room:reliquary` | Husk Reliquary *(secret)* | 768 × 1024 | -3840 | -3328 | throne | Secret (a husk on the west wall is a door). Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items). 1 glow sac. |
| 52 | `room:qstair` | The Queen's Stair | 1536 × 512 | -3840 → -4608 (e) | -3328 | throne | Critical. 24 steps of 32 down to the east over 1536 onto the causeway; tusks (horn props) line both sides. |
| 53 | `room:arena` | The Brood Throne **(boss)** | 3456 × 3456 | -4736 | -2560 | throne | Painting target (the concept painting). 16-gon, apothem 1728. Lava (`lavatyl`) at -4736 everywhere except: the causeway (level rect(-704, 4320, -40, 4576) at -4608, tusk props along it), the round platform (level 16-gon r 1100 at -4608, cracked obsidian), the root mass the Queen sits in (level rect(2176, 3712, 2752, 5184) at -4608, joined to the platform) and four tusked egg niches (levels 8-gon r 224 at -4608) at 135°, 45°, 225° and 315°, each joined to the platform by a rib bridge 192 wide. The Hive Queen (HH Hive Queen, group 99, immobile) at (2330, 4448) facing west, her roots up into the ceiling. Four Queen's Egg Sacs (HH Egg Cluster B, groups 110-113) in the niches. Four brood vents (flesh mouths in the wall at 0.4 of the height, props) at north, south, west-north-west and west-south-west. Rib bridges of the old hive arch across the upper air (dressing). Lights: the lava (8, height -4700, 1000, [255, 90, 30], pulse 0.2), the Queen's belly (height -4000, 1600, [255, 110, 60], pulse 0.4), each sac (500, [200, 230, 60], pulse 1.0, off when it dies). |
| 54 | `room:heartroot` | The Heartroot | 1280 × 1280 | -4608 | -2560 | core | Behind the Queen, sealed by her flesh until she dies. The root she grew from, glowing over the planet's molten core (a lava shaft in the floor, liquid 8-gon r 320). The Ascent Root: a floor plate at its east wall; when the Queen is dead it contracts and hauls the party up through the crust (fade, `exit:crater`) to the Descent shaft's mouth in the crater under the cleansed sky. Light: the core (height -4500, 1400, [255, 140, 60]). |
| 55 | `room:hoard` | The Queen's Hoard | 1024 × 768 | -4608 | -4096 | core | Sealed by a flesh sphincter until she dies. What the hive took from every world it ate: 2 War Coffers (treasure 6, 5 items each), Spoils Cage (treasure 6). Ichor cask (Might, blood red). Light: 2 ichor bowls (500). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-640, -6400], [640, -6400], [640, -5504], [-640, -5504]]` |
| 2 | `[[-1632, -6272], [-672, -6272], [-672, -5632], [-1632, -5632]]` |
| 3 | `[[-1152, -5472], [1152, -5472], [1152, -4320], [-1152, -4320]]` |
| 4 | `[[-224, -4288], [224, -4288], [224, -2752], [-224, -2752]]` |
| 5 | `[[-1408, -2720], [1408, -2720], [1408, -1184], [-1408, -1184]]` |
| 6 | `[[-3072, -5344], [-1184, -5344], [-1184, -4064], [-3072, -4064]]` |
| 7 | `[[-3616, -5024], [-3104, -5024], [-3104, -4512], [-3616, -4512]]` |
| 8 | `[[-2768, -4032], [-1488, -4032], [-1488, -3264], [-2768, -3264]]` |
| 9 | `[[1184, -5472], [2848, -5472], [2848, -4320], [1184, -4320]]` |
| 10 | `[[1568, -6144], [2464, -6144], [2464, -5504], [1568, -5504]]` |
| 11 | `[[2182, -4288], [2630, -4288], [2630, -2950], [2182, -2950]]` |
| 12 | `ngon((2406, -1952), 1000, 12)` |
| 13 | `[[-3744, -2784], [-1440, -2784], [-1440, -1120], [-3744, -1120]]` |
| 14 | `[[-4320, -2400], [-3776, -2400], [-3776, -1696], [-4320, -1696]]` |
| 15 | `[[-3744, -1088], [-3296, -1088], [-3296, 448], [-3744, 448]]` |
| 16 | `[[-704, -1152], [704, -1152], [704, 128], [-704, 128]]` |
| 17 | `[[-4032, 480], [-3008, 480], [-3008, 1248], [-4032, 1248]]` |
| 18 | `[[-960, -1088], [960, -1088], [960, 1280], [-960, 1280]]` |
| 19 | `[[-2976, 800], [-992, 800], [-992, 1184], [-2976, 1184]]` |
| 20 | `[[992, -768], [1760, -768], [1760, 128], [992, 128]]` |
| 21 | `[[2086, -2272], [2726, -2272], [2726, -1632], [2086, -1632]]` |
| 22 | `[[2182, -1600], [2630, -1600], [2630, 512], [2182, 512]]` |
| 23 | `[[1766, 544], [4000, 544], [4000, 1568], [1766, 1568]]` |
| 24 | `[[3584, 1600], [4864, 1600], [4864, 2720], [3584, 2720]]` |
| 25 | `[[-256, 1312], [256, 1312], [256, 2848], [-256, 2848]]` |
| 26 | `[[-1408, 2880], [1408, 2880], [1408, 4672], [-1408, 4672]]` |
| 27 | `[[-3744, 1280], [-3296, 1280], [-3296, 2720], [-3744, 2720]]` |
| 28 | `[[-2912, 3680], [-1440, 3680], [-1440, 4128], [-2912, 4128]]` |
| 29 | `[[-4992, 2752], [-2944, 2752], [-2944, 5056], [-4992, 5056]]` |
| 30 | `[[-5792, 4224], [-5024, 4224], [-5024, 4992], [-5792, 4992]]` |
| 31 | `[[-4992, 2144], [-4352, 2144], [-4352, 2720], [-4992, 2720]]` |
| 32 | `[[-4896, 5088], [-4448, 5088], [-4448, 6112], [-4896, 6112]]` |
| 33 | `[[-5312, 6144], [-4032, 6144], [-4032, 7168], [-5312, 7168]]` |
| 34 | `[[1440, 3680], [2912, 3680], [2912, 4128], [1440, 4128]]` |
| 35 | `[[2944, 2752], [4992, 2752], [4992, 5056], [2944, 5056]]` |
| 36 | `[[5024, 4224], [5792, 4224], [5792, 4992], [5024, 4992]]` |
| 37 | `[[4000, 5088], [4448, 5088], [4448, 6112], [4000, 6112]]` |
| 38 | `[[3584, 6144], [4864, 6144], [4864, 7168], [3584, 7168]]` |
| 39 | `[[4032, 832], [5312, 832], [5312, 1280], [4032, 1280]]` |
| 40 | `[[5344, 96], [6880, 96], [6880, 2016], [5344, 2016]]` |
| 41 | `[[5792, -512], [6432, -512], [6432, 64], [5792, 64]]` |
| 42 | `[[-384, 4704], [384, 4704], [384, 5216], [-384, 5216]]` |
| 43 | `[[-320, 5248], [320, 5248], [320, 7552], [-320, 7552]]` |
| 44 | `[[-704, 7584], [704, 7584], [704, 8608], [-704, 8608]]` |
| 45 | `[[736, 7712], [1504, 7712], [1504, 8480], [736, 8480]]` |
| 46 | `[[-2784, 7776], [-736, 7776], [-736, 8416], [-2784, 8416]]` |
| 47 | `[[-3840, 7584], [-2816, 7584], [-2816, 8608], [-3840, 8608]]` |
| 48 | `[[-3712, 8640], [-2944, 8640], [-2944, 9280], [-3712, 9280]]` |
| 49 | `[[-3648, 4992], [-3008, 4992], [-3008, 7552], [-3648, 7552]]` |
| 50 | `[[-4224, 3680], [-2432, 3680], [-2432, 4960], [-4224, 4960]]` |
| 51 | `[[-5024, 3936], [-4256, 3936], [-4256, 4960], [-5024, 4960]]` |
| 52 | `[[-2400, 4192], [-864, 4192], [-864, 4704], [-2400, 4704]]` |
| 53 | `ngon((1024, 4448), 1762, 16)` |
| 54 | `[[2784, 3808], [4064, 3808], [4064, 5088], [2784, 5088]]` |
| 55 | `[[512, 1920], [1536, 1920], [1536, 2688], [512, 2688]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Reactor Breach | 2 Crater Shaft Foot | opening | 256 | -656, -5952 |  |
| 1 Reactor Breach | 3 Shard Gallery | opening **critical** | 384 | 0, -5488 |  |
| 3 Shard Gallery | 4 The Long Slope | opening **critical** | 320 | 0, -4304 |  |
| 4 The Long Slope | 5 Seam Hall | opening **critical** | 320 | 0, -2736 |  |
| 5 Seam Hall | 16 The Sinkhole | opening **critical** | 384 | 0, -1168 |  |
| 16 The Sinkhole | 18 Taproot Basin | hole in the floor (one way down) **critical** | 0 | 0, -512 | Hole 8-gon r 400 at (0, -512); a 512 fall onto a flesh mound. |
| 3 Shard Gallery | 6 Kreegan Dig Camp | opening | 320 | -1168, -4832 |  |
| 6 Kreegan Dig Camp | 7 Ore Store | door | 192 | -3088, -4768 |  |
| 6 Kreegan Dig Camp | 8 Diggers' Barracks | opening | 256 | -2128, -4048 |  |
| 3 Shard Gallery | 9 Magma Chamber | opening | 320 | 1168, -4896 |  |
| 9 Magma Chamber | 10 Slag Pit | opening | 256 | 2016, -5488 |  |
| 9 Magma Chamber | 11 East Drift | opening | 320 | 2406, -4304 |  |
| 11 East Drift | 12 The Kreegan Bore | opening | 320 | 2406, -2934 |  |
| 5 Seam Hall | 12 The Kreegan Bore | opening | 320 | 1424, -1952 |  |
| 12 The Kreegan Bore | 21 Bore Sump | hole in the floor (one way down) | 0 | 2406, -1952 | The drill hole (8-gon r 320); one way down 512. |
| 5 Seam Hall | 13 West Lava Rift | opening | 320 | -1424, -1952 |  |
| 13 West Lava Rift | 14 Last Native's Hollow | secret door | 192 | -3760, -2048 | Basalt leaf; perception 15. |
| 13 West Lava Rift | 15 West Stair | opening | 320 | -3520, -1104 |  |
| 15 West Stair | 17 Rootfall Ledge | opening | 320 | -3520, 464 |  |
| 17 Rootfall Ledge | 19 West Rootway | opening | 320 | -2992, 992 |  |
| 19 West Rootway | 18 Taproot Basin | opening | 320 | -976, 992 |  |
| 18 Taproot Basin | 20 Black Ichor Sump | opening | 256 | 976, -320 |  |
| 21 Bore Sump | 22 Gnawed Drift | opening | 320 | 2406, -1616 |  |
| 22 Gnawed Drift | 23 Root Knot Cave | opening | 320 | 2406, 528 |  |
| 23 Root Knot Cave | 24 Bloat Roost | opening | 320 | 3792, 1584 |  |
| 24 Bloat Roost | 35 The Brood Nurseries | opening | 320 | 4224, 2736 |  |
| 23 Root Knot Cave | 39 Marrow Stair | opening | 320 | 4016, 1056 |  |
| 39 Marrow Stair | 40 The Marrow Pits | opening | 320 | 5328, 1056 |  |
| 40 The Marrow Pits | 41 Ossuary of the Last Natives | secret door | 192 | 6112, 80 | A bone-heap leaf; perception 15. |
| 18 Taproot Basin | 25 The Root Slope | opening **critical** | 384 | 0, 1296 |  |
| 25 The Root Slope | 26 The Root Nexus | opening **critical** | 384 | 0, 2864 |  |
| 17 Rootfall Ledge | 27 Root Stair | opening | 320 | -3520, 1264 |  |
| 27 Root Stair | 29 The Tar Fens | opening | 320 | -3520, 2736 |  |
| 26 The Root Nexus | 28 Fen Passage | opening | 320 | -1424, 3904 |  |
| 28 Fen Passage | 29 The Tar Fens | opening | 320 | -2928, 3904 |  |
| 29 The Tar Fens | 30 Gloamer Nest | opening | 256 | -5008, 4608 |  |
| 29 The Tar Fens | 31 Drowned Shrine | secret door | 192 | -4672, 2736 | Under the tar line; perception 15. |
| 29 The Tar Fens | 32 Tar Channel | opening | 320 | -4672, 5072 |  |
| 32 Tar Channel | 33 Gloamer Spawning Pool | opening | 320 | -4672, 6128 |  |
| 26 The Root Nexus | 34 Nursery Passage | opening | 320 | 1424, 3904 |  |
| 34 Nursery Passage | 35 The Brood Nurseries | opening | 320 | 2928, 3904 |  |
| 35 The Brood Nurseries | 36 Egg Vault | iris door | 256 | 5008, 4608 |  |
| 35 The Brood Nurseries | 37 Crèche Duct | opening | 320 | 4224, 5072 |  |
| 37 Crèche Duct | 38 Mother's Den | opening | 320 | 4224, 6128 |  |
| 26 The Root Nexus | 42 Root Gate | gate (lever or event) **critical** | 512 | 0, 4688 | The Root Gate: withers when Root Hearts I and II are destroyed. |
| 42 Root Gate | 43 Taproot Descent | opening **critical** | 512 | 0, 5232 |  |
| 43 Taproot Descent | 44 Rootcoil Landing | opening **critical** | 512 | 0, 7568 |  |
| 44 Rootcoil Landing | 45 Moulting Hollow | opening | 256 | 720, 8096 |  |
| 44 Rootcoil Landing | 46 Lower Descent | opening **critical** | 512 | -720, 8096 |  |
| 46 Lower Descent | 47 Deep Landing | opening **critical** | 512 | -2800, 8096 |  |
| 47 Deep Landing | 48 Weeping Root | opening | 256 | -3328, 8624 |  |
| 47 Deep Landing | 49 The Root Throat | opening **critical** | 512 | -3328, 7568 |  |
| 49 The Root Throat | 50 Court of Husks | opening **critical** | 512 | -3328, 4976 |  |
| 50 Court of Husks | 51 Husk Reliquary | secret door | 192 | -4240, 4448 | A husk in the west wall; perception 20. |
| 50 Court of Husks | 52 The Queen's Stair | opening **critical** | 384 | -2416, 4448 |  |
| 52 The Queen's Stair | 53 The Brood Throne | opening **critical** | 384 | -784, 4448 | Onto the causeway (sill -4608). |
| 53 The Brood Throne | 54 The Heartroot | sealed until the boss dies **critical** | 384 | 2768, 4448 | The flesh wall behind the Queen parts when she dies. |
| 53 The Brood Throne | 55 The Queen's Hoard | sealed until the boss dies | 256 | 1024, 2704 | Flesh sphincter; opens when the Queen dies. |
<!-- /links -->

Exits: the Reactor Breach's ceiling funnel (back up to D13's reactor room), the Crater Shaft Foot's lift cage (to the
crater), the Heartroot's Ascent Root (to the crater, after the Queen).

Graph (critical path in bold; the three wings in any order):

```
**1 Breach → 3 Shard Gallery → 4 Long Slope → 5 Seam Hall → 16 Sinkhole ⇓ 18 Basin → 25 Root Slope → 26 Nexus → [Root Gate] 42 → 43 Descent → 44 Landing → 46 Lower Descent → 47 Deep Landing → 49 Throat → 50 Court → 52 Queen's Stair → 53 Throne → (sealed) 54 Heartroot ⇑ crater**
1 ↔ 2 Crater Shaft Foot (exit);  3 ↔ 6 Dig Camp ↔ 7 Ore Store (door), 8 Barracks;  3 ↔ 9 Magma ↔ 10 Slag Pit, 11 East Drift ↔ 12 Bore ↔ 5
12 ⇓ 21 Bore Sump → 22 Gnawed Drift → 23 Knot ↔ 24 Bloat Roost ↔ 35 Nurseries;  23 ↔ 39 Marrow Stair ↔ 40 Marrow Pits (optional) ↔ (secret) 41
5 ↔ 13 Rift ↔ (secret) 14 Hollow;  13 ↔ 15 West Stair ↔ 17 Rootfall Ledge ↔ 19 West Rootway ↔ 18;  18 ↔ 20 Black Ichor Sump
17 ↔ 27 Root Stair ↔ 29 Fens (Heart I) ↔ 28 Fen Passage ↔ 26;  29 ↔ 30 Gloamer Nest, (secret) 31 Drowned Shrine, 32 Tar Channel ↔ 33 Spawning Pool
26 ↔ 34 Nursery Passage ↔ 35 Nurseries (Heart II) ↔ 36 Egg Vault (iris), 37 Crèche Duct ↔ 38 Mother's Den
44 ↔ 45 Moulting Hollow;  47 ↔ 48 Weeping Root;  50 ↔ (secret) 51 Husk Reliquary;  53 ↔ (sealed) 55 Hoard
```

## Monsters

Map slots (W): slot 1 `HH Brood` tier 3 (Warriors and Stalkers), 3-5, weight 45; slot 2 `HH Harrower` tier 3, 2-3,
weight 30 (the crust and the throne's stairs); slot 3 `HH Crawler` tier 3, 2-4, weight 25. Placed: Pit Lords (9),
the diggers' Kreegan (8), Brood Mothers (`HH Brood D`, 7, one named), Bile Bloats C (6), Gloamers C (9, plus up to
6 risen in the Fens), egg clusters (`HH Egg Cluster A`, 12), the four Queen's Egg Sacs (`HH Egg Cluster B`), the Hive
Queen. Levels (H-72): Crown tiers 90-125; the Hive Queen 160, the only monster above 145; the named elite (Mother
of the Deep) 130. The map-1 families placed here (Brood D 85, Gloamer C 75, Bile Bloat C, egg clusters, Pit Lord B
85) sit below the Crown band in monsters.yml today: W gives them Crown-level rows or a level floor of 90 on this map
(request below). The placed Pit Lords are B and C (no A). Bolstering LowerToEqual.

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Hive Queen` (boss, 10239) | rooted many-limbed matriarch fused to a throne of flesh, immobile | 160, hp ×10, xp ×10 | arm sweeps (reach 600, 700 enraged), acid spit (Water missile, the whole arena), scream summons; fire-immune (Kreegan theme); `never_staggers`, `anchored`; shield Ward grade, `requires_link` |
| `HH Egg Cluster B` (Queen's Egg Sac, 10101) | pulsing sac on a root stalk in each niche | 110, hp ×4 | stationary, burnable, no attack; shield link for the Queen (`drop_on_death`); hatches 2 Brood C once when hit below half |
| `HH Brood D` named "Mother of the Deep" | the Den's elder Brood Mother | 130 (named elite, H-72), hp ×2 | `name:` on the placed monster |
| Root Hearts I-II | destructible decorations (not monsters), hp 1200, flesh, fire full damage | - | `on_destroyed` counts toward the Root Gate |

About 170 monsters when the map fills (38 spawn markers, about 58 placed), plus the Fens' risers, hatchlings and the
Queen's waves: D05's density on 1.3 times its floor.

## The Root Gate

- **Root Heart k** (k = I Fens, II Nurseries): `deco:root_heart_k` (a K6 prop: a fist-sized heart
  pumping in a cradle of roots, glowing red), destructible (`decoration_cog`, hp 1200, flesh). `evt:heart_k_broken`
  (`on_destroyed`): light off, shake 0.6 for 1 s, `add` 1 to map variable `hearts`, text "The root heart bursts. Far
  off, the roots of the gate shudder. (n of 2)".
- **The gate:** `mover:root_gate` in the Nexus's north opening (a knot of `hh_horn`/`hh_fleshwl` root shapes 512 wide,
  sinks 768 into the floor, speed 96). `evt:gate_withers` (timer 2 s, once, `map_var: {name: hearts, at_least: 2}`):
  opens it, shake 0.8 for 2 s, text "The roots of the gate blacken and part. The way down to the Queen is open."
  Click before: "Roots as thick as towers, knotted shut. Something pumps through them."
- Each Heart left alive also feeds the Queen: phase 1's waves summon one extra Brood per living Heart (only matters
  if a test switch opens the gate early).

## The finale: the Hive Queen, step by step

1. **Approach.** The Court of Husks (floor plate, once): "The floor beats. Ahead, down the stair, the Queen of the
   hive is waiting." At the foot of the Queen's Stair, on the causeway (floor plate, once): the camera turns to her
   (`evt.FaceActorTo`), her scream (`evt.PlayActorClip(queen, 'scream')`), text "The Hive Queen lifts her head from
   the roots of the world." Sets `in_throne`. The arena: a round obsidian platform over lava, her root mass on the
   east side joined to it, four tusked egg niches on rib bridges at the diagonals, four brood vents in the wall.
2. **Phase 1, brood waves (100 % to 70 %).** She is unshielded; the Egg Sacs sleep (no light pulse). Every 20 s while
   `in_throne` is set, two of the four vents (alternating pairs) spit 2 `HH Brood C` each (`evt:wave_a/b`, summon
   group 115, no more than 12 alive). Her arms sweep the platform's east third (reach 600); her acid spit reaches the
   whole arena. The lava ring burns (MM lava: fire damage while in it).
3. **Phase 2, the egg-sac shield (at 70 %).** Her behaviour (`hesper/hive_queen.lua`, health below 0.7, the
   Sin-Harvester's pattern, devdocs/ACTOR_SCRIPTING_INVESTIGATION.md) raises her Ward-grade shield, linked to the four
   sacs (shields.yml, all-or-nothing as the Gullet Maw, H-64), wakes the sacs (their green lights pulse) and screams:
   "The Queen draws on her unborn. Her egg sacs swell with light." Waves slow to every 30 s, one Brood per vent.
   Each sac's death (`evt:sac_k_dead`, kills group 110+k): shake 0.6, its light out, text "An egg sac bursts. (n of
   4)". The two east sacs sit under her arms: the party chooses when to take that risk. All four dead: "Her shield
   breaks."
4. **Phase 3, enraged (at 35 %).** Behaviour (health below 0.35, only reachable with the shield gone): haste, arm
   reach 700, spit every 6 s, all four vents spit a Brood Stalker every 15 s; the arena's lights turn to a fast red
   pulse; shake 0.3 every 10 s. Text: "The Queen tears her roots from the walls. The whole world shakes."
5. **Death.** `evt:queen_dead` (timer 2 s, once, `kills: {group: 99}`): `evt.PlayCinematic('queen_dies',
   <done event>)`: shots (1) the Queen convulsing on her throne, (2) her roots blackening up the Root Throat and
   through the Nexus (a pre-placed camera in the Nexus, its glow sacs going out), (3) the Throne from the causeway,
   the lava dimming; cue hides the vents' glow and turns the arena lights to a dull orange. Done event: the Heartroot
   and the Hoard sphincters open, text "The Hive Queen is dead. Above you, for the first time in an age, Hesper's sky
   is clearing." Lane W's kill hook completes **End the Brood**, sets `cleansed` 120060 and `d14_cleared` 120044,
   pays the Queen's Eye. Every Hesper map's load reads `cleansed` and swaps to the cleansed sky (H-17, H-70).
6. **Home.** The Ascent Root (floor plate in the Heartroot, condition Queen dead): fade, the party is carried up and
   lands at the Descent shaft's mouth in the crater (`exit:crater`), facing the dead Hive-Ship under the cleansed sky.
   Map 2 plays its one-time sky cinematic there (request to the map-2 lane).

## Wiring list

`evt:arrive` (load, once: "The Descent. The rock is warm, and it breathes."), `evt:exit_d13`, `evt:exit_crater`
(lift cage), `evt:sinkhole_rim` and `evt:bore_rim` (floor plates, texts), `evt:nexus_text`, `evt:fen_rise_1..3`
(floor plates on the three bridges, once each: 2 Gloamers C from the tar beside them), `evt:tar_on/off/tar` (12 Body
every 2 s in tar, as D07), `evt:nursery_hatch`, `evt:pool_hatch`, `evt:den_hatch` (egg clusters, as D04),
`evt:heart_1..2_broken`, `evt:gate_withers`, `evt:gate_text`, `evt:court_text`, `evt:throne_enter`, `evt:wave_a/b`
(timers 20 s/30 s/15 s by phase, conditions `in_throne`, the Queen alive), `evt:sac_1..4_dead`, `evt:queen_dead`,
`evt:queen_done` (the cinematic's done event), `evt:heartroot_door` / `evt:hoard_door` (locked text "Living flesh,
clenched shut. It answers only to her."), `evt:ascent` (the Ascent Root), `evt:black_pool`
(`Hesper.blackIchorPool()`), chests, the eight casks (`Hesper.drinkCask('might' | 'intellect' | 'endurance' |
'luck' | 'personality' | 'accuracy' | 'speed' | 'might', key)`: Ore Store, Last Native's Hollow, Gloamer Nest,
Drowned Shrine, Egg Vault, Ossuary of the Last Natives, Husk Reliquary, the Queen's Hoard).

Doors: `door:ore` (iron, open), `door:egg_vault` (iris), `door:hollow`, `door:drowned`, `door:ossuary`,
`door:reliquary` (`secret: true`), `door:heartroot`, `door:hoard` (flesh sphincters, sealed). Mover:
`mover:root_gate`. Destructibles: `deco:root_heart_1..2`. Step events on floor plates only (KD: room-wide step
events with low blocks break `oymap build`).

## Directive hooks

- **End the Brood** (W): `when: {killed: [hive_queen]}`, sets `cleansed` 120060 and `d14_cleared` 120044, the
  Queen's Eye, 500k experience, the Lantern's last line.
- Optional autonotes: the natives' star-maps (Hollow), the Drowned Shrine's idol, the Ossuary (W).
- `Hesper.queenDead()` (W/K10, proposed): kills every living hive-faction actor on the map after the cinematic, so
  the walk to the Hoard is quiet. If W does not add it, they stay; nothing else depends on it.

## Paint targets (lane K2)

| Room | Camera | Why |
| --- | --- | --- |
| 53 The Brood Throne | from the causeway's west end (-600, 4448, -4608 + eye) looking east at the Queen | the concept painting d14 itself: causeway, round platform, tusked egg niches, the Queen fused to her flesh wall |
| 26 The Root Nexus | from the Root Slope's top (0, 2900, -1536 + eye) looking north at the Root Gate | the root columns converging into the floor, the knotted gate |
| 29 The Tar Fens | from the Fen Passage's mouth (-2900, 3904, -1536 + eye) looking west along the bridge to Heart I | tar, root bridges, the glowing heart on its island |
| 5 Seam Hall | from the Long Slope's foot (0, -2650, -384 + eye) looking north over the lava channel to the Sinkhole | the crust: basalt, lava seams, Kreegan shoring |
| 50 Court of Husks | from the Throat's foot (-3328, 4900, -3840 + eye) looking south | the husk-hung antechamber |

## Entrances

- **From D13.** D13's reactor room carries a floor transition (D13's plan owns it) to D14's Reactor Breach: arrive at
  (0, -6100, 0) facing north. D14's way back up is the funnel under the slagged reactor plates in the Breach's south
  half (a root ladder to a transition plate at (0, -6300)).
- **Outdoors: the Descent shaft** in the caldera's north-east, east of the Hive-Ship crater, cell (120, 44) of map 2
  (map 2's layout, concept/map2/design.py, is authoritative). Footprint
  3 × 3 cells (1536 × 1536 units): a black shaft ringed by shattered crust plates and dead root-ends, spanned by the
  Kreegan dig winch (horn A-frame and chitin girders, about 900 high) with a lift cage at its west lip. The cage door
  faces **west**, toward the crater's east rim (4 cells west) and the ship. Until "Kill the Ship" (D13) the shaft is capped by the
  ship's collapsed reactor plates (a BModel cap plus a hidden solid wall, as the Crown Shield passes, H-71, removed by
  map-local state when the reactor dies). The lift cage is the transition to D14's Crater Shaft Foot (room 2,
  arriving at (-1152, -5952, 0) facing east). The Ascent Root also lands the party here.

## Requests and open questions

- **W:** map row 9224 (a level floor of 90 or Crown-level rows for the map-1 families placed here, H-72), slots, `HH Hive Queen` (10239), `HH Egg Cluster B` (10101) with the shield link, the named
  Brood Mother, the Directive and bits, `Hesper.blackIchorPool`, the casks, `Hesper.queenDead()`; the Queen's
  behaviour (`hive_queen.lua`: shield raised at 0.7, enrage at 0.35, the vent waves); the cleansed sky on every
  Hesper map from `cleansed`. **K7 (map-2 creatures):** the Hive Queen (must be new), the egg sac stand-in, a
  `scream` clip on the Queen. **K6:** Root Heart (destructible prop with a burst state), brood vent mouth, tusks,
  hull shard slabs, the drill rig, the dig winch and lift cage (exterior and interior), native idol and lamp.
  **Map-2 layout lane:** the Descent shaft (above), its cap removed by Kill the Ship, the one-time sky cinematic on
  the party's return. **D13's plan:** its reactor room's transition down to (0, -6100, 0) in `hh_d14.blv`.
- **Taken without asking (cheapest to undo):**
  - The Queen's phase-2 shield is raised by her behaviour at 70 %. If the engine cannot raise a linked shield
    mid-fight, the link starts at load instead and phase 1 becomes "the waves while the sacs live": the room and
    wiring stay the same.
  - The Root Gate's two Root Hearts are side caverns off the Nexus (H-75); a decider may swap them for a single
    lever. The Queen's phase-2 egg-sac shield stays (H-74).
  - The finale cinematic is indoor only (a BLV cinematic cannot show map 2's sky); the sky change is seen when the
    Ascent Root lands the party in the crater.
  - The way home is a transition (the Ascent Root), not a 4,700-unit lift mover through three levels.
  - Floor area 88 M (1.3 × D05) kept for a finale over three levels; cuts listed under Purpose and size.
