# D07 Ossuary of the Eaten (`hh_d07.blv`, map 9217): plan

Lane K3, 2026-11-25. Build source for `maps/d07/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening, redraws `plan.svg`/`plan.png` and rewrites the tables below). Concept: "Caverns
hollowed inside the Leviathan's fossil. The ribs make a cathedral vault and the vertebrae bridge black tar lakes, with
the second Ward Heart at the far end." Fight: the Ossuary Tyrant, a Pit Lord in bone armour that never staggers;
Gloamers rise from the tar round the bridges. Reward: Ward II down, Tyrant's Scythe. Directives "Second Ward" and the
Tyrant's kill. Entrance: the fossil's skull at the Creep Ridge (Kreegfall cell 98, 31), guarded outside by a Pit Lord.

![plan](plan.png)

## Purpose and size

- **Size class M.** Target 35-50 minutes.
- <!-- stats -->
23 rooms (2 secret), 23 links; footprint 10,818 × 8,100 units; floor area 35.9 million square units; floor heights -1152, -896, -768, -704, -640, -384, 0, 320.
<!-- /stats -->
- The route follows the skeleton: **skull** (0) westward, down through the foramen to the **neck** (-384), east
  through the **rib cathedral** (-640 over tar at -896), north up the **tail** (-896 over tar at -1152) to the
  **pelvis** where Ward II stands. The skeleton is folded into a U so the map stays M-sized; the sketch's fossil
  lies along the Creep Ridge, and nothing outside shows the folding.
- **Loop:** Atlas Bridge → Ossuary Nave → Spinal Descent → Rib Cathedral → Chapel of the Drowned → Gristle Tunnel → back onto
  the Atlas's east shore.
- **Matched to lane K2's paintings** (`concept/kreegfall_art/d07_v2/`): d07_a is the Palate Hall (3) seen from the
  Jaws (the skull's face from inside with the jaw door and glowing eye pits, the gallery ramp, a rib bridge over an
  ichor channel), d07_b the Ossuary Nave (10: three tiers of skull niches, a glowing trough, the jaw door at the end),
  d07_c the Pelvis (22: the caged Heart on a stepped dais, the bone throne, wall niches with lamps). The painting
  shows the Ward chamber with a solid floor; the plan keeps tar round the dais and bridges to it, because the concept's
  fight is the Tyrant charging along vertebra bridges; the paint-over of the block-out settles the look.
- **Vertical moments:** the eye sockets above the palate (a gallery ramp to the north one, a ladder to the secret
  south one); the foramen stair; every bridge over tar (fall in
  and you wade to a shore under Gloamer attack); the pelvis's island under the crack of red sky the Ward beam escapes
  through.
- **MM puzzle:** the Sternum Gate opens only from the lever in the Chapel of the Lever (14), at the far side of the
  cathedral from the gate.
- **Secrets:** the South Eye Socket (its ladder ends at a bone leaf) and the Marrow Cache off the Vertebra Run.

## Themes

The fossil is pale old bone with Kreegan work over it: chitin bracing, fire bowls, flesh only where the hive grows in.
Planned texture: `hh_ossniche` (lane T): a 256 × 256 wall tile of bone niches holding skulls and long bones, for the
Ossuary rooms; until it exists use `hh_bone`. `hh_fleshcm` is lane K5's calm flesh.

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `fossil` | `hh_bone` | band 96 `hh_basraw` (rock grown into the bone); ends 64 `hh_chitpan` (Kreegan bracing) | `hh_basraw` | `hh_bone` | `hh_jawdoor` / `hh_bone` |
| `ossuary` | `hh_ossniche` | band 64 `hh_basblk`; ends 32 `hh_bone` | `hh_obsflr` | `hh_bone` | `hh_jawdoor` / `hh_bone` |
| `tar` | `hh_basraw`, `rough: {step: 128, depth: 32}` | band 256 `hh_bone` (tar-stained) | tar `tartyl` (liquid) | `hh_bone` | `hh_jawdoor` / `hh_bone` |
| `cathedral` | `hh_bone` | band 256 `hh_basraw`; ends 64 `hh_horn` | tar `tartyl` | `hh_fleshcm` (the hive grown over the vault) between bone rib beams | `hh_jawdoor` / `hh_bone` |

Bridges and walks: levels and floating platforms topped `hh_bone` with `hh_chitgir` edges. Floors that are not tar
or bone use `hh_chitfl` (K2's paintings show polished triangle-tiled chitin in every room). Tar is black and lightless:
every bright point in these rooms is a fire bowl the Kreegan set or the Ward.

## Rooms

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:jaws` | The Jaws | 1280 × 1024 | 0 | 448 | fossil | Arrival; exit in the east wall to Kreegfall (the fossil's mouth). Two rows of teeth: bone pillars 96 square at x = -1088, -832, -576, -320, y = ±400. 2 Overseers (slot 2 marker). 2 fire bowls inside the teeth (600). |
| 2 | `room:tooth_store` | Tooth Store | 640 × 544 | 0 | 320 | ossuary | Pulled teeth stacked as trophies. Hoard Gizzard (treasure 5). 1 fire bowl (450). |
| 3 | `room:palate` | Palate Hall | 1760 × 1536 | 0 | 896 | fossil | Painting d07_a, the skull hall. Six transverse bone ridges (beams N-S at x = -1536, -1792, ..., -2816, bottom 640, depth 96, width 96). The west wall is the skull's face from inside: a relief of bone (K6 dressing or panels) round the jaw door to the Brain Case, with two glowing eye pits above it (shallow wall panels of an emissive red membrane, 384 × 256, at height 448, either side of x = -3072, y ±420). A gallery along the north wall: level rect(-3072, 448, -1312, 768) at 320 with a bone parapet (64), reached by a flight from (-1450, -100) to (-1450, 448); the North Eye Socket opens off it. An ichor channel N-S across the hall: sunken level rect(-2368, -768, -2112, 448) at -64 (hh_ichor, harmless, glowing), crossed by a rib bridge (floating platform rect(-2432, -160, -2048, 160), base 0, rise 24, or K6's rib-bridge prop). A ladder on the south wall at x -2192 (0 → 320) to a bone leaf: the South Eye Socket. 2 Kreegan packs (slot 2). Lights: 2 fire bowls on the gallery (500), the eye pits' red glow (2 × 500, [255, 40, 30]), the channel (height -40, 600, pulse). |
| 4 | `room:eye_n` | North Eye Socket | 736 × 640 | 320 | 704 | fossil | Off the palate's north gallery (opening sill 320). Ichor cask (Intellect, ember orange). A Bile Bloat nests here. Dim: a crack of red sky in its roof (sky surface 128 × 128 over (-2192, 1200)). |
| 5 | `room:eye_s` | South Eye Socket *(secret)* | 736 × 640 | 320 | 704 | fossil | Secret: the ladder leads to a bone wall that is a secret door. Hoard Gizzard (treasure 6, 3 items, 3,000 gold). |
| 6 | `room:brain` | The Brain Case | 1854 × 1854 | 0 | 640 | ossuary | Dome (ceiling level 1024, top_scale 0.3). The Ossuary proper: twelve wall niches (panels of the skull-niche texture) holding the skulls of eaten races. Ichor cask (Personality, sulphur yellow). 1 Kreegan pack, 1 Bile Bloat. Lights: 3 fire bowls round the centre (600), dark dome. |
| 7 | `room:foramen` | Foramen Stair | 448 × 1024 | 0 → -384 (s) | 384 | fossil | 12 steps of 32 down to the south, out through the skull's back hole. Unlit. |
| 8 | `room:atlas` | Atlas Bridge | 1792 × 1760 | -768 | 256 | tar | First tar lake (tar floor, `tartyl`, liquid; 12 Body damage every 2 s while in it). Vertebra bridge: level rect(-4223, -3775, -3839, -2015) at -384, with three wider vertebra pads (platforms rise 24, 512 × 160) at y -2400, -2900, -3400. Shores at -704: levels rect(-4927, -3775, -4543, -2015) and rect(-3519, -3775, -3135, -2015); a flight from each shore up to the bridge at y -3600. Stepping on the bridge (once): 3 Gloamers rise from the tar. Lights: fire bowls at both bridge ends (600). |
| 9 | `room:nest` | Gloamer Nest | 768 × 864 | -704 | -320 | tar | Off the west shore. 3 Gloamers placed (HH Gloamer B). Hoard Gizzard (treasure 6). Unlit but for the shore bowl's spill. |
| 10 | `room:nave` | Ossuary Nave | 1824 × 880 | -384 | 448 | ossuary | Painting d07_b. A long hall inside the vertebrae: both long walls three tiers of skull niches (three bands of the skull-niche texture, 256 each, from 0 to 768 over the floor; a small ember bowl in every niche is the texture's own glow), bone ribs across the vault every 384. A glowing ichor trough down the middle: sunken level rect(-4543, -4311, -2975, -4183) at -448 (hh_ichor). The jaw door to the Spinal Descent at its east end (the hall's view axis). Entered from the Atlas Bridge through the north wall at the west end. 2 Kreegan packs (slot 2). Lights: the trough (3 at height -420, 600, [255, 60, 90], pulse), 2 fire bowls by the jaw door. |
| 11 | `room:descent` | Spinal Descent | 480 × 368 | -384 → -640 (e) | 256 | fossil | 8 steps of 32 down to the east. |
| 12 | `room:cathedral` | Rib Cathedral | 3840 × 2048 | -896 | 768 | cathedral | Tar floor (-896). Levels at -640: the spine rect(-2303, -4623, 1537, -4239), the north aisle rect(-2303, -3919, 1537, -3407), the south aisle rect(-2303, -5455, 1537, -4943). Cross bridges (floating platforms, base -672, rise 32) x -1100..-844 and 500..756 between spine and aisles. Ribs: bone beams N-S every 512 (x -1792 ... 1280) from each aisle wall (bottom 160) raking to the centre (bottom_end 640), crossed over the spine. Stepping on the spine (once): 4 Gloamers rise. 2 Kreegan packs on the aisles, 2 Bile Bloats over the tar. Lights: fire bowls on the aisles in every second rib bay (6, radius 600), lit bay / dark bay. |
| 13 | `room:chapel_n1` | Chapel of the Drowned | 768 × 640 | -640 | -128 | ossuary | Niches of an eaten sea people (shell and coral dressing). Hoard Gizzard (treasure 6). 1 fire bowl (450). |
| 14 | `room:chapel_n2` | Chapel of the Lever | 768 × 640 | -640 | -128 | ossuary | Niches of an eaten winged race. The lever (switch on the north wall) that lifts the Sternum Gate. 1 Kreegan pack. 1 fire bowl (450). |
| 15 | `room:grotto` | Black Pool Grotto | 1024 × 768 | -640 | -64 | tar | The Black Ichor Pool: sunken level 12-gon r 320 at (-1087, -5900), floor -704, black ichor, the rim prop. Light: the pool's glow (height -660, 800, [120, 200, 60], pulse 0.15). |
| 16 | `room:chapel_s2` | Chapel of the Stone-Born | 768 × 640 | -640 | -128 | ossuary | Niches of an eaten race of stone giants. Ichor cask (Endurance, sickly green). Hoard Gizzard (treasure 6). 1 fire bowl (450). |
| 17 | `room:gristle` | Gristle Tunnel | 1600 × 256 | -704 → -640 (e) | -384 | fossil | Ramp rising east from the Atlas's east shore (-704) to the Chapel of the Drowned (-640). 1 Gloamer pack. Unlit. |
| 18 | `room:sternum` | Sternum Gate | 800 × 768 | -640 | -64 | fossil | A gate of fused ribs in its west doorway (door, lifted by the lever in 14; locked text otherwise). A Pit Lord (HH Pit Lord A, placed, group 70) guards it. 2 fire bowls (600). |
| 19 | `room:tailbone` | Tailbone Stair | 768 × 448 | -640 → -896 (e) | 0 | fossil | 8 steps of 32 down to the east. |
| 20 | `room:run` | Vertebra Run | 768 × 3040 | -1152 | -128 | tar | Tar trench (-1152). South landing: level rect(3201, -4911, 3969, -4143) at -896. Bridge: level rect(3425, -4143, 3745, -1871) at -896 with vertebra pads every 512. Stepping on the bridge (once): 3 Gloamers rise. The Marrow Cache's secret door is in the landing's east wall. Lights: 2 fire bowls on the landing (600); the Ward's red glow ahead. |
| 21 | `room:marrow` | Marrow Cache *(secret)* | 640 × 512 | -896 | -512 | ossuary | Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). |
| 22 | `room:pelvis` | Pelvis Lake **(boss)** | 3012 × 3012 | -1152 | 640 | cathedral | Tar lake (-1152). Levels at -896: the south ledge (the 16-gon south of y -1100), the island (12-gon r 512 at the centre, its top a stepped dais as painting d07_c: platforms 8-gon r 352 rise 32 and r 224 base 32 rise 32 under the cage), the north ledge (north of y 500, the Tyrant's throne: a platform 640 × 192 at (3585, 900), rise 64). Wall niches with ember lamps along both ledges' walls (the skull-niche texture, as d07_c). Bridges (floating, base -928, rise 32): rect(3057, -1100, 3313, -600), rect(3857, -1100, 4113, -600) (ledge to island) and rect(3457, 140, 3713, 500) (island to throne). The Ward Heart II in its rib cage at the island's centre (the D05 pair `hh_ward_cage` + `hh_ward_heart`), its beam (the `hh_wardray` platform) rising through a crack of sky in the roof (sky surface 512 × 512 over the island). The Ossuary Tyrant (boss, group 71) on the throne. Lights: the Heart (height 300 over the island, 1600, [255, 38, 21], pulse 0.68), 4 fire bowls on the ledges (600). |
| 23 | `room:tail_vault` | Tail Vault | 640 × 640 | -896 | -384 | ossuary | Sealed by a jaw of bone until the Tyrant dies. Two War Coffers (treasure 6, 4 items, 6,000 gold each). 1 fire bowl (500). |
<!-- /rooms -->

### Outlines

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-1280, -512], [0, -512], [0, 512], [-1280, 512]]` |
| 2 | `[[-1024, -1088], [-384, -1088], [-384, -544], [-1024, -544]]` |
| 3 | `[[-3072, -768], [-1312, -768], [-1312, 768], [-3072, 768]]` |
| 4 | `[[-2560, 800], [-1824, 800], [-1824, 1440], [-2560, 1440]]` |
| 5 | `[[-2560, -1440], [-1824, -1440], [-1824, -800], [-2560, -800]]` |
| 6 | `ngon((-4031, 0), 960, 12)` |
| 7 | `[[-4255, -1983], [-3807, -1983], [-3807, -959], [-4255, -959]]` |
| 8 | `[[-4927, -3775], [-3135, -3775], [-3135, -2015], [-4927, -2015]]` |
| 9 | `[[-5727, -3327], [-4959, -3327], [-4959, -2463], [-5727, -2463]]` |
| 10 | `[[-4671, -4687], [-2847, -4687], [-2847, -3807], [-4671, -3807]]` |
| 11 | `[[-2815, -4615], [-2335, -4615], [-2335, -4247], [-2815, -4247]]` |
| 12 | `[[-2303, -5455], [1537, -5455], [1537, -3407], [-2303, -3407]]` |
| 13 | `[[-1471, -3375], [-703, -3375], [-703, -2735], [-1471, -2735]]` |
| 14 | `[[321, -3375], [1089, -3375], [1089, -2735], [321, -2735]]` |
| 15 | `[[-1599, -6255], [-575, -6255], [-575, -5487], [-1599, -5487]]` |
| 16 | `[[321, -6127], [1089, -6127], [1089, -5487], [321, -5487]]` |
| 17 | `[[-3103, -3311], [-1503, -3311], [-1503, -3055], [-3103, -3055]]` |
| 18 | `[[1569, -4815], [2369, -4815], [2369, -4047], [1569, -4047]]` |
| 19 | `[[2401, -4655], [3169, -4655], [3169, -4207], [2401, -4207]]` |
| 20 | `[[3201, -4911], [3969, -4911], [3969, -1871], [3201, -1871]]` |
| 21 | `[[4001, -4783], [4641, -4783], [4641, -4271], [4001, -4271]]` |
| 22 | `ngon((3585, -333), 1536, 16)` |
| 23 | `[[3265, 1205], [3905, 1205], [3905, 1845], [3265, 1845]]` |
<!-- /outlines -->

## Connections

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 The Jaws | 2 Tooth Store | opening | 224 | -704, -528 |  |
| 1 The Jaws | 3 Palate Hall | opening **critical** | 384 | -1296, 0 |  |
| 3 Palate Hall | 4 North Eye Socket | opening | 192 | -2192, 784 | From the north gallery (sill 320). |
| 3 Palate Hall | 5 South Eye Socket | secret door | 192 | -2192, -784 | Ladder 0 → 320 to a secret bone leaf; perception 15. |
| 3 Palate Hall | 6 The Brain Case | door **critical** | 320 | -3088, 0 | The jaw door in the skull face (hh_jawdoor). |
| 6 The Brain Case | 7 Foramen Stair | opening **critical** | 320 | -4031, -943 |  |
| 7 Foramen Stair | 8 Atlas Bridge | opening **critical** | 320 | -4031, -1999 | Onto the bridge (-384). |
| 8 Atlas Bridge | 9 Gloamer Nest | opening | 224 | -4943, -2895 | From the west shore (-704). |
| 8 Atlas Bridge | 10 Ossuary Nave | opening **critical** | 320 | -3903, -3791 | Bridge end (-384) into the nave's west end. |
| 10 Ossuary Nave | 11 Spinal Descent | door **critical** | 320 | -2831, -4431 | The jaw door (hh_jawdoor), opens both ways. |
| 11 Spinal Descent | 12 Rib Cathedral | opening **critical** | 320 | -2319, -4431 | Onto the spine (-640). |
| 12 Rib Cathedral | 13 Chapel of the Drowned | opening | 256 | -1087, -3391 | From the north aisle. |
| 12 Rib Cathedral | 14 Chapel of the Lever | opening | 256 | 705, -3391 | From the north aisle. |
| 12 Rib Cathedral | 15 Black Pool Grotto | opening | 256 | -1087, -5471 | From the south aisle. |
| 12 Rib Cathedral | 16 Chapel of the Stone-Born | opening | 256 | 705, -5471 | From the south aisle. |
| 13 Chapel of the Drowned | 17 Gristle Tunnel | opening | 224 | -1487, -3183 |  |
| 17 Gristle Tunnel | 8 Atlas Bridge | opening | 224 | -3119, -3183 | Onto the east shore (-704). |
| 12 Rib Cathedral | 18 Sternum Gate | gate (lever or event) **critical** | 320 | 1553, -4431 | Rib gate; the lever in 14 lifts it. |
| 18 Sternum Gate | 19 Tailbone Stair | opening **critical** | 320 | 2385, -4431 |  |
| 19 Tailbone Stair | 20 Vertebra Run | opening **critical** | 320 | 3185, -4431 | Onto the south landing (-896). |
| 20 Vertebra Run | 21 Marrow Cache | secret door | 192 | 3985, -4527 | Bone leaf in the landing's east wall; perception 15. |
| 20 Vertebra Run | 22 Pelvis Lake | opening **critical** | 320 | 3585, -1855 | Bridge to the south ledge (-896). |
| 22 Pelvis Lake | 23 Tail Vault | sealed until the boss dies **critical** | 256 | 3585, 1189 | From the north ledge; opens when group 71 dies. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Jaws → 3 Palate → (jaw door) 6 Brain Case → 7 Foramen → 8 Atlas (bridge) → 10 Ossuary Nave → (jaw door) 11 Descent → 12 Cathedral (spine) → (gate) 18 Sternum → 19 Tailbone → 20 Run → 22 Pelvis → (sealed) 23 Tail Vault**
1 ↔ 2 Tooth Store;  3 (north gallery) ↔ 4 North Eye;  3 ↑ ladder (secret) 5 South Eye
8 ↔ 9 Gloamer Nest (west shore);  8 (east shore) ↔ 17 Gristle Tunnel ↔ 13 Chapel of the Drowned ↔ 12
12 ↔ 14 Chapel of the Lever (lever for 18), 15 Black Pool Grotto, 16 Chapel of the Stone-Born
20 ↔ (secret) 21 Marrow Cache
```

## Monsters

Map slots: slot 1 `HH Gloamer` tier 3, 1-3, weight 40; slot 2 `HH Kreegan` tier 3 (Overseers and Troopers), 2-3,
weight 45; slot 3 `HH Bile Bloat` tier 2, 1-2, weight 15. Placed: three Gloamers in the nest, the Pit Lord at the
Sternum Gate, the Tyrant. Summoned: Gloamers from the tar (bridge steps and the boss timer).

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Gloamer` A/B/C | native tar-dweller (rework of the old Gloamer models, K7) | 55 / 65 / 75 | not Kreegan: fire hurts it, meteors kill it outdoors |
| `HH Pit Lord` A/B/C | horned brute, bone scythe, chitin plates | 75 / 85 / 95 | slow, never staggers (modifier), heavy blows |
| `HH Ossuary Tyrant` (boss) | a Pit Lord in bone armour | 110, hp ×6, xp ×6 | never staggers; Ward II makes him immune |

About 55 monsters when the map fills, plus up to 10 Gloamers from the bridges and the boss's tar.

## The boss: the Ossuary Tyrant, step by step

1. **The run.** Stepping onto the Vertebra Run's bridge raises three Gloamers from the tar beside it; ahead, the Ward's
   red light pulses through the Pelvis's doorway.
2. **The read.** On the south ledge (step event on the ledge level, once): "The Ossuary Tyrant rises from a throne of
   ribs. Between you, on a bone island, the second Ward Heart beats." Sets `in_pelvis`. The Heart in its rib cage on the
   island, its beam rising through the crack of red sky; two bridges from the ledge to the island, one from the island
   to the throne.
3. **Warded.** The Tyrant is immune while Ward II stands (as the High Pyre: lane W's `Hesper.wardBroken(2)` clears
   it). He comes at the party over the throne bridge, the island and one of the two south bridges: the bridges are
   256 wide, so meeting him on one is the danger, and fighting him on the ledge is safer.
4. **The tar answers.** Every 15 s while `in_pelvis` is set and the Ward stands, two Gloamers rise from the tar at two
   of four points beside the bridges (`evt:tar_rise_a/b`, alternating pairs west/east), group 72.
5. **Break the Heart.** The Heart (destructible, hp 1000, glass) takes missiles from the ledge across the tar or blows
   on the island. On breaking: `Hesper.wardBroken(2)`, cinematic `cinematic:ward2_falls` (three shots as D05's: the
   heart, the beam up through the sky crack, the beam collapsing; cue at 0.42 hides the beam faces and the Ward light,
   shake 0.8 for 1 s). Text: "Ward II is broken. The Tyrant's bone armour dulls." The tar stops raising Gloamers.
   On re-entry with the Ward bit set the heart and beam stay gone (`evt:ward2_spent`, load).
6. **Kill the Tyrant.** He never staggers; ranged parties kite him round the ledges. `evt:tyrant_dead` (timer 2 s,
   once, `kills: {group: 71}`): the Tail Vault's bone jaw opens. Lane W's kill hook pays the Tyrant's Scythe and sets
   `d07_cleared` (120037).

## Wiring list

`evt:arrive` (load, once: "The Ossuary of the Eaten. The Leviathan's bones are full of other bones."), `evt:exit`,
`evt:atlas_rise`, `evt:spine_rise`, `evt:run_rise` (step on the bridge levels, once each: summon Gloamers slot 1 at
the tar beside them), `evt:tar_on/off/tar` (12 Body every 2 s while the party's feet are on the tar, `maps/pools.py`;
stepping on it says the line), `evt:sternum_gate` (locked text "A gate of fused ribs. Something lifts it from
elsewhere."), `evt:lever` (switch in 14: opens `door:sternum`, text "Far off, bone grinds on bone."), `evt:ledge`,
`evt:tar_rise_a/b`, `evt:ward2_broken` (the destructible's `on_destroyed`), `evt:beam2_down`, `evt:ward2_spent`,
`evt:tyrant_dead`, `evt:vault` (locked text), `evt:black_pool` (`Hesper.blackIchorPool()`), chests, the four casks
(`Hesper.drinkCask('intellect' | 'personality' | 'endurance' | 'luck')`).

Doors: `door:brain` and `door:nave_jaw` (jaw doors, `hh_jawdoor`, open both ways), `door:sternum` (rib gate, slides
up, opened by the lever only), `door:vault` (bone jaw, sealed), `door:eye_s`, `door:marrow` (`secret: true`). Ladder:
the palate's south wall at x -2192, from 0 to the south socket's floor 320.

## Directive hooks

- **Second Ward** (W, new): the Ward Heart II breaking (`Hesper.wardBroken(2)` sets the ward2 bit, proposed 120006
  beside ward1 120005).
- **The Ossuary Tyrant** (W): `when: {killed: [ossuary_tyrant]}`, items Tyrant's Scythe, sets `d07_cleared` 120037.

## Paint targets (lane K2)

K2 has painted three (`d07_v2/d07_a-c`); the builder blocks them out from these cameras: d07_a from the Jaws' west
end at (-1200, 0, eye) looking west at the skull face; d07_b from the Ossuary Nave's west end at (-4500, -4247, -384 +
eye) looking east at the jaw door; d07_c from the Pelvis's south ledge at (3585, -1500, -896 + eye) looking north at
the Heart and the throne. One more target is worth a painting:

1. **The Rib Cathedral** from the Spinal Descent's foot at (-2200, -4431, -640 + eye) looking east along the spine:
   the bone ribs arching over the tar, the aisles with fire bowls in alternate bays, the cross bridges.

## Requests and open questions

- **W:** map row 9217, slots, `HH Gloamer`, `HH Pit Lord`, `HH Ossuary Tyrant`, Second Ward and the ward2 bit, the
  tar damage number, the cask and pool hooks. **K7:** Gloamer rework, Pit Lord, Tyrant. **T:** `hh_ossniche`.
- **Taken without asking:** the tar hurts (12 Body every 2 s) so the bridges matter; the alternative (harmless tar)
  makes every bridge pointless. Ward II reuses D05's cage, heart, beam and cinematic pattern exactly (one more
  instance of tested wiring, not a new mechanic); the boss's own difference is the bridges and the tar.
