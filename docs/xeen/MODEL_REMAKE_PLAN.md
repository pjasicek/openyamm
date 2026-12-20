# Xeen: monster and NPC model plan (remake, rebind or reskin)

Audit of 2026-11-30, for lane S. It goes through every Xeen descriptor's 3D body against the original Xeen art and
says, family by family, whether the body stays, moves to another installed model, gets new skins, or needs a new
model through the creature-to-3D pipeline. [MONSTERS_AND_ITEMS.md](MONSTERS_AND_ITEMS.md) §2 is the earlier plan and
still lists the stat side. Where the two documents disagree about a body, this plan wins.

## 1. Where things stand

| Body | Descriptors | Models | Monsters on a first visit* |
| --- | --- | --- | --- |
| Own Xeen models (witch, sorceress, sprite, toad, swarm and doom bug, scorpion, electrapede, mantis, sabertooth, mole, sand worm, armadillo, octopod, flying feet, guardian, carnage hand, Xeen's Guard; pharaoh and goblin-eared children reworked from MM bodies) | 57 | 22 | ≈ 630 (16 %) |
| MM6–MM9 bodies copied into the Xeen world as `xeen_*` copies with Xeen colour tiers | 220 | ≈ 40 | ≈ 2,390 (61 %) |
| Unchanged MM6–MM8 models and skins | 65 | 25 | ≈ 900 (23 %) |

\* About 2,470 placed Xeen actors plus about 1,440 from outdoor spawn points (each point counts as the middle of its
`map_stats` group size). Street villagers are not included: 265 actors on 46 stock MM6–MM8 townsfolk rows, by D-96.

How the comparison was made:
- `level_generation/creatures/xeen_model_audit_20261130/compare_sheets.py` puts each family's original Xeen sprites
  (`reference/mm4_5_world_of_xeen/unpacked/sprites/`, image numbers from `research/XEEN_SYSTEMS.md`) beside the
  bestiary captures of our bodies (`output/xeen_site_monsters/`, captured 2026-11-21). The sheets are written to
  `sheets/`. `sheets/candidates_installed.jpg` shows the installed MM6–MM9 models considered for rebinds.
- `encounter_counts.py` writes the per-descriptor counts (placed plus spawned) to `tiercounts.json`.
- Spawned monsters count under their A tier, because spawn points name the family and the game picks the tier.
- Some families have no original image because their tier names are invented. Those families are judged by name
  only and keep their body unless noted.
- **Correction (2026-12-01).** The first `compare_sheets.py` showed the picture whose number equals the monster's
  index in `XEEN_SYSTEMS.md`. About 60 Xeen monsters draw a different picture
  (`xeen_tiers_claude/xeen_monster_images.json`), and the script now looks it up. Rows of this plan that were affected:
  - The Coven rows (D62 Witch, D63 Coven Leader) draw image 63: green skin, blue hair, purple robe, a gold staff with a
    red jewel. R7's "purple hair, brown robe, orb" was image 62, the Sewer Hag, which has no row.
  - Polter-Fool (X78) draws X10, the Mad Fool: a jester in a grey-checked suit, juggling. Ghost Rider (X79) draws X29,
    the Jouster: a mounted knight with a lance. Both still use the MM6 sheet ghost; see the open questions in §8.
  - Character rows draw their base family's picture: Sandro D34, Count Draco X48, Count Blackfang D58, Barkman D19,
    Yog D6, Sky Golem D24, Gurodel D22 (the giant). Guardian X21 and Yak Lich X41 draw X83, the floating skull.
  - All the images named for N1–N7 and R1–R6 were right.

## 2. New models (creature-to-3D pipeline)

Every new model follows the standing rules:
- Step 0: five HD master images made from the original Xeen sprites.
- One texture set with a region mask and colour ramps for the tiers, plus a 1K head set where there is a face.
- PartUV atlas, a 4K Meshy paint downsampled once, and gutter fill.
- Humanoids follow the humanoid NPC playbook and its arm and hand gate; non-humanoids follow the quadruped playbook or
  the rigid-flyer route of the magic constructs.

Past Xeen creatures cost 15–35 Meshy credits each, so N1–N7 come to about 150–250 credits. The list is in priority
order: how wrong the current body looks, times how often players meet it, with an earlier act winning a tie.

| # | Model | Rows it takes over | Met on a first visit | Original | Now | Route |
| --- | --- | --- | --- | --- | --- | --- |
| N1 | **Evil Archer: human male bowman** | Evil rangers A–C (Evil Archer, Evil Ranger, Elite Ranger) | ≈ 66 (X2 camps, X3, X5; Act I) | X43 bare-armed man in brown leather with a longbow. X35 Evil Ranger: hunched figure in a purple hood | MM6 female archer (`xeen_arc1`) | Humanoid playbook. Bow in a hand socket, quiver, ranged and melee clips. The hood is a tier region (B purple hood, C dark). Barbarian Archer D/E stay on `xeen_arc1`, since Xeen's barbarians are women. Zero-credit fallback: a Xeen copy of MM7's Archer (`mm7_m154`, human male) with brown-leather tiers |
| N2 | **Orc** (squat, pig-snouted, spear and round shield) **with a shaman tier** | Orcs A–C, Drum-Master, Orc warband A–D (Elite, Shaman, Captain, Snog), Shaalth | ≈ 150 (X1, X7, Orc Caves, Temple of Bark) | X6 Orc, D40 Orc Guard (bearded, sword), D43 Orc Shaman (horned helm, blue robe, staff) | MM7 goblin in a tan skin (`xeen_m246`); the shaman on MM6's goblin shaman | Humanoid playbook. Spear, shield and staff as attachments; one body; the shaman as a tier with helm and robe regions plus a cast clip. Replaces both goblin bodies in these families |
| N3 | **Annihilator** (spider-legged mech with twin gatling arms) | Robot B | ≈ 56 (D6, DD-17, DD-22, FD-01) | D2 | MM6's floating sphere robot | Arthropod rig like the scorpion and electrapede; gun barrels spin on the attack; ranged energy missile. Patrol (A) and Autobot (C) **stay** on the sphere robot: it already matches the Autobot (D3, a red flying disc), and its native grey/blue/red skins fit |
| N4 | **Demon head** (floating horned head, mouth full of teeth) | Demon A (Demon), Demon B (Devil) | ≈ 94 (XD-16, XD-19) | X64 and X70 | MM6 winged humanoid demon | Rigid hovering model with a jaw bone, built like the Carnage Hand and Guardian; two skins (Demon: black and yellow teeth; Devil: red with brown horns). Screamer: R10. Barkman keeps the MM6 demon with his own skin (T1). Lord Xeen stays on `xeen_demon` |
| N5 | **Giant**: two-eyed, bald, orange-skinned brute (an over-sized Xeen ogre) | Giant B/C (wild Giant and Elder Giant), Giant E/F (the People's Giant and Elder Giant) | ≈ 26 placed, more as spawned tiers (X5, D5, DD-24) | D22 | MM8 cyclops for every tier | Humanoid playbook at giant scale; tiers by skin and necklace. Cyclops A/D stay on MM8's cyclops, which matches X57. The installed MM9 giant was ruled out: it is a human barbarian. **Option once N5 is installed:** Xeen's Ogre (X32: bald, grinning, black fur vest) is a smaller version of the same brute, so the ogres (≈ 122) could move onto N5 at ogre scale. Decide after seeing N5 in game |
| N6 | **Ninja** (masked, close-fitting dark blue or black) | Ninjas A–D, Clan Master | ≈ 32 (XD-22 Ninja Pagoda) | X24 | Hooded MM6 monk robe with no visible face | Humanoid playbook. Paired short blades or a sword; tiers by colour (Shadow Ninja charcoal, Master black and red) |
| N7 | **Hell Hornet** (flying beetle with green wings) | Hornets A–C | ≈ 18 (D3 Aging Forest) | D20 | MM8 humanoid wasp warrior with sword and shield | Rigid flyer with wing bones, or derived from the doom bug's body; tiers for Hornet Swarm and Hornet Queen (queen scaled up) |
| N8 | *Optional:* **Beholder Bat** (big eye with bat wings) | Night Bat C | ≈ 23 (DD-02, DD-10a/b, X3) | D18 | Red tier of the MM6 bat | Small rigid flyer, or the bat's wings around a new eye body |
| N9 | *Optional:* **Gamma Gazer** (a body of many serpent stalks) | Eye C | ≈ 6 (DD-17) | D28 | MM6 beholder in a green tier | Build only if the eye family gets a closer look later. Floating Eye and Terrible Eye stay on the beholder |

## 3. Rebinds to installed models (no Meshy)

Each rebind is a Xeen copy of the model (D-44: no binding points into `worlds/mm9/`, and none into another world
when it needs Xeen tiers), new skins through the `xeen_tiers_claude` route, and a bestiary recapture.

| # | Rows | Met | Now | New body | Why |
| --- | --- | --- | --- | --- | --- |
| R1 | Great birds C: Griffin | ≈ 21 (D5, D7, X9) | MM7 roc | MM7 griffin `mm7_m258` (already used by the Tethered Griffin) in a golden-yellow skin, D27 | The griffin currently looks like an owl-faced roc |
| R2 | Great birds A/B: Vulture Roc, Roc | ≈ 180 (D4/D5/D6 spawns, X9). **The most common Xeen encounter** | MM7 roc in its native brown, with **no difference between tiers** | Xeen copy of `mm7_m390`. Vulture Roc: red-black wings, white ruff, bald red head (D59). Roc: blue (X66) | Cheap, and seen more than any other monster |
| R3 | Spirits B/C: Tomb Guard, Tomb Terror | ≈ 27 (DD-03) | MM6 sheet ghost | Xeen copy of MM7's hooded ghost `mm7_m242` (Shade/Ghost). Tomb Guard: small, black hood (X33). Tomb Terror: large, grey, skull face (X51) | The originals are hooded wraiths. Polter-Fool and Ghost Rider keep `mm6_gst` for now (see the correction in §1) |
| R4 | Yak Master (boss), Lich D: Power Lich | 1 + 6 | MM6 cleric; MM6 lich | `xeen_guardian` (the floating skull) with skins: Yak Master a white skull with a red forehead gem (X83 is that image), Power Lich bronze (D34) | Both originals are floating skulls |
| R5 | Troll C and Warren Troll C: Ice Troll | ≈ 4 placed plus spawned C tiers (X5, DD-11c) | MM7/MM8 troll in a blue skin | `xeen_bf` (the yeti body of the Snow Beast) in an ice-cyan fur skin, distinct from the Snow Beast's grey-white | X53 is a shaggy ice beast, not a troll |
| R6 | Great lizards A–C: Iguanasaurus | ≈ 38 (D5 spawns) | MM8 Thunder Lizard (a thin, upright basilisk) | Xeen copy of the MM9 basilisk `mm9_basilisk` (a sprawling quadruped) in bright green tiers | D29 is a squat, sprawling green lizard |
| R7 | Coven A–C | ≈ 31 (D4, DD-20) | MM7 Moon cleric | `xeen_witch` tiers: purple hair, brown robe, orb glow (D62); the Coven Mother darker | Already intended in lane S's notes; the Coven Head Witch is on `xeen_witch` already |
| R8 | Sewer stalkers B/C: Sewer Stalker, Stalker Matriarch | ≈ 47 (DD-18, DD-20) | MM8 ratman | `xeen_toad` in sewer-green skins with red eyes (D4: a squat green crawler with a wide mouth) | Wererat A and Rooka stay on the ratman: Rooka is a rat in the source (D76) |
| R9 | Elemental golems B/C/E: Water Golem, Cloud Golem, Sky Golem | ≈ 54 (XD-10, D7, X8, X9, FD-03) | MM7 golem painted blue or white | `xeen_m504` (the earth elemental's lumpy body) with water, cloud-white and sky-blue skins | X28 and X60 are shapeless masses of water and cloud, and a painted golem with stripes reads as a statue. Sand Golem and Lava Golem stay on the golem |
| R10 | Demon C: Screamer | ≈ 11 (XD-16, XD-19) | MM6 demon | Xeen copy of the madman body `mm6_pmn2` in a pale, blood-streaked skin with blue trousers (D67) | The original is a tormented, screaming man |
| R11 | Night Bat A: Bat Queen | 4 (X3) | Blue tier of the MM6 bat | Xeen copy of the harpy `mm6_hrp`: blue skin, dark bat-like wings (X16) | X16 is a winged woman. Low priority |
| R12 | Cloud dragons A: Water Dragon | ≈ 30 (X2 lake placed, X7 spawns) | MM6 dragon in turquoise | **Check first:** if its X2 and X7 spots are in water, move it to a Xeen copy of the MM6 sea serpent `mm6_seas` (X59 is a serpent rising from waves); otherwise keep it | Moving it would also need the X7 spawn rows to stay on water |

## 4. Same model, skins and small fixes only

| # | What | Rows |
| --- | --- | --- |
| T1 | **Characters' own skins**, matched to their portraits; today they share skins with other rows | Crodo and Ellinger (MM7 `m274` native skins), Sandro and Sandro Risen (stock `lch_c`), Count Draco and Count Blackfang (both `m422_c`), Barkman (the Devil's skin), Yog (Barbarian C's). The Druidess stays on `mm6_dru1` (row 517 must stay hostile) |
| T2 | Tier colours that miss the original | Great Hydra purple (X71); Gnome Vampire grey and scaled to about 0.75 (X48 is small and hunched); Mad Dwarf a green cloak (X7) |
| T3 | Xeen tiers on families still in MM6–MM8 native skins (optional; they read well but look exactly like their MM6–MM8 counterparts) | Harpies, Barbarians A–C, Liches A–C, Eyes A–B, Wolf A, Snake Men, Polter-Fool and Ghost Rider (`mm6_gst`) |
| T4 | Attachments, optional | Skeleton A: horned helm, purple cape, round shield (X8) |

## 5. Families that keep their body and skins

These match the originals closely enough:
- **Goblins and gremlins:** Xeen's gremlins are spindlier imps; keep them, and remake only if a player points it out.
- **Humanoids:** mad dwarves, trolls A/B, minotaurs, barbarians, outlaws, Burlock knights and renegades (the mounted
  Jouster has no placed row), dark knights, witches, sorceresses, wizards, floating mages, cultists and heretics,
  madmen (one placed actor).
- **Undead:** skeletons, the rotting dead, pyramid mummies, vampires.
- **Animals and vermin:** bats, spiders, arachnoids, swarms, giant crawlers, mantis ants, oozes, rats, wolves (with
  the sabertooth and the snow beast), werewolves, moles, sand worms and the armadillo, toads, swamp things, octopods,
  serpents and cobras, sprites and dark sprites.
- **Others:** both gargoyle families, material golems, sand and lava golems, magic constructs, the four elemental
  families, cloud dragons (apart from R12), dark dragons, hydras (apart from T2) and undead dragons.
- **Ogres:** keep them, apart from the option under N5.

## 6. NPCs and townsfolk

- **NPC portraits:** all 430 are newly generated for Xeen; nothing to do.
- **Named characters in the world:**
  - Most stand on Xeen bodies already: knights, sorceresses, wizards and clerics with their own skins, the pharaoh,
    Sablewing, Slick, the goblin-eared children.
  - The captives, Alicia, Sheewana, Nathan and Sky, Lacey and Stumpy keep their MM7/MM8 bodies.
  - The rest need only T1 skins.
- **Street villagers:** keep the stock MM6–MM8 townsfolk; D-96 chose them on purpose, with palettes matched to race.
  The one gap is the treehouse sprite village, which has no villagers because no peaceful sprite row exists. Add a
  friendly sprite townsfolk row bound to `xeen_sprite` (a binding, not a model) and place its villagers.

## 7. Order of work

1. **Rebinds and skins first: no Meshy, and most of the visible effect.**
   - Do R2 and R1 first: the great birds are met about 200 times.
   - Then R7, R3, R4, R5, R6, R8, R9, R10, T1, T2.
   - Recapture the bestiary afterwards (lane G, `tools/xeen_site/capture_monsters.py --ids ...`).
2. **New models:**
   - N1 the Evil Archer and N2 the orc (Act I, about 215 encounters between them).
   - Then N3 the Annihilator and N4 the demon head (the Act V–VI dungeons).
   - Then N5 the giant, and decide the ogre option. Then N6 the ninja and N7 the hell hornet.
   - N8 and N9 only if wanted.
3. **R11, R12 (after its water check), T3, T4, and the sprite villagers** when there is time.

Each step ends the usual way:
- Bind in `worlds/xeen/models/actors.yml` and update the family's `model`, `sprites` or `skin` in
  `source/monsters.yml`.
- Run `tools/xeen/check_actor_heights.py`, the floor audit, and an in-game tour or check of the placed map.
- Recapture the bestiary.
- Change [MONSTERS_AND_ITEMS.md](MONSTERS_AND_ITEMS.md) §2's Model column where a family's body changed.

## 8. Execution (started 2026-12-01)

The user asked on 2026-12-01 to carry the plan out with eight agents at once ("make this into a plan and start doing
it, use 8 subagents"). That approves the Meshy spend for N1–N7. N8 and N9 stay optional and are not started.

| Agent | Work | Project folder |
| --- | --- | --- |
| `xr-rebind-a` | R2, R1 (great birds), R3 (tomb ghosts), R4 (floating skulls), R5 (Ice Troll), R6 (Iguanasaurus) | `level_generation/creatures/xeen_tiers_claude/remake_a/` |
| `xr-rebind-b` | R7 (coven), R8 (sewer stalkers), R9 (water, cloud and sky golems), R10 (Screamer), T1 (character skins), T2 (tier fixes) | `level_generation/creatures/xeen_tiers_claude/remake_b/` |
| `xn-archer` | N1 Evil Archer | `level_generation/creatures/xeen_archer_claude/` |
| `xn-orc` | N2 Orc with the shaman tier | `level_generation/creatures/xeen_orc_claude/` |
| `xn-annihilator` | N3 Annihilator | `level_generation/creatures/xeen_annihilator_claude/` |
| `xn-demonhead` | N4 demon head | `level_generation/creatures/xeen_demonhead_claude/` |
| `xn-giant` | N5 giant | `level_generation/creatures/xeen_giant_claude/` |
| `xn-ninja` | N6 Ninja | `level_generation/creatures/xeen_ninja_claude/` |

Queued for the first free agent: N7 Hell Hornet; then R11, R12 (water check first), T3, T4 and the sprite villagers.

Rules for this run, on top of the AGENT_GUIDE's:
- **Heavy jobs** (Blender bakes, game runs, bestiary captures) go through
  `output/xeen_model_remake/heavyslot.sh <cap GB> <command...>`. It holds one of three slot locks, so at most three
  agents run heavy jobs at once, and then calls `tools/heavy.sh`.
- **Shared binding files.** Agents edit `assets_dev/worlds/xeen/models/actors.yml` and `source/monsters.yml` only
  while holding `flock output/xeen_locks/bindings.lock`. Inside the lock they re-read the file, make targeted edits,
  run `build_world.py` when `monsters.yml` changed, and run the actor-model check. The lock is held only for that.
- **Docs.** Each agent writes a README in its own folder. It does not edit this file, `lanes/S.md` or
  `MONSTERS_AND_ITEMS.md`. The orchestrating session writes the results back into those after each report.

### Progress

| Item | State |
| --- | --- |
| R1–R6 | **done** 2026-12-01 (`xr-rebind-a`, no Meshy): `xeen_m390` rocs (`xroc_a/b`), `xeen_m258` griffin (`xgrf_a`), `xeen_m242` tomb ghosts (`xghs_a/b`), `xeen_guardian` skins `xgdn_yak`/`xgdn_lich`, `xeen_bf` `xbf_b`, `xeen_basilisk` `xbas_a-c`. Sheets and README in `xeen_tiers_claude/remake_a/`. Open: collision heights of the ghosts, skulls, Ice Troll and Iguanasaurus left as they were (a DD-03/FD-04 rebuild could take the drawn heights) |
| R7–R10, T1, T2 | **done** 2026-12-01 (`xr-rebind-b`, no Meshy), except the Mad Dwarf's green cloak, which needs a cape attachment. Coven on `xeen_witch` `xcov_a-c` (colours from image 63); sewer stalkers on `xeen_toad` `xstk_b/c`; water, cloud and sky golems on `xeen_m504`; Screamer on `xeen_m438` (MM7 zombie: shirtless, bloodied, closer than the madman) `xscr_a`; own skins for Crodo, Ellinger (`xeen_m274`), Sandro (`xeen_lch`), Draco and Blackfang (`xeen_m422`), Barkman (`xdem_bark`), Yog (`xeen_bar1`); Great Hydra purple (`xeen_hyd` `xhyd_c`); Gnome Vampire grey at 0.75 model scale. README and sheets in `xeen_tiers_claude/remake_b/` |
| N5 | **done** 2026-12-01 (`xn-giant`, 20 cr): `xeen_giant.glb` plus two hook attachments, scale 152 (304 tall). Skins `giant_b` (D22: orange, magenta trousers, black beard), `giant_c` (elder, grey beard), `giant_e` and `giant_f` (the People: green or teal trousers, no hooks, throw rocks). Ogre option compared in `review/ogre_option.png`: X32 is a different design, so the ogres were not moved. Open: a loose fist grip (5.0× knuckle stretch). README and sheets in `xeen_giant_claude/` |
| N1 | **done** 2026-12-01 (`xn-archer`, 30 cr): `xeen_archer.glb` plus the bow, arrow and hood attachments, a human male with the bow in his right fist. Skins `xarch_a` (X43, brown leather, bare-headed), `xarch_b` (X35, purple hood, teal, magenta), `xarch_c` (near-black violet). Real AttackRanged draw from the quiver; the melee clip swings the bow. The fallback `mm7_m154` was not needed. Open: no long cape from X35; the bow tip grazes the body in the blow; a 46° hand snap after the release. README and sheet in `xeen_archer_claude/` |
| N2 | **done** 2026-12-01 (`xn-orc`, 25 cr): `xeen_orc.glb` plus the spear, sword, staff, shield and skull-helm attachments; 9 row skins. Tier pass: Orc Guard C and Orc Elite follow D40 (brown vest, green trousers, grey arms; Elite darker, with a shield); Orc Shaman and Shaalth follow D43 (blue, and indigo for the boss). Four colour regions (tunic, trousers, skin, gloves), so every cap is plain steel; D40's teal shirt and D43's fur chest would need a second material. `xeen_m246` is no longer bound by anything. README and sheets in `xeen_orc_claude/` |
| N6 | **done** 2026-12-01 (`xn-ninja`, 20 cr): `xeen_ninja.glb` plus the `xeen_ninja_sword.glb` attachment (9,542 tris), skins `xnin_a` blue (X24), `xnin_b` charcoal, `xnin_c` black and red, `xnin_d` moss green, `xnin_m` crimson for the Clan Master. Stars are thrown with the left hand. Open: the C tier's feet read as bright red bare feet; jacket tails clip by 4–5 cm in Running and Hit. `xeen_mnk1` is no longer bound by anything. README and sheets in `xeen_ninja_claude/` |
| N3 | **done** 2026-12-01 (`xn-annihilator`, 15 cr): `xeen_annihilator.glb` (8,727 tris; Meshy torso and guns, hand-built legs and six-barrel gatlings on spinning `Barrel_L/R` bones), skin `annihilator_a` (4-channel mask). Robot B now walks (`fly: N`, as Xeen's own data has it) and fires its energy bolt from the right muzzle. The collision radius stays 63 though the blades reach 129. README and sheet in `xeen_annihilator_claude/` |
| N4 | **done** 2026-12-01 (`xn-demonhead`, 15 cr): `xeen_demonhead.glb` (8,290 tris, hand-built interlocking teeth, mask skin/horns/teeth/spikes), skins `xdh_demon` and `xdh_devil`; Demon A/B now `fly: Y` (both originals fly), cast from a mouth socket, no burn death. README and sheets in `xeen_demonhead_claude/`. Not yet seen on its placed spots in XD-16 and XD-19 |
| N7 | **done** 2026-12-01 (`xn-hornet`, 15 cr): `xeen_hornet.glb` (7,069 tris, six legs, wing hinges, extending proboscis), skins `hornet_a` (D20 teal and green), `hornet_b` (amber, invented), `hornet_c` (violet queen at 1.3×, invented); seen in D3 and XD-21. A later D3 rebuild could take heights 141 and 184 (now 220). `xeen_m556` is no longer bound by anything. README and sheets in `xeen_hornet_claude/` |
| R11, R12, T3, T4, Mad Dwarf cloak | **done** 2026-12-01 (`xr-rebind-c`, no Meshy). R12 kept on the dragon: X2's lake spots are water, but X7's 18 spawn points are mountain, and the `Swimmer` kind does not keep a spawned actor off land. Bat Queen on `xeen_hrp` `xhrp_bq`. Skeleton A has a horned helm, a shield and a built purple cape as attachments. Mad dwarves have a built cloak per tier. T3: harpies `xhrp_a-c`, barbarians `xbar_a-c` (`xeen_bar1` rebuilt with hair and skin regions), Snake Men `xeen_m524` `xsnk_a-c`. Wolf A, liches and eyes skipped. README and sheets in `xeen_tiers_claude/remake_c/` |
| **Total** | Round 1: N1–N7 for 145 Meshy credits. Round 2: N10 and N11 for 40 credits; N8, N12 (fallback) and the polish passes for 0; R1–R11, T1–T4 done with no Meshy; R12 kept by its water check. N8 and N9 not started (optional) |
| **Round 2 (D-243, 2026-12-01)** | three deciders on the open calls, see DECISIONS.md D-243 |
| Polish of N1, N5, N6 and the cloaks/capes | started (the original agents) |
| In-map check of every new body | **done** (`xv-maps`, 16 maps; sheets `output/xv-maps/contact_*.jpg`). Faults: the Annihilator's gun arms reach into FD-01 and DD-22 walls (sent back to `xn-annihilator`); the archer's arrow and bowstring were not visible at the aim on X2 (sent to `xn-archer`). Not covered: Hornet C, the giants, skeletons and mad dwarves (polish passes running). Also noted for a map lane: a cutscene starts seconds after arriving in FD-01 and moves the party outside |
| N10 Clouds ogre | **done** (`xn-ogre`, 20 cr): `xeen_ogre.glb` (X32: a bald, round head, black fur vest, thin limbs, frog feet; 11,494 tris), skins `ogre_a` (X32), `ogre_b` chestnut, `ogre_c` silver fur, `ogre_chieftain` crimson fur; scale 105 (177, no rebuild); claw swipe, no sword. Seen in X4 and XD-21. Open: the grin is smaller than X32's toothy one (no jaw); three fingers and a thumb; the head atlas is at 63 %. The Darkside ogres stay on `xeen_ogr` |
| N11 Jester | **done** (`xn-jester`, 20 cr): `xeen_jester.glb` (X10, 10,046 tris), three juggling balls on their own bones in every clip, a front-kick attack. Mad Fool 11231 skin `xjst_a` (opaque, though nothing places it); Polter-Fool 11260 skin `xjst_p` (see-through, alpha 0.5), now `fly: N` as in Xeen's data. Seen in XD-21 and X5 (spawned). Open: the check is starker than X10's silver-grey; the X5 placed ones not seen at their own spots; no light burst on the attack |
| D42 ogre skins, Gamma Gazer on the hydra, collision rows and scales, `xeen_seas`, retirements | **done** (`xr-rebind-d`, no Meshy; README `xeen_tiers_claude/remake_d/`). The Darkside ogres have D42 skins `xogr_d/e/f/g/graalg` on `xeen_ogr` (grey skin through a new channel 3). The spear and shield failed the grip gate (the MM6 ogre's sword clips drive the shaft into the thigh) and need authored spear clips. Gamma Gazer on `xeen_hyd` `xhyd_gamma`, `fly: N`. Rescaled: Tomb Terror to 190, Ice Trolls to 200. Rows applied where nothing is placed (Troll C 200, Iguanasaurus 141, Hornet Queen 184). **Held for each map's rebuild**, ready edits in `remake_d/bindings/held/`, because the engine draws a placed actor at its stored height divided by its row's height: Tomb Guard (DD-03), Gnome Vampire (DD-03, XD-24), Hell Hornet and Swarm (D3), Yak Master (XD-06), Power Lich (FD-04), Bat Queen (X3), Water Dragon 11640 (X2), Warren Ice Troll (DD-11c). `xeen_seas` (`xseas_water`) installed, unbound; the row-11646 spec and the X2 `gen.py` steps are in the README §4. Retired: `xeen_m246`, `xeen_mnk1`, `xeen_m556` (with sword and shield) removed from `assets_dev`, sources moved to `assets_legacy/xeen_models_retired_20261201/` |
| N6 polish | **done**: the boots have their own region (near-black), the tails clear the thighs, and the sword rests along the leg in Standing |
| N8 Beholder Bat | **done** (`xn-beholderbat`, 0 cr; hand-built in Blender on the bat's wing rig): `xeen_beholderbat.glb` skin `xbb_a` (D18: a yellow eye with a blue iris and red veins, a red cap with a small top eye, black membrane wings on red bones), 12,592 tris, 55 tall against row 52. Fires from a pupil socket; the eye follows the party. Not yet seen on DD-02, DD-10 or X3 |
| Cloak and cape polish | **done** (`xr-rebind-c`, 0 cr): the cloth is now part of body copies `xeen_dwa1_cloaked.glb` (Mad Dwarf A–D, Clan King) and `xeen_ske_a.glb` (Skeleton A), on cloth bones simulated and baked per clip. The cloak drapes over the shoulders; the arms, legs and floor collide with it; corpses lie flat. Worst penetration is 4.7 cm in Sprint, was 21–30 cm. Harpy hairline cleaned. Limit: a clip switch may show a small jump in the cloth |
| N1 polish | **done** (0 cr): long cape on B and C as two rigid attachments `xeen_archer_capetop/capelow.glb` (purple and near-black violet in game; the lower piece lags behind the legs). The bowstring is 3 mm and kept in every LOD. The arrow is on the string from the nock to the release; the hold after the release is shortened. Melee bow tip clear; hand twist smoothed. Open: the cape is a stiff panel when running and falling; the bow grazes 4.2 cm in Fidget; an arrow showed at the bow in frozen shots only (unconfirmed) |
| N3 wall fix | **done**: narrow carriage at rest (pauldrons fold up and back on their own bones, guns and legs pulled in), the guns open only in AttackRanged; scale 140 → 125 (169 tall); widest point at rest 79 units to the side, 106 forward (muzzles). Clear of FD-01's corridor wall. Trade-off: the resting silhouette is narrower than D2. Option at FD-01, DD-17 and DD-22's next rebuilds: row radius about 106 and the wide pose back |
| N5 polish | **done**: the index finger curls round the hook, knuckle stretch 4.5×; ray-parity contact check (one false reading, the real ones cleared to 3.8 cm in Death) |
| N12 Ghost Rider | **done by D-243's fallback** (`xn-rider`, 0 cr). The mounted knight failed the DD-03 corridor gate: in the South Wing (384 wide) a 250–300-long horse pokes 60–86 units through the walls at radius 57, and radius 135 would block the 256-wide doors (`xeen_rider_claude/review/gate_corridor.txt`). Spirit D is now `xeen_kni_ghost` (a see-through, pale blue-white, blended copy of the Burlock knight, limbs split for sorting) with skin `xkni_ghost` and the sword, drawn 180 tall, `fly: N` (as Xeen's own data has it). Seen in DD-03, XD-21 and X5. A mounted knight would still fit outdoors, for X4's Renegade Jousters later |
| Sprite villagers (D2) | queued: map and town work for A4/A5, not a model |

### Open questions for the user

- **Polter-Fool and Ghost Rider.** The originals are a jester and a mounted knight, but ours are the MM6 sheet ghost.
  The ghost reads well for their names. A jester would need a new model, and no installed body is a rider.
- **Gnome Vampire collision.** The model is drawn at 0.75 scale. A matching collision box (height 132, radius 51)
  needs the descriptor and the 20 placed actors in DD-03 and XD-24 to change together. That is A2's job and the map
  lanes'.
- **Mad Dwarf green cloak** (T2). It needs a cape attachment, because the body has no cloak geometry.
- **Yog's body.** His portrait is a red-bearded man, but he stands on MM6's female barbarian body; only his skin was
  changed.
- **R12 Water Dragon split.** Possible: a placed-only lake tier on a sea serpent copy for X2's three lake dragons,
  with 11640 kept as the flying dragon for X7's mountain spawns. That is work for A2 and A5, and it touches Q-C13 and
  the guide.
- **Mad Dwarf cloak.** It shows only at the edges from the front, and in Run2, Sprint and Fidget the arms pass
  through it from behind (up to 21 cm). The skeleton's cape has the same fault in Hit (up to 23 cm).
- **Bat Queen collision height** stays at 52, while she is drawn about 167 tall. Changing it needs an X3 rebuild.
- **Collision heights after R3–R6.** Tomb Guard and Tomb Terror could take 130 and 220 when DD-03 and FD-04 are next
  rebuilt.
