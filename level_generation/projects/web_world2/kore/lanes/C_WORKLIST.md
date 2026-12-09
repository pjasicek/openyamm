# Lane C work list: every body, by the wave whose maps need it (2026-12-04)

Companion of [C.md](C.md). One line is one model file with every row, skin, rigid part and clip that belongs to it.
**A line is the unit a worker claims** (C.md section 6.5). The wave is the first wave in which a map places one of
the file's rows (`baseline/combat/placement.yml`, `BODIES.md` "Where", `baseline/systems/BUILD_ORDER.md`); rows of
the same file that a later wave needs are named in the line and need no new claim.

Sources of every cell: `baseline/combat/monsters.yml` (`body`: `file`, `from`, `glb`, `descriptor`, `scale_x`, `work`,
`note`; the row's `size`, `height`, `radius`), `abilities.md` section 2 (clips in each source file), `bosses.md`,
`ENGINE_WORK.md` "Art and animation the design counts on". Sizes are radius x height in map units after scale
(`BODIES.md`). Every source GLB named here exists in `assets_source/worlds/<world>/models/` (checked 2026-12-04).

How to read a line:

- **Kind**: `new` (model and rig), `mesh` (new mesh on a rig and clips that exist), `reskin` (copy, new skin only),
  `attach` (copy, plus rigid parts on bones that exist), `clip` (copy, plus new clips). Routes: C.md section 6.1.
- **Wears until then**: the stand-in binding (C.md section 6.4). "Source" means the source body in its own MM6 to
  MM8 package under its own descriptor; a named body is the row's `borrow` body.
- **Plan** is Meshy credits, a planning figure, not a limit: a copy is 0 when ramps alone give the look and about
  15 with one new paint; a rigid part is about 15 (Smart Topology 5, paint 10).
- **Worker**: the default owner when two workers run (C1 builds, C2 copies).
- "II rows wear B, C, C" is the baseline's rule for the Lastleaf families: their tiers A, B, C use the skins of
  the first family's tiers B, C, C, so they need no new paint.

Totals: 46 files (16 new, 3 mesh, 27 copies); 174 rows; about 1,300 credits planned of the lane's 2,300.

## Wave 0: slice 0 (`kr_p0.blv`, `kr_p1.odm`)

Before any line: the lane's own tools (C.md section 5, wave 0). Slice 0's five rows and what they wear:

| Proof | Row | Wears in slice 0 |
| --- | --- | --- |
| P4, P5 | 12320 Rime Walker (six placed, hidden) | MM8 `mm8_m596.glb` under "Crystal Walker A", scale x 1.0 |
| P4, flyers | 12010 Pruner (three, hidden) | C-02 if installed; else MM8 `mm8_m556.glb` under "Wasp Warrior A" |
| P6 | 12280 Koi Serpent (a swimmer, `YS`) | MM7 `mm7_m394.glb` under "Sea Monster A", scale x 1.0 |
| P12 | 12560 Hung Hive (hangs 512 up) | C-03 if installed; else MM7 `mm7_m234.glb` under "Gargoyle A" |
| P13 | 12570 Thin Hedge Panel | C-01, its final body |

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-01 | `kr_breakable_actor.glb` | new; an unseen box | 12570 to 12580, the eleven deck stand-ins (Thin Hedge Panel, Cracked Pier, Ice Block, Wax Cap, Cracked Silo Wall, Brass Fence Panel, Crust Plate, Hollow Log, Fuel Cell, Side Hatch, Glasshouse Pane). Used: 12570 in P13; 12572 and 12580 in wave 1's west third. They retire with engine item W-9 before wave 2 | One file bound eleven times: nothing to see, Standing and a Death of one frame. The row's radius and height give the collision. If the loader refuses a model with nothing to draw, a 1 cm triangle hidden inside; if proof P13 fails, a plain slab per kind (E-8's fallback) | it is the stand-in | 0 | C2 |
| C-02 | `kr_pruner.glb` | new; rigid, built in Blender | 12010 to 12012 Pruner, Hedge Pruner, Topiary Pruner (45 x 70; C x 1.1). 12070 to 12072 (wave 3) wear B, C, C | A flying shear drone: two blades, a hover bob, three clips. The pilot of the rigid route: its scripts are the template for C-14, C-28, C-29 | Wasp Warrior, `mm8_m556.glb` | 20 | C1 |
| C-03 | `kr_hung_hive_actor.glb` | new; prop-actor | 12560 Hung Hive (70 x 160; P12 now, eight in the Blossom Orchards in wave 2) | Standing (sways), Hit, Death (falls). `Socket_Tag` 64 under it for the fault tag. The first prop-actor: the template for C-20, C-36, C-41, C-42, C-43. Its mesh is also what lane P needs for D05's four hive decorations | Gargoyle, `mm7_m234.glb` | 10 | C1 |

Start ahead in wave 0: C-07 (the Arborist's masters and clip choice), HD masters of all six Gardeners from
`site/art/b01_gardeners.webp`.

## Wave 1: the Rind, D01, D02, the west third of Firstleaf, D04

The west third is lane O's four zones (PLAN.md section 8): the Arrival Terrace, the West Lawns, the Nursery Rows and
the Fall. Order inside the wave is the order the route meets things: C-04 to C-08 first (the Rind and the Lock),
then C-12, C-13, C-14.

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-04 | `kr_weaver.glb` | reskin; MM7 `mm7_m402.glb`, "Spider A", x 1.5 | 12340 to 12342 Frost Weaver, Rime Weaver, Glass Widow (70 x 110; C x 1.15) | Frost skins A, B, C | source | 15 | C2 |
| C-05 | `kr_rime_walker.glb` | reskin; MM8 `mm8_m596.glb`, "Crystal Walker A", x 1.0 | 12320 to 12322 Rime Walker, Rime Sentry, Rime Colossus (70 x 220; B x 1.15, C x 1.3) | Rime skins A, B, C | source | 15 | C2 |
| C-06 | `kr_yeti.glb` | reskin; MM9 `mm9_bigfoot.glb`, "MM9 Bigfoot C", x 1.0 | 12330 to 12332 Yeti Yearling, Yeti, Silverback Yeti (70 x 250; A x 0.85, C x 1.15) | Kore's own copy, 19 clips kept, skins A, B, C. If the copy cannot be used: MM8's troll `mm8_m476.glb` | Ogre Warrior, `mm8_m440.glb` | 15 | C2 |
| C-07 | `kr_arborist.glb` | new; humanoid | 12020 to 12022 Arborist, Senior Arborist, Head Arborist (64 x 320; C x 1.08). 12080 to 12082 (wave 3) wear B, C, C | A tall biped with a pole saw (b01): polearm clip set from the animation library; a throw clip with a release event and a hand socket for attack 2 (`KRSawDisc`); the saw as an attachment. Not the Hesper Custodian (it has no legs or hands) | Golem, `mm7_m254.glb` | 90 | C1 |
| C-08 | `kr_rail_turret.glb` | mesh; Hesper `hh_lightning_turret.glb` rig (7 bones), "HH Lightning Turret B", x 1.0 | 12109 The Hatch Warden (D01 boss, 100 x 200) | A gun pod on a mast that hangs from the ceiling rail down to the floor, so the body stands on the floor and can be struck. Clips kept: Standing, Attack, Charge, Hit, Death. Ask lane D for the Pressure hall's rail height first. Played in turn-based mode at G1 (K-24) | Robot, `mm7_m386.glb` | 25 | C1 |
| C-09 | `kr_koi.glb` | reskin; MM7 `mm7_m394.glb`, "Sea Monster A" (13 bones), x 1.0 | 12280 to 12282 Koi Serpent, Brocade Serpent, Dragon Koi (100 x 260; B x 1.12, C x 1.25). 12289 The Thawed (Rind boss, x 1.7, 170 x 420). 12500 to 12502 (wave 3, base x 1.12) wear B, C, C | Koi colour skins A, B, C; a frost-rimed skin for the Thawed. Swimmers (`YS`): proof P6. The source was reworked on 2026-12-02: copy the current file | source | 15 | C2 |
| C-10 | `kr_archivist.glb` | new; own rig, hard-surface | 12121 The Archivist (D02 boss, 160 x 420, stationary) | A hanging carriage with seven tube arms (b04) that stands at the rail end. A yaw bone for its traverse (60 degrees a second), a launch socket for the `Cold` missile, a cast clip (it casts Ice Bolt). Ask lane D for the rail's height | Robot, `mm7_m386.glb` | 40 | C1 |
| C-11 | `kr_griffin.glb` | attach; MM7 `mm7_m258.glb`, "Griffin A", x 1.6 | 12269 The First Griffin (D02 boss, x 2.0, 100 x 240). 12260 to 12262 Pheasant Griffin, Hunting Griffin, Royal Pheasant Griffin (wave 2; 80 x 190; C x 1.12) | Pheasant skin, a rigid tail fan and a crest. Clips are Fly, Attack, Hit, Death only. Two wings (K-23); a second pair is optional work for wave 5 and changes this file only | source | 45 | C2 |
| C-12 | `kr_mantis.glb` | reskin; Xeen `xeen_mantis.glb`, "Xeen Mantis A", x 1.0 | 12230 to 12232 Orchid Mantis, Petal Mantis, Ghost Mantis (60 x 200; C x 1.2). 12239 The Pale Lady (D04 boss, x 1.65, 90 x 330) | Kore's own copy, seven clips; orchid skins A, B, C; a white orchid skin for the boss, the last fight of gate G1 | Spider, `mm7_m402.glb` | 15 | C2 |
| C-13 | `kr_bloomstag.glb` | mesh; MM9 `mm9_goat.glb` rig (38 bones), "MM9 268 Goat" | 12200 to 12203 Bloomstag Hind, Bloomstag, Royal Bloomstag, Bloomstag Fawn (55 x 170; x 0.9, 1, 1.12, 0.7). 12209 The White Hart (wave 2, x 1.5, 80 x 260) | A new stag mesh weighted to the goat skeleton, its clips kept, `RunAttack` bound as `charge_strike`. Blossom antlers as rigid attachments (none on the hind and the fawn). A white skin for the Hart. If the rig does not fit: the quadruped playbook, own rig | Unicorn, `mm8_m544.glb` | 40 | C1 |
| C-14 | `kr_sower.glb` | new; rigid, own rig of 9 bones | 12030 to 12032 Sower, Broadcast Sower, Drill Sower (70 x 170; C x 1.1). 12090 to 12092 (wave 3) wear B, C, C | A tripod with a seed bowl (b01). A three-legged walk; a lob clip with a release event and a socket at the bowl (`KRSeedPod`; engine item E-1 roots a Snap Pod where it lands) | Robot, `mm7_m386.glb` | 20 | C1 |
| C-15 | `kr_snap_pod.glb` | reskin; MM9 `mm9_lobberpod.glb`, "MM9 Lobber A", x 1.4 | 12033 and 12093 Snap Pod (45 x 90, rooted) | Kore's own copy, one skin | Robot, `mm7_m386.glb` | 15 | C2 |
| C-16 | `kr_snapdragon.glb` | reskin; MM9 `mm9_lobber.glb`, "MM9 Lobber C", x 1.3 | 12210 to 12212 Snapdragon, Tall Snapdragon, Tyrant Snapdragon (60 x 200; B x 1.15, C x 1.3) | Kore's own copy (Standing, AttackRanged, Cast, Fidget, Aware, Hit, Death); skins A, B, C; a mouth socket for `KRSpit` | Treant, `mm7_m479.glb` | 15 | C2 |
| C-17 | `kr_mister.glb` | mesh; Hesper `hh_drone_corrupt.glb` rig (18 bones), "HH Machine A", x 1.5 | 12040 to 12042 Mister, Fogger, Rainmaker (60 x 110; C x 1.1; the Rainmaker is D07's, wave 5) | A dome with hanging nozzles (b01) on the drone rig with its clips | BRobot, `mm6_rob1.glb` | 25 | C1 |
| C-18 | `kr_pollinator.glb` | reskin; MM8 `mm8_m556.glb`, "Wasp Warrior A", x 1.0 | 12220 to 12223 Pollinator, Forager, Soldier Pollinator, Brood Pollinator (50 x 120; C x 1.15, D x 0.75) | Skins A, B, C; the brood wears A | source | 15 | C2 |
| C-19 | `kr_damselfly.glb` | reskin; MM7 `mm7_m186.glb`, "Dragonfly A", x 1.4 | 12270 to 12272 Damselfly, Jewel Damselfly, Emperor Damselfly (60 x 90; C x 1.2) | Skins A, B, C | source | 15 | C2 |
| C-20 | `kr_decanting_bank_actor.glb` | new; prop-actor | 12350 to 12359 (Firstleaf; 12350 and 12359 are in the West Lawns), 12510 to 12521 (Lastleaf, wave 3). 152 x 260. Descriptors `KR Decanting Bank 1` to `22` | Standing, `Decant` (the lids open), Hit, Death; `Socket_Tag`; a second skin for Lastleaf. Look: `site/art/p04_decanting_bank.webp`. Precedent: Hesper's spawn pod actor (`level_generation/props/hh_kit_claude/`) | Gargoyle, `mm7_m234.glb` | 10 | C1 |

Start ahead in wave 1: C-21 (the Warden), the longest body before the Husbandman.

## Wave 2: the rest of Firstleaf, D05, D06, D03

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-21 | `kr_warden.glb` | new; humanoid | 12112 The Winter Warden (D03, 80 x 420), 12113 The Spring Warden (D06, 80 x 420); 12115 The Harvest Warden (D12, wave 3, 90 x 440); 12116 The Lamplighter (D13, wave 4, 80 x 420) | One rig and one body with a polearm clip set. Four "skins" (b04), each a colour ramp, a season's dressing and its own polearm as attachments: ice spear and radiator fins; blossom and long shears; wheat, scythe and threshing drum; mirror plates and lamp staff. Skirt panels as strips. Clips beyond the set: a cast (all four cast spells), `dock` (5 s, Winter), a charge strike for Spring, a ranged release for the Lamplighter's `KRSunbeam` | Titan, `mm7_m414.glb` | 150 | C1 |
| C-22 | `kr_comb_queen.glb` | attach; MM8 `mm8_m556.glb`, "Wasp Warrior C", x 2.4 | 12229 The Comb Queen (D05 boss, 140 x 380, hovers) | A rigid royal abdomen and a crown; her own skin; a socket for `KRHoney`. Clips Fly, FlyFast, Attack, Fidget, Hit, Death | source | 45 | C2 |
| C-23 | `kr_seedlight.glb` | reskin; MM8 `mm8_m528.glb`, "Will ' O Wisp A", x 1.0 | 12310 to 12312 Seedlight, Pollen Light, Corona Seedlight (40 x 80; C x 1.2). 12490 to 12492 (wave 3): an amber skin | Skins A, B, C and amber; emission | source | 15 | C2 |
| C-24 | `kr_couatl.glb` | reskin; MM8 `mm8_m408.glb`, "Couatl (winged snake) A", x 1.5 | 12300 to 12302 Plumed Couatl, Sun Couatl, Feathered Elder (60 x 180; C x 1.15, summoned only) | Skins A, B, C. The source is on the MM6 to MM8 rework list | source | 15 | C2 |
| C-25 | `kr_treant.glb` | reskin; MM7 `mm7_m479.glb`, "Treant A", x 1.0 | 12240 to 12242 Blossom Treant, Old, Crown (90 x 420; B x 1.15, C x 1.3). 12410 to 12412 Russet Treants (wave 3; base x 1.15; B x 1.1, C x 1.2) | Blossom skins A, B, C; russet-leaf skins. Rooted: the file has only Standing, Attack, Hit, Death | source | 15 | C2 |
| C-26 | `kr_unicorn.glb` | reskin; MM8 `mm8_m544.glb`, "Unicorn A", x 1.0 | 12250 to 12252 Ribbon Unicorn, Banded Unicorn, Herd Sire (60 x 200; C x 1.12) | Skins A, B, C. The Cast clip is the one `unicorn.lua` performs | source | 15 | C2 |
| C-27 | `kr_islandback.glb` | attach; MM8 `mm8_m580.glb`, "Dragon Turtle C", x 2.2 | 12299 The Islandback (the Lilymere, 480 x 700; it only swims) | A meadow and a canister as rigid parts on the Shell bone; its own skin. Clips SwimIdle, Swim, Bite, Fidget, Hit, Death | source | 45 | C2 |

Also in wave 2, on files already claimed: the White Hart's skin (C-13), the griffin tiers (C-11), the Winter and
Spring dressings (C-21). Start ahead: C-28, C-29, and the Husbandman's masters (C-44).

## Wave 3: Lastleaf, D08, D09, D10, D12

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-28 | `kr_tiller.glb` | new; rigid, built in Blender | 12050 to 12052 Tiller, Harrow Tiller, Deep Tiller (150 x 220; C x 1.12). 12059 Old Share (the Tiller Yard, x 3.0, 380 x 520) | A hull, two track loops, a prow of shares, one eye (b01). A rust-green skin for Old Share; look at its paint at three times the size before install | Juggernaut, `mm8_m608.glb` | 20 | C1 |
| C-29 | `kr_heliostat.glb` | new; rigid, built in Blender | 12060 to 12063 Heliostat, Burning Glass, Solar Array, Lamp Mirror (100 x 300; C x 1.15; the Lamp Mirror is D13's, wave 4) | Two counter-turning rings of mirror plates. An attack clip of 2.4 s with its impact at 2.0 s and the hub glowing from its start (`events.attack_ranged.glow`): the beam's tell. Tell lane W if the turn-based test cuts the clip | Robot, `mm7_m386.glb` | 20 | C1 |
| C-30 | `kr_miller.glb` | new; own rig, hard-surface | 12124 The Miller (D08 boss, 140 x 440, walks slowly) | A squat torso with two millstone arms | Robot, `mm7_m386.glb` | 40 | C1 |
| C-31 | `kr_hydra.glb` | attach; MM7 `mm7_m266.glb`, "Hydra C", x 1.0 | 12400 to 12402 Peacock Hydra, Crested Hydra, Pavonine Hydra (150 x 330; B x 1.1, C x 1.2). 12409 The Seven-Crowned (D09 boss, x 1.6, 240 x 520, swims) | Five heads (bones Head1 to Head5), not seven. One peacock crest model on each head's socket, as attachments the boss's script can take off and put back (test E-6; if it fails the crests stay on). Two burnt stumps as rigid parts on the boss | source | 45 | C2 |
| C-32 | `kr_furrowback.glb` | reskin; MM8 `mm8_m516.glb`, "Thunder Lizard C", x 2.2 | 12420 to 12422 Furrowback, Bull Furrowback, Elder Furrowback (190 x 380; B x 1.1, C x 1.2) | Skins A, B, C | source | 15 | C2 |
| C-33 | `kr_greenwolf.glb` | attach; MM8 `mm8_wolf.glb`, "Dire Wolf C", x 1.0 | 12430 to 12433 Greenwolf, Mossback Wolf, Leafmane Alpha, Greenwolf Whelp (55 x 130; C x 1.2, D x 0.7) | Green-grey skins; a rigid leaf mane on the neck bone (none on the whelp). The source was rebuilt on an MM9 skeleton on 2026-12-02: read its bone names from the file | source | 30 | C2 |
| C-34 | `kr_basilisk.glb` | reskin; MM9 `mm9_basilisk.glb`, "MM9 Basilisk A", x 1.4 | 12440 to 12442 Garden Basilisk, Hedge Basilisk, King Basilisk (80 x 130; B x 1.1, C x 1.25) | Kore's own copy, skins A, B, C | Thunder Lizard, `mm8_m516.glb` | 15 | C2 |
| C-35 | `kr_mycoid.glb` | reskin, and attach for the boss; MM9 `mm9_jelly.glb`, "MM9 Jellyspore A", x 1.3 | 12460 to 12462 Mycoid, Puffcap, Sporemother (70 x 190; B x 1.12, C x 1.25). 12469 Old Mould (D10 boss, x 4.5, 300 x 620, rooted) | Kore's own copy, skins A, B, C; rigid shelf-fungus parts, a skin and a mouth socket for `KRSpit` for Old Mould; look at its paint at 4.5 times. If the copy cannot be used: MM7's ooze `mm7_m298.glb` | Gargoyle, `mm7_m234.glb` | 30 | C2 |
| C-36 | `kr_mould_carpet_actor.glb` | new; prop-actor | 12463 Mould Carpet (D10, 160 x 60, rooted) | Flat: Standing, Hit, Death | Gargoyle, `mm7_m234.glb` | 10 | C1 |
| C-37 | `kr_cull.glb` | reskin; MM6 `mm6_hyd.glb`, "BHydra A", x 1.0 | 12470 Cull (140 x 300) | A pallid skin: a three-headed hydra draft | source | 15 | C2 |
| C-38 | `kr_cull_wyrm.glb` | reskin; MM6 `mm6_wyrm.glb`, "DragonLand A", at 0.45 of its binding scale (the note's 0.55 for C already holds its `size` 1.2) | 12471 Wingless Cull (140 x 300), 12472 Great Cull (x 1.2, 168 x 360); the Midden (L-2) and D10 | A pallid skin: a wingless dragon draft. Lane W gives the two rows this file as their own `body` in wave 0 (PLAN.md section 10, item 17) | source | 15 | C2 |
| C-39 | `kr_crow.glb` | reskin; MM9 `mm9_crow.glb`, "MM9 Bird A", x 1.0 | 12480 to 12482 Gleaner, Rook Gleaner, Carrion Gleaner (40 x 60; B x 1.15, C x 1.3). 12360 to 12362 Shrike, Butcher Shrike, Lammergeier (D07, wave 5; x 1.3; C x 1.3) | Kore's own copy, as it is or a plain reskin; shrike skins in wave 5. Has Perch and PerchFidget | Harpy, `mm7_m262.glb` | 15 | C2 |
| C-40 | `kr_sire.glb` | clip; MM8 `mm8_m492.glb`, "Dragon C", x 1.0 | 12539 The Sire (the Russetwood, 330 x 600) | A gold skin; one new clip pair `Sleep` and `Wake` (if they fail, a held Fidget frame). It fights on the ground: the file has no flight clip. The source is on the MM6 to MM8 rework list | source | 15 | C2 |
| C-41 | `kr_sensor_post_actor.glb` | new; prop-actor | 12550 to 12555 Sensor Post (the Gold Fields, 50 x 360). Descriptors `KR Sensor Post 1` to `6` | Standing (the eye sweeps), Hit, Death; `Socket_Tag` | Gargoyle, `mm7_m234.glb` | 10 | C1 |
| C-42 | `kr_hung_seed_pod_actor.glb` | new; prop-actor | 12561 Hung Seed Pod (the Russetwood, 60 x 140, hangs) | Standing (sways), Death (falls); `Socket_Tag` | Gargoyle, `mm7_m234.glb` | 10 | C1 |

Also in wave 3, on files already claimed: the Harvest Warden's dressing (C-21), the banks' Lastleaf skin (C-20),
russet treants (C-25), amber seedlights (C-23). The Lastleaf Gardeners and koi need bindings only (B, C, C).

## Wave 4: D13, D14

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-43 | `kr_seed_pod.glb` | new; prop-actor | 12130 Seed Pod (D14, 70 x 120, rooted) | Standing, `Hatch`, Death | Titan, `mm7_m414.glb` (the family's `borrow`) | 10 | C1 |
| C-44 | `kr_husbandman.glb` | new; the one expensive model | 12139 The Husbandman (D14, 330 x 1,400, anchored) | A torso and six arms on a tree (b05): a static root and trunk, an animated upper body, six arm chains with hands that hold shears, a knife, a watering rose, a hook, seed and a lantern (tools as attachments). Clips: Standing, Fidget, a six-arm sweep with a 3 s wind-up, a throw (`KRSawDisc`), a lob (`KRSeedPod`), a cast, Hit, Death. Precedents: Hesper's Hive Queen (static root) and Sin-Harvester (four arms). Ask lane D for the trunk it stands in (1,024 across) | Titan, `mm7_m414.glb` | 200 | C1 |

Also in wave 4: the Lamplighter's dressing (C-21), the Lamp Mirror's binding (C-29).

## Wave 5: balance, then D07 and D11

| Line | File | Kind and source | Rows | What is made | Wears until then | Plan | Worker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-45 | `kr_bull.glb` | reskin; MM8 `mm8_m564.glb`, "Gorgon C", x 1.0 | 12450 to 12452 Brass Calf, Bronze Bull, Iron Bull (120 x 260; A x 0.85, C x 1.12). 12459 The First Bull (D11 boss, x 1.6, 190 x 420). Ships only with D11 | Brass, bronze and iron skins; burnished brass for the boss | source | 15 | C2 |
| C-46 | `kr_sunbird.glb` | reskin; MM8 `mm8_m572.glb`, "Phoenix C", x 1.0 | 12369 The Sunbird (D07 boss, 150 x 330). Ships only with D07 | A gold-white skin. Its script performs the Dead pose before the rebirth | source | 15 | C2 |

Also in wave 5: shrike skins (C-39), the Rainmaker's binding (C-17), the death-length pass over every Kore body,
the boss silhouette sheet, and, only if the orchestrator asks, the First Griffin's second wing pair (C-11, K-23).
