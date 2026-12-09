# Release 3.6: the commit split (lane R36)

Prepared in scratch indexes only (`output/r36/index`, `output/r36/index_assets_source`); nothing is staged or committed. Base: `main` at `fc4eef1cd0` (the 20 unpushed Hesper commits of lane HR on origin/main `77fa3d8287`), HEAD tree `f907ab8f34`. The user is the sole author; no Co-Authored-By trailer.

How to make one commit (the commit script): `git apply --cached <patch>` when the commit has a patch, else `git --literal-pathspecs add --pathspec-from-file=<adds>`; `git write-tree` must print the tree below; then `git commit -F <message>`. The submodule first (its own add list, in `assets_source`), and the pointer commit last: `git add assets_source` after the submodule commit, whose tree is then the one before it plus that gitlink (`tools/make_split.py --pointer <sha>` recomputes it). If the working tree moved, run `tools/attribute.py` and `tools/make_split.py` again first and compare the trees.

Rebuild: `python3 tools/attribute.py && python3 tools/make_split.py && python3 tools/render_manifest.py` (lanes/R36). Hunk tags of the four shared code files: `work/tags.tsv` (from lane HR's tags, `tools/match_tags.py`).

## Commits

| # | Repo | Title | Paths | Lines | Size | Expected tree | Check |
|---|---|---|---|---|---|---|---|
| 00 | assets_source | Sources for 3.6: MM6-MM8 decoration GLBs, the ice ground layer, MM7 hkm3elw surface maps | 23 | | 46.7 MiB | `17eb9e9f98` | scratch index of the submodule |
| 01 | main | Engine fixes from Xeen's fifth pin archive: walkers round decorations and wall fixtures, water reflections by height, the HUD item under the pointer, a world's house rules; MAW's free saves and Spirit Lash | 45 | +2093 -197 | 4.4 MiB | `59df958fb7` | git apply --cached --check ok, same tree |
| 02 | main | Co-op: monsters hold their target, the quest pouch no longer doubles, MM9 guests talk and train, broken walls and hidden faces reach guests, guests' recovery and solo HUD | 69 | +4572 -240 | 5.7 MiB | `82c3afce82` | git apply --cached --check ok, same tree |
| 03 | main | MAW: MM9's artifact, relic and set weapons get MAW damage and keep their own effects | 9 | +293 -33 | 297 KiB | `c90ebab12a` | git apply --cached --check ok, same tree |
| 04 | main | evt.PlayVoiceLine: spoken lines with subtitles, one at a time; on-leave events know the destination | 13 | +464 -9 | 1.8 MiB | `0f3eb10407` | git apply --cached --check ok, same tree |
| 05 | main | MM6 MMMerge supplements: Castle Alamos asks for its password again; Silver Helm Outpost's and the Temple of the Moon's map variables | 5 | +52 -9 | 435 KiB | `96b287b171` | git apply --cached --check ok, same tree |
| 06 | main | Map Studio: covered contact faces of solid blocks are not built, door leaves inside their frames, Yes/No question buttons, bridge kerb ends, buttress fronts, scatter clear of clicked decorations | 23 | +1968 -118 | 4.4 MiB | `af4ed0966d` | git apply --cached --check ok, same tree |
| 07 | main | MM9 Training Hall: the pole room's beams push the party into the water | 6 | +47 -12, 1 binary | 2.9 MiB | `ead7d60c54` | git apply --cached --check ok, same tree |
| 08 | main | Engine model textures: the current cooks of five keys the MM6-MM8 decorations share with Xeen's mermaid and Hesper's fire props | 8 | +0 -0, 8 binary | 1.7 MiB | `5badf8fcde` | git apply --cached --check ok, same tree |
| 09 | main | Xeen tools: door, face, stair, prompt, click, cliff and town-fit checks in regressions.sh; the mermaid and bronze Gorgon projects; texture classes of the doors | 97 | +4683 -306 | 3.9 MiB | `8d0fe29aa0` | git apply --cached --check ok, same tree |
| 10 | main | Xeen: a player's fifth pin archive (F78-F86): every outdoor map and 59 dungeons rebuilt, single doors on town houses, the mermaid statue, bronze Gorgons, mirrors that say their state | 415 | +11420 -9820, 208 binary | 468.8 MiB | `17db8e8dc3` | add list (git --literal-pathspecs add --pathspec-from-file) |
| 11 | main | Xeen records: the fifth pin archive's reviews, decisions D-201-D-213, lane notes and briefs | 184 | +7346 -1331 | 9.2 MiB | `97e1240023` | git apply --cached --check ok, same tree |
| 12 | main | Hesper: the Lantern speaks, D13's balconies closed, D05 with two pyres, braziers out of doorways | 121 | +754 -440, 87 binary | 121.6 MiB | `4cdee368f6` | add list (git --literal-pathspecs add --pathspec-from-file) |
| 13 | main | Hesper project: lanes VO, DT, BZ and GX, tests/deco_clearance.py, the Lantern's voice sources | 268 | +34248 -886 | 3.6 MiB | `f265cfef21` | git apply --cached --check ok, same tree |
| 14 | main | Guides: one OpenYAMM Guide for every world, MM6-MM8 monster portraits and arrival views, Hesper's Ancient Gate | 30 | +1391 -95 | 580 KiB | `cff90f1a0d` | git apply --cached --check ok, same tree |
| 15 | main | Languages for 3.6: templates extracted from the committed tree | 4 | +3437 -3237 | 5.2 MiB | `69b844115a` | git apply --cached --check ok, same tree |
| 16 | main | assets_source: the sources for 3.6 | 0 | +0 -0 | 0 KiB | after the submodule commit | add list: `git add assets_source` after the submodule commit |

New blobs in main: 634.5 MiB over 16 commits (largest file 30.1 MiB); submodule 46.7 MiB. No file reaches 95 MiB. Final tree (before the pointer) `69b844115ac217d9edf6ec761246c88181c32489`.

## Messages

### 00 assets_source

Adds: `level_generation/projects/hesper_hive/lanes/R36/paths/00-assets_source.add.txt`. Tree `17eb9e9f98abc37ef423c6b75310e2610abc2da5` on `9d3bd6fa8a`.

```
Sources for 3.6: MM6-MM8 decoration GLBs, the ice ground layer, MM7 hkm3elw surface maps

The accepted sources of runtime files already in the main repository:
- engine/models: the 14 MM6 and MM8 decoration models re-exported on 2026-11-23 (braziers, campfire, candle,
  cauldrons, flambeaux, fountain, log fire, sconces, candlestick; their cooks were committed in 3.2) and the three
  MM7 decorations mm7_deco_7dec12, mm7_deco_7dec41 and mm7_deco_haybale2 (cooked models in 3.0's Xeen assets).
- engine/terrain_materials/ice: the packed frozen-lake layer of Xeen's X5 (D-6.3; ambientCG Ice003, CC0, recorded
  in sources.yml; the raw download stays local by the folder's .gitignore). Its cooked layers are in the main
  repository since 3.0.
- worlds/mm7/surface_materials: hkm3elw's height and mask maps and its textures.yml row (wrap ''), the sources of
  surface_materials_x4/hkm3elw_{d,n}.oytex.

Changelog: none
```

### 01 Engine fixes from Xeen's fifth pin archive: walkers round decorations and wall fixtures, water reflections by height, the HUD item under the pointer, a world's house rules; MAW's free saves and Spirit Lash

patch `level_generation/projects/hesper_hive/lanes/R36/patches/01-engine.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/01-engine.txt`. Tree after: `59df958fb7654cf37b1e7dad09e1fd0cdab1b4ab`. Shared files taken by hunk: `game/app/GameApplication.cpp`, `game/indoor/IndoorWorldRuntime.cpp`, `game/scenario/ScenarioRunner.cpp`.

```
Engine fixes from Xeen's fifth pin archive: walkers round decorations and wall fixtures, water reflections by height, the HUD item under the pointer, a world's house rules; MAW's free saves and Spirit Lash

The engine side of a player's fifth pin archive (devdocs/xeen/reviews/PLAYER_FEEDBACK_20261127.md, F78-F86, decisions
D-201-D-213). Shared gameplay code: every world gets these.
- D-208 (indoor): an actor whose slide along a wall is held by a decoration or a sprite object at the wall (a torch,
  a sconce) steps round it at its own damped speed (IndoorMovementController::roundColliderDetour); before, a Water
  Elemental or a Cleric of the Sun walked in place for 30-40 s. Scenarios on MM6 6d06, Xeen DD-12 and XD-12.
- D-209 (outdoor): walkers no longer pass through decorations or sprite objects the body started a hair inside
  (OutdoorMovementController keeps testing the sweep box and never goes deeper); the party is also stopped by a
  decoration behind another in dense stands. Scenarios on MM6 oute3 and Xeen D2.
- D-210 / F78 (water): a planar reflection capture serves water within 160 of its level, sloped water is grouped by
  level (OutdoorGameView's water geometry in steps of 32), water away from its capture fades its reflection
  (u_waterReflectionPlane, waterCaptureShare), and uncaptured water under the Enhanced sky shows the sky's gradient
  (WaterRenderer, fs_water.sc, water_surface.sh; Classic and reflections off unchanged). WaterRenderingTests.
- DD-05: right-clicking a HUD item picks the item whose picture is opaque under the pointer indoors as outdoors (the
  paperdoll's cloak lay under the armour's rect); requireOpaqueHitTest is gone (GameplayScreenController,
  GameplayHudOverlaySupport, IndoorGameView).
- F82: the keyboard's Use reads the map's current face flags outdoors, so a face an event hid no longer answers
  (OutdoorInteractionController; scenario outdoor_hidden_face_not_used).
- DD-06: indoor area spells reach monsters in rooms the party has not seen (IndoorWorldRuntime).
- D3 p12: a world may contribute house_rules rows (GameDataLoader::appendWorldHouseRuleRows, append mode in its
  declared id range; MergedHouseRuleTable::appendWorldRows skips '#' rows and finds the header wherever it is);
  MergedBaseTablesTests.
- MAW (devdocs/maw/DEVIATIONS.md 206, 207): saving is free on a map with no monster that counts for its clear, slain
  or alive (MonsterRules::saveFoodCost takes nothingToClear; Xeen's indoor towns charged food for ever); Master
  Spirit Lash reaches 1152, half again the base 768 (384 made it shorter than Expert). Scenarios
  dd25_save_free_in_town, dd06_spirit_lash_reach.
- Tests: the shop debug command lists the stock's kinds (Xeen D3's stalls); the scenario runner's press_interact
  accepts `expect: {kind: none}`; outdoor pathfinding, indoor movement recovery and actor detection tests.

Changelog:
All worlds:
- Monsters no longer get stuck between a wall and a torch or sconce, and no longer walk through trees and statues.
- Water reflects properly on rivers and at other heights; under the Enhanced sky unreflected water shows the sky.
- Right-clicking an item on the paper doll shows the item under the pointer.
- The Use key no longer opens doors or gates that have been hidden.
- Area spells indoors also hit monsters in rooms you have not entered.
MAW:
- Saving is free on maps with no monsters to clear (towns and halls).
- Master Spirit Lash reaches farther than Expert again.
```

### 02 Co-op: monsters hold their target, the quest pouch no longer doubles, MM9 guests talk and train, broken walls and hidden faces reach guests, guests' recovery and solo HUD

patch `level_generation/projects/hesper_hive/lanes/R36/patches/02-coop.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/02-coop.txt`. Tree after: `82c3afce8253329c1078d2554fa2f858ed0b5d11`. Shared files taken by hunk: `game/app/GameApplication.cpp`, `game/gameplay/GameplayScreenRuntime.cpp`.

```
Co-op: monsters hold their target, the quest pouch no longer doubles, MM9 guests talk and train, broken walls and hidden faces reach guests, guests' recovery and solo HUD

Seven reports of two MM9 co-op players (Discord, 2026-11-27), each reproduced as a two-game scenario on the kind of
map they play and fixed, then an independent review of the fixes (devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md CO-192 to
CO-222). Co-op ProtocolVersion 24.
- CO-192: a monster hurt by two players keeps the player it fights until another hits it from much nearer or holds
  it long enough (monsterTargetCandidates, actorPartyTarget, monsterBlowTakesHold, MonsterHoldBreakDistance); before,
  every blow passed the threat and it ran between them. `coop targets` lists who each monster fights.
- CO-193 and CO-215: the quest pouch no longer doubles at every join after the first (the campaign and rules are
  sent again at each join; questPouchAdditions), and a guest's game no longer runs an MM9 conversation's exit event
  itself (a talk's gift came twice).
- CO-194: in a session a guest's quest pouch is look-only (lookOnlyText, sortPouch refuses; `item sort`).
- CO-197: in MM9 a guest can talk to people without a click event of their own (every teacher) and see every page
  of a conversation (Message::DialoguePage); CO-216: the Schedule timetable is the guest's own screen and closing it
  keeps the dialogue.
- CO-201: a broken wall and every evt.SetFacetBit reach a guest (MapSection::FaceAttributes, replicaFaceAttributes),
  with the break's debris (showReplicaDestructibleBreaks); a joined guest no longer walks into a broken wall.
- CO-202, CO-203, CO-209, CO-217: a guest's solo HUD shows its blow's recovery; under MAW a guest's recovery no longer
  stands still while its game keeps changing the character (regeneration, talent timers), and the host answers each
  guest's change for that guest alone, at once.
- CO-205: 24 new co-op scenarios (MM9 indoors, people without click events, breakable walls, movers, slow lines),
  tests/scenarios/coop/run.sh runs the folder with and without COOP_LINE; AGENTS.md and tests/scenarios/README.md say
  that a players' report is reproduced first. The scenario runner's play.take, recovery_progress and new `coop check`
  fields (skill_points, actions, pouch_items). CoopNetTests, CoopRulesTests, IndoorMovingFloorRuntimeTests.
- tools/coop_local: MM9 two-party solo profiles.

Changelog:
All worlds:
- Co-op: monsters no longer switch between players with every hit; they keep fighting one player.
- Co-op: quest items no longer duplicate when a player joins again.
- Co-op: in MM9 joined players can talk to every person and train skills, and see every page of a conversation.
- Co-op: broken walls and opened passages show for joined players, who no longer bump into them.
- Co-op: joined players' recovery shows in the solo HUD, and under MAW they are no longer stun-locked in combat.
```

### 03 MAW: MM9's artifact, relic and set weapons get MAW damage and keep their own effects

patch `level_generation/projects/hesper_hive/lanes/R36/patches/03-maw-mm9.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/03-maw-mm9.txt`. Tree after: `c90ebab12a0eb70185f2360dd1a9f8c92b92e30f`.

```
MAW: MM9's artifact, relic and set weapons get MAW damage and keep their own effects

Discord, 2026-11-27: under MAW Black's Heart hit for 1 and Everstrike loosed no arrow. MAW takes a weapon's damage
only from a base or an artifact row, and MM9's artifact, relic and set weapons had neither (decided by a design
decider session, devdocs/maw/MM9_BALANCE_DESIGN.md section 7):
- the 24 artifacts and relics (10175-10199) are world artifact rows in worlds/mm9/item_bases.yml (drop 0, weapon
  base, rung 6, the item's dice, strength 1.10 or 1.15 for relics), the set weapons 10219, 10224, 10229 and 10234
  rows at rung 3.5, and the Wooden Sword a base;
- `own_effects: true` (MawArtifact::ownEffects): the item keeps MM9's own stats, resistances and skills, and its
  description keeps its "(Effects: ...)" note;
- written by tools/maw/mm9_balance.py from balance.yml (items.artifact_weapons, set_weapons, extra_bases); the tool
  fails when an MM9 weapon has no row.
Tests: MawCraftingTests "MM9's artifact, relic and set weapons have MAW damage and keep their own effects";
tests/scenarios/mm9/maw_artifact_weapons.yml.

Changelog:
MAW:
- MM9's artifact, relic and set weapons (Black's Heart, Everstrike and others) deal MAW damage and keep their effects.
```

### 04 evt.PlayVoiceLine: spoken lines with subtitles, one at a time; on-leave events know the destination

patch `level_generation/projects/hesper_hive/lanes/R36/patches/04-voice.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/04-voice.txt`. Tree after: `0f3eb104070e75bb90be57f56dbf2174a94ee7db`.

```
evt.PlayVoiceLine: spoken lines with subtitles, one at a time; on-leave events know the destination

For Hesper's Lantern (lane VO). evt.PlayVoiceLine(text, sound[, seconds[, delaySeconds[, follows]]]) and
evt.VoiceLinesStarted(): EventRuntimeState::PendingVoiceLine, played by GameplayScreenRuntime::updateVoiceLines through
game/gameplay/VoiceLineQueue: one line at a time, its clip on the voice volume (PlaybackGroup::Speech) and its subtitle
on the status bar for the clip's length (or the text's reading time); no line starts over a cinematic or an open
dialog; a delayed line is dropped when the party leaves its map; a following line starts right after the one before;
lines queued while leaving a map play on the next. On-leave events get the destination map
(evt.GetHookContext().destinationMapName), so a companion can say goodbye only when the party leaves its world.
tools/l10n.py extracts Hesper's `lantern = "..."` texts. Tests: VoiceLineQueueTests. Co-op guests hear none of it yet
(CO-222).

Changelog: none
```

### 05 MM6 MMMerge supplements: Castle Alamos asks for its password again; Silver Helm Outpost's and the Temple of the Moon's map variables

patch `level_generation/projects/hesper_hive/lanes/R36/patches/05-mm6.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/05-mm6.txt`. Tree after: `96b287b171c4e127aa92da663a62f755711d3e64`.

```
MM6 MMMerge supplements: Castle Alamos asks for its password again; Silver Helm Outpost's and the Temple of the Moon's map variables

GrayFace's map variables are OpenYAMM's minus 2, and three hand-written MMMerge supplements took MMMerge's numbers
literally (Discord, 2026-11-27: players walked through Castle Alamos' password plate without a prompt):
- cd1_mmmerge.lua: the answered password is MapVar(8) (MMMerge's MapVar6); our MapVar(6) is the fourth tree, so
  reading it switched the plate off. Scenario tests/scenarios/mm6/castle_alamos_password_plate.yml.
- 6d07_mmmerge.lua: Gharik's key chest uses MapVar(6) (MapVar(4) is the mural's count).
- 6d13_mmmerge.lua: the evil altar reads MapVar(9) (MapVar(7) is Strange tree 21's).
The unit test "mm6 remaining mmmerge delta overlays port map event fixes" checks the new numbers (CO-220).

Changelog:
MM6:
- Castle Alamos: the password plate asks for the password even after the trees are read.
- Silver Helm Outpost's key chest and the Temple of the Moon's altar keep their own state.
```

### 06 Map Studio: covered contact faces of solid blocks are not built, door leaves inside their frames, Yes/No question buttons, bridge kerb ends, buttress fronts, scatter clear of clicked decorations

patch `level_generation/projects/hesper_hive/lanes/R36/patches/06-studio.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/06-studio.txt`. Tree after: `af4ed0966dcd7772d48c172186776bcf2a4fb2d3`.

```
Map Studio: covered contact faces of solid blocks are not built, door leaves inside their frames, Yes/No question buttons, bridge kerb ends, buttress fronts, scatter clear of clicked decorations

Map Studio work of Xeen's fifth pin archive (devdocs/xeen/DECISIONS.md D-208-D-213, F83, RQ-2, RQ-3, P7). Every world's
map changes at its next build.
- D-213: faces of solid blocks covered by another block's face are not built (core/ContactFaces, dropCoveredContactFaces
  at the end of lowering; contactFaces and contactFaceArea in the build result and the audit; Coplanar's projection
  helpers shared). ContactFacesTests.
- F83: slab, hinged and folding door leaves and trapdoors end LeafInset inside their frames and holes (no plane
  clash with the jambs).
- Yes-form questions are wired as Yes/No buttons (isYesAnswer, questionCall, the audit skips them).
- RQ-2: bridge kerbs and rope bars get end faces; RQ-3: a buttress's `front`; P7: scatter keeps 48 clear of a placed
  decoration with a click event (sketch and wiring schemas).
- walls.foot_gap: a wall's foot reaches the lowest land under its whole footprint.
- README: the new rules. CoreTests, OutdoorTests.

Changelog: none
```

### 07 MM9 Training Hall: the pole room's beams push the party into the water

patch `level_generation/projects/hesper_hive/lanes/R36/patches/07-mm9-hall.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/07-mm9-hall.txt`. Tree after: `ead7d60c543a15e086615bbc24c8798655e7249d`.

```
MM9 Training Hall: the pole room's beams push the party into the water

Discord, 2026-11-27: the Training Hall's traps stopped on the player instead of pushing. The converter gave every
sliding MM9 door `bodies: hold`; the three Pushers now say `bodies: push` (mm9r_traininghall/overrides.yml, a rule's
`bodies` in mm9r_common/dungeon/movers.py). traininghall.scene.yml rebuilt by its converter, its lightmap transfer
again (traininghall.lighting). devdocs/agents/MM9_GENERATED_MAP_FILES.md: install built files by rename (hard links)
and re-transfer a lit map's lighting after a scene change. Scenario tests/scenarios/mm9/traininghall_pushers_push.yml.

Changelog:
MM9:
- Training Hall: the moving beams push you off the poles again.
```

### 08 Engine model textures: the current cooks of five keys the MM6-MM8 decorations share with Xeen's mermaid and Hesper's fire props

patch `level_generation/projects/hesper_hive/lanes/R36/patches/08-engine-tex.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/08-engine-tex.txt`. Tree after: `5badf8fcdece0b2186225ad034ba4fcf4e22f838`.

```
Engine model textures: the current cooks of five keys the MM6-MM8 decorations share with Xeen's mermaid and Hesper's fire props

A texture key depends on the source image and how a model samples it, so identical images are stored once per folder,
and a key used by models with different decisions takes the larger size and the higher-quality codec in every folder
(tools/cook_models.py: "32 shared textures had differing decisions"). Xeen's mermaid statue (D-201, made from dec94's
recipe) and Hesper's fire props share five keys with engine decorations, and the model cooks of 2026-11-27 (desktop)
and of lane HR (Android) wrote them again: mm7_deco_dec94 (22eeacdb, f71d4d41, f92796dc), mm6_deco_candle, sconce1/2
and their _free variants, chndlir0 and mm8_deco_lantern (15dc3fe2, with Hesper's crucible chimney), mm6_deco_logfire
(ad1b4baf, with Hesper's fumarole, geyser vent, crashed pod and crucible chimney). cook_models.py --verify: 3198
models and 12036 textures per profile, 0 problems.

Changelog: none
```

### 09 Xeen tools: door, face, stair, prompt, click, cliff and town-fit checks in regressions.sh; the mermaid and bronze Gorgon projects; texture classes of the doors

patch `level_generation/projects/hesper_hive/lanes/R36/patches/09-xeen-tools.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/09-xeen-tools.txt`. Tree after: `8d0fe29aa0fb3368cc8d51cd04bd2a0d626ec207`.

```
Xeen tools: door, face, stair, prompt, click, cliff and town-fit checks in regressions.sh; the mermaid and bronze Gorgon projects; texture classes of the doors

The checks and generators of Xeen's fifth pin archive (devdocs/xeen/ORCHESTRATOR_SESSION4.md):
- tools/xeen/regressions.sh runs the round's scenarios and new gates: heaps.py --check, check_empty_prompts,
  check_door_leaves, check_faces --indoor with per-map counts, check_deco_facing, check_pale_floors, check_stairs,
  deco_figures, door_check's new rules, town_fit_check (on_snow, in_building, ramp, trench, foot_gap,
  buttress_step), check_cliff_feet, check_click_clear, check_wiring_rules yes/no, empty_zones with anchors, exits.
- tools/xeen generators: gen_towns.py and towns.py (D-203: one single kit door on house-scale kit buildings),
  wall_check.py, texture_classes_overrides.yml; assets_dev/engine/models/texture_classes.yml classes the door
  textures (hclgdr, hcsmdr, tavsmdr, t07a03a, t07c03b, t09a03c, t30a03b1/2 as doors, a2c and c1d1 door tiles).
- level_generation/projects/xeen: the maps' generators and sketches of the rebuilt maps, common/heaps.py;
  creatures/xeen_tiers_claude: the bronze Gorgon minotaur tier (D-202); decorations/xeen_mermaid_claude: the free
  mermaid statue (D-201).

Changelog: none
```

### 10 Xeen: a player's fifth pin archive (F78-F86): every outdoor map and 59 dungeons rebuilt, single doors on town houses, the mermaid statue, bronze Gorgons, mirrors that say their state

add list `level_generation/projects/hesper_hive/lanes/R36/paths/10-xeen-world.add.txt`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/10-xeen-world.txt`. Tree after: `17db8e8dc35ffabbf8a6f7bf39563bb0104965d7`.

```
Xeen: a player's fifth pin archive (F78-F86): every outdoor map and 59 dungeons rebuilt, single doors on town houses, the mermaid statue, bronze Gorgons, mirrors that say their state

A player's fifth pin archive (62 pins on the Darkside, devdocs/xeen/reviews/PLAYER_FEEDBACK_20261127.md): 59 resolved,
DD-09 p1/p3/p4 answered (decisions D-201-D-213).
- Maps rebuilt, installed and re-baked on the new Map Studio: every outdoor map (D1-D6, X1-X5, X7; D7 and P2-P4
  open-air) and 59 dungeons (DD-02-DD-26, FD-01-FD-04, P1, XD-01-XD-16, XD-18-XD-27): door leaves inside their frames,
  Yes/No buttons, covered faces gone, 18 stair findings 0, ceilings and two-room planes lowered.
- D-203: one single door on every house-scale kit-town building (town halls keep their pair), Sandcaster's east gate
  wings swapped, D1 Kalindra's gate portcullis 384 x 448.
- D-201: a free mermaid statue (xeen_deco_statue_mermaid, row 4070) on D4; D-202: xeen_m484, the bronze Gorgon
  minotaur tier (Minotaur A/B/C rebound); D-204-D-206 dungeon fixes; DD-26's sconces raised.
- D-207: Sandcaster's mirror says each state (asleep with Ellinger's hint, awake and alone, travel).
- D3 p12: the stalls sell what their names say (world.yml house_rules, data_tables/house_rules.txt).
- MAW: Leafpoint lets MAW's Shaman and Sekhem count for the Light path (Xeen.PromotionQualifiers;
  devdocs/maw/XEEN_SUPPORT.md; scenario maw_shaman_leafpoint).
- NPC texts, quest hooks and the Lua of D3, D5-D7, DD-01, DD-09, DD-19 and others; terrain weights of D1-D4 and D6;
  MAW's pack reserve of DD-21. Android cooks of the two new models' textures.
- Scenarios: d2_great_tree_roots_walk, d3_stalls_sell_their_names, d5_d6_pin_clicks, darlene_sells_water_walk,
  mirror_states; the main playthrough's segment 19 and q-c23 follow the new wording.

Changelog:
Xeen:
- Fixes from a player's fifth pin archive: Darkside doors, stairs, walls, ceilings and props in every dungeon and town.
- Town houses have one door; Sandcaster's mirror tells you what it needs; its stalls sell what their names say.
- A mermaid statue and bronze Gorgons.
MAW:
- Xeen: a Shaman or Sekhem can take Leafpoint's Light path.
```

### 11 Xeen records: the fifth pin archive's reviews, decisions D-201-D-213, lane notes and briefs

patch `level_generation/projects/hesper_hive/lanes/R36/patches/11-xeen-docs.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/11-xeen-docs.txt`. Tree after: `97e1240023790e37856b1891124de79b4d4066c4`.

```
Xeen records: the fifth pin archive's reviews, decisions D-201-D-213, lane notes and briefs

devdocs/xeen: STATUS.md, DECISIONS.md (D-201-D-213), ORCHESTRATOR_SESSION4.md (the round), the player feedback and
decider briefs and decisions in reviews/ (D201_D207, D203 with its panel, D208, D209_D210, D211_D212, D213), lanes
A1, A5-A8 and S, formats TEXTURE_FIT and TOWNS_FORMAT, and every rebuilt map's brief (L3 sketches and wiring, L4
playtests and review notes).

Changelog: none
```

### 12 Hesper: the Lantern speaks, D13's balconies closed, D05 with two pyres, braziers out of doorways

add list `level_generation/projects/hesper_hive/lanes/R36/paths/12-hesper-world.add.txt`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/12-hesper-world.txt`. Tree after: `4cdee368f6b3fbe6796886e8f6eecb018cfef513`.

```
Hesper: the Lantern speaks, D13's balconies closed, D05 with two pyres, braziers out of doorways

The world package after the Hesper follow-up lanes of 2026-11-28 (level_generation/projects/hesper_hive, DECISIONS
H-112 and H-113, lanes/MAP_OWNERS.md):
- VO: the Lantern's 65 voiced lines (22 clips remade with the ring modulation, 43 new: 60400-60455 in sounds.txt):
  the first landing, each dungeon's first entry after its arrival text, Vharakesh, leaving Hesper and coming back,
  every Directive and boss with a clip, Hornholt's muster and radar, the creep beacon, the relay and the Archive's
  lectern, through evt.PlayVoiceLine (hesper_common.lua, hesper_data.lua, the maps' Lua). The 13 boss-death map
  texts and Ward II/III's texts are spoken instead; implant names follow as their own line.
- DT (H-113): D13's eight balconies have an unseen wall across their openings; the party enters the Reactor Heart
  only through the throne irises. DT (H-112): D05's Pyre Gate opens with two pyres, Wrath and Pride; Hunger and
  Greed stay as optional chapels whose pyres already burn.
- BZ: 83 fire bowls, hot scoria and founts moved out of doorways, stair ends, chests and narrow corridors in D01, D02,
  D04, D05, D07-D09 and D11-D14 (6 kept by decision).
- Maps rebuilt from current sources and re-baked (stale_bakes 0); npc_greet.txt, web_of_worlds.yml.

Changelog:
Hesper:
- The Lantern speaks: about sixty voiced lines on your way through Hesper.
- Hive-Ship: you can no longer jump from the balconies into the Reactor Heart.
- Hall of Sins: two pyres open the Pyre Gate instead of four.
- Braziers and fire bowls no longer block doorways, stairs, chests and corridors.
```

### 13 Hesper project: lanes VO, DT, BZ and GX, tests/deco_clearance.py, the Lantern's voice sources

patch `level_generation/projects/hesper_hive/lanes/R36/patches/13-hesper-project.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/13-hesper-project.txt`. Tree after: `f265cfef21967f229662d73f3ac2b3027ceff875`.

```
Hesper project: lanes VO, DT, BZ and GX, tests/deco_clearance.py, the Lantern's voice sources

The Hesper project's sources of the follow-up lanes (level_generation/projects/hesper_hive):
- the map generators (gen.py, wings.py, objects.yml, wiring.yml of D01-D14 and Kreegfall), the world's Lua, tables
  and build_world.py, DECISIONS H-112 and H-113, MAP_OWNERS.md, SPENDING.md (VO's 195 takes);
- lanes/VO (the script, its drafts and votes, the inventory and tools) and level_generation/sounds/hh_vo (jobs,
  picks and the ledger; hh_slice1's and hh_map2's Lantern jobs retired);
- lanes/BZ (audit, before/after records, checks) and tests/deco_clearance.py, run by lanes/ES/hesper_suite.sh;
- tests/dt_d13_balconies.yml and tests/vo_lantern_lines.yml; the campaign routes and the slice route follow the new
  maps; lanes/HR/commits/RELEASE_READY.md (how the Hesper release was committed);
- level_generation/.gitignore: lane HR's re-include lines kept and update_gitignore.py's list refreshed (two BZ
  records over 256 KB).

Changelog: none
```

### 14 Guides: one OpenYAMM Guide for every world, MM6-MM8 monster portraits and arrival views, Hesper's Ancient Gate

patch `level_generation/projects/hesper_hive/lanes/R36/patches/14-guides.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/14-guides.txt`. Tree after: `cff90f1a0d416820f869f453b81ad80705fbdf63`.

```
Guides: one OpenYAMM Guide for every world, MM6-MM8 monster portraits and arrival views, Hesper's Ancient Gate

- tools/oy_guide: the OpenYAMM Guide, one site with a book per game (MM6, MM7, MM8, MM9, Xeen, Hesper) and MAW, at
  https://jasicek.net/openyamm/guide/ (build.py, deploy.sh, PLAN.md, web/). The MM9, Xeen and MAW guides' old
  addresses redirect there; their deploy.sh publish the whole guide.
- tools/mm678_site: capture_monsters.py (bestiary portraits in each continent's Arena pit) and capture_shots.py (map
  arrival views), site_config.yml's exclusions.
- tools/hesper_site: capture_shots.py shoots the Ancient Gate behind Kreegfall's arrival; the pages, FAQ and story
  quote the Lantern's spoken lines and D05's two pyres; tools/xeen_site: the story follows the fifth archive's
  wording.

Changelog: none
```

### 15 Languages for 3.6: templates extracted from the committed tree

patch `level_generation/projects/hesper_hive/lanes/R36/patches/15-languages.patch`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/15-languages.txt`. Tree after: `69b844115ac217d9edf6ec761246c88181c32489`.

```
Languages for 3.6: templates extracted from the committed tree

tools/l10n.py extract on the final tree of this release: engine.pot, hesper.pot (the Lantern's lines), mm6.pot (the
MMMerge supplements) and xeen.pot (the fifth archive's texts). The language packs are not updated here.

Changelog: none
```

### 16 assets_source: the sources for 3.6

add list `level_generation/projects/hesper_hive/lanes/R36/paths/16-pointer.add.txt`; path notes `level_generation/projects/hesper_hive/lanes/R36/paths/16-pointer.txt`. Tree after: `after the submodule commit`.

```
assets_source: the sources for 3.6

The submodule commit "Sources for 3.6: MM6-MM8 decoration GLBs, the ice ground layer, MM7 hkm3elw surface maps".

Changelog: none
```

## Left out of every commit

- lane HR's generated path lists and split.json (HR committed only its MANIFEST, ATTRIBUTION, CHECKS and tools) (43): `level_generation/projects/hesper_hive/lanes/HR/commits/paths/00-assets_source.txt`, `level_generation/projects/hesper_hive/lanes/HR/commits/paths/01-mg-maw.add.txt`, `level_generation/projects/hesper_hive/lanes/HR/commits/paths/01-mg-maw.txt`, ... 40 more
- root scratch file (log, notes, posts, pid, image, settings copy, lock) (27): `.creature_3d_write.lock`, `.openyamm-editor.ini`, `MMERGE_QUEST_COMPLETION_INVENTORY.pdf`, ... 24 more
- lock / pid file (2): `assets_dev/worlds/xeen/.build_world.lock`, `devdocs/xeen/queue1.pid`
- this lane's own records (written after the trees) (2): `level_generation/projects/hesper_hive/lanes/R36/tools/hunks.py`, `level_generation/projects/hesper_hive/lanes/R36/tools/match_tags.py`
- the user's local settings (1): `settings.ini`
- root CLAUDE.md: never tracked in any commit of the history (local Claude instructions) (1): `CLAUDE.md`
- build.py's package list (H-111: never committed) (1): `assets_dev/worlds/hesper/.package_files`
- a lane's run helper with hard-coded output/ paths (scratch) (1): `devdocs/xeen/run.sh`
- test_emissive_transfer.py: no lane names it (the orchestrator: leave out) (1): `level_generation/creatures/lod_repair_claude/scripts/test_emissive_transfer.py`
- local archive of the reverse-engineering folder (1): `re_mm8/re_mm8.zip`
- Not listed by git status at all (their folders were left out before the listing): `.claude/`, `assets_hd/`, `build-hesper/`, `build-mx/`, `build-release35/`, `certificates/`, `codex/`, `design/` (with `design/kreegan_world`, 6.4 GB), `review/`, `showcase/`, `third_party/{DLSS5VKLayer,dlss,rizin,rz-ghidra}/`, `tmp/`, `level_generation/projects/hesper/` (the old Starport Reach project); and everything `.gitignore` or `level_generation/.gitignore` keeps out (git ls-files -o --exclude-standard).

## Ask (not in any commit)

- `tools/net_spike/` (19 files): the co-op transport spike of 2026-11-19, never committed through 3.3-3.5; tracked docs link to tools/net_spike/README.md.
