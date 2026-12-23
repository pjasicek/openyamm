# The Summoner: hand-off for bug fixing (2026-12-11)

Start here when a Summoner bug turns up: pets, the Summoning school, the solo Command path, the pet HUD, co-op with
pets or the Summoner's numbers. This page says where each part lives, how to reproduce and test a bug, what is still
open and who owns what. The full history (every phase, each decision with its reason) is
[SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md); the design is [CLASSES.md](../../hotn/CLASSES.md),
"The Summoner".

## State

**2026-12-15.** The current pet numbers, Expert pair and protection rules are in
[CLASSES.md](../../hotn/CLASSES.md). Check `summoningOrderDue` for pet health and effect conditions, and
`actorInspectReveal` for automatic identification. `orders_care` exercises the rotation and refused recast.
`new_sorpigal` puts a level-five Expert and the mixed pair against a group of four. `training` checks both
promotions and living pet upgrades.

As of 2026-12-11 everything below is built, tested and **uncommitted**:

- the class line;
- the school's eleven spells;
- pets with the global orders, flying and water rules;
- the pet HUD for party, solo, touch and gamepad;
- the solo Command path and the tabbed Talents page;
- the spellbook's left tab column and the Summoning page art;
- the sounds and summon effects;
- the MAW and Standard tuning (calibration v2);
- the targeting and co-op audits;
- "of Arcane Magic" and "of Summoning" enchants.

Last full results:

| Suite | Result |
|---|---|
| Unit | 3599/3599 |
| `summoner/` | 43/43 on 2026-12-12 (with the advanced classes' `orders_swarm_cooldown`; the Aggressive stance); `net_summoner_*` 10/10 with and without `COOP_LINE`; Summoner unit files 104/104 |
| `coop/` | 115/115, with and without `COOP_LINE="40 10 0"` |
| `rulesets/` | 81/83 (two failures outside the Summoner: `maw_solo_multishot_carnage_no_flinch` is known; `maw_solo_chaining_arrows` belongs to other projectile work) |
| `turn_based/` | 14/14 |

## Read first

1. [CLASSES.md](../../hotn/CLASSES.md), "The Summoner", for the rules a bug breaks:
   - "How the pet behaves": orders, the threat rule, spots, the leash, Attack, Recall, flying and water;
   - "Monsters and pets": target choice, taunt, Bulwark, towns, friendly fire, kills;
   - "What the pet scales from";
   - the Command talents.
2. The decisions table in [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md) and the Progress entry for the
   area you touch. Each entry names its files, its tests and the cases it decided.
3. `AGENTS.md`: builds, heavy jobs, game runs, the co-op rules.

## Fixed facts (never renumber)

| What | Value |
|---|---|
| Class kind | 21 |
| Classes | 65 Summoner, 66 Conjurer, 67 Archsummoner; promotions follow the Sorcerer line (`promotion_lines {21: 14}`) |
| Skill | 50 Summoning |
| Spells | 144-154: Summon Beast, Ward Ally, Mend Ally, Summon Fiend, Empower Ally, Swap, Spirit Link, Bulwark, Sacrifice Ally, Conjure Swarm, Greater Summoning. Ids from 155 belong to the advanced classes. |
| Special enchants | "of Arcane Magic" and "of Summoning": Standard 74 and 75, MAW 81 and 82. The next free id is 76 in Standard and 83 in MAW. |
| Monster rows | 949 (the Beast's Expert), 952, 955, 957 (the Fiend's); descriptors `Summoner Bear`, `Summoner Imp`, `Summoner Pit Fiend`, `Summoner Archdevil`. Rise of Baa reserves 656-913. |
| Save version | The Summoner holds none. The advanced classes hold 218-221: ask that session before taking one. |
| Co-op `ProtocolVersion` | 30 (2026-12-12: the Aggressive stance, CO-240). The pet messages (`WorldLooks`, `BondGains`, `CommandTalents`, the vitals tail) are skipped by older games. |
| Pet modes and orders | `PetMode` Defend 0, Stay 1, Follow 2, Aggressive 3; `PetCommand` Attack 0, Defend 1, Stay 2, Follow 3, Recall 4, Aggressive 5. Saved and sent as these numbers. |

Every game has the Summoner: there is no layer toggle since 2026-12-11. `GameDataLoader` loads every layer in
`rulesetLayers()`.

## Where things live

| Area | Files |
|---|---|
| Layer data (class, skills, spells, texts) | `assets_dev/engine/layers/summoner/`: `layer.yml`, `*.append.txt`, `class_skills.columns.txt`, `spells.append.txt`, `english/`, and `rulesets/maw/` (MAW's class numbers, starting skills, spells) |
| Pet bodies | The Beast's pool rows are installed MM6-MM8 monsters (85, 280, 80; champion 81) and the layer's Bear (949). The Fiend's are the layer's own. The layer's rows: `monster_data.append.txt`, `monster_descriptors.append.txt` (949 Bear, 952 Imp, 955 Pit Fiend, 957 Archdevil, each with the numbers of the stand-in it replaced: 87, 499, 220, 222) and `actors.yml` (`rob_bear`, made for this tier, and Rise of Baa's `rob_imp`, `rob_devil`, `rob_archdevil`; read by `GameDataLoader::ensureActorModelManifest` beside the worlds' manifests). Check a binding with `--headless-validate-actor-models --all-worlds` (0 refused). Faces: `pets.yml` `hud_faces`, art from `level_generation/ui/summoner_hud_20261210/native/install_art.py`, then `tools/cook_ui_textures.py` and `--profile android` |
| Pet numbers and behaviour distances | `assets_dev/engine/layers/summoner/pets.yml`: one table for both rulesets. It holds the distances, mastery steps, `mastery_resistance`, kinds and pools, the champion, and per-ruleset rows (`damage_scale`, `level_scale`, `kind_damage_share`, `extra_summoner_share`, the MAW reserve). Check the effect of a change in the simulation (below). |
| Inherited buffs | `SpellRules::petBuffs` and `MawSpellRules::petBuffs` read the owner's buffs and auras. `petBodyNumbers` adds damage, armour and typed resistances to the live body. `summonerPetHitDamage` applies Shield before Ward. Regeneration updates with the pet's stats. |
| Pet record (saved with the party) | `game/party/SummonedPetTypes.h`, `SummonerPets.{h,cpp}`: the record, the numbers (`computePetNumbers`), the cap (`summonerPetCap`) and the stacking share (`partySummonerCount`) |
| Pet behaviour (pure rules) | `game/gameplay/SummonerPetRules.{h,cpp}`: threat, spots, leash, the Attack/Defend/Stay/Follow choice, `petTargetRank` (Bulwark, then taunt, then nearest), flying rules |
| Pet bodies in the world | `game/gameplay/SummonerPetRuntime.{h,cpp}`: spawn, despawn, map change, catch-up, Recall, HP write-back, `canSummonPet`, MAW reserve, co-op body links |
| Monsters choosing pets | `game/gameplay/GameplayActorService` (`resolvePetTargetPolicy`), `game/indoor/IndoorWorldRuntime.cpp` (`collectIndoorActorAiFacts`, the combat line to an actor target), `game/outdoor/OutdoorWorldRuntime.cpp` (hostility, `killedByParty`), `ActorTargetFacts::partyLineOfSight` |
| Friendly fire on pets | `CombatRules::harmsPets` (Standard never; MAW follows its friendly-fire option), `friendlyToProjectileSource` |
| Spells | Rules in `game/rules/SummoningSpellRules.{h,cpp}`; casts in `game/gameplay/SummoningSpellCasts.{h,cpp}`; effects in `game/gameplay/SummonerPetLooks.{h,cpp}` (circles, ward, burst looks; `showPetLooks`) |
| Solo Command path | `assets_dev/engine/data_tables/talents.yml` (nine `command` talents), `game/rules/SoloTalents.*`, `game/rules/maw/MawSoloTalents.*`, `game/party/SoloTalentState.h`, page `game/ui/GameplaySoloTalentsPage.cpp`, icons `assets_dev/engine/icons_x2/talent_*.png` |
| Pet HUD | `game/ui/GameplayPetHud.{h,cpp}` (party badges, the G4 compartment: compass, grid or hidden; the solo frame; touch; gamepad), `game/ui/PetHudLayout.h` (geometry), `game/ui/TouchHudLayout.h` (touch form; desktop with `OPENYAMM_TOUCH_LAYOUT=1`), art `assets_dev/engine/icons_x2/obsidian_pet_*.oytex`. Setting `pet_bar_style` in `settings_catalog.yml` (Interface, Party). Read [HUD rendering](../../HUD_RENDERING.md) first. |
| Pet bar over the body, minimap dot | Every living actor with a `petKind` (any party's pets, a co-op guest's replica too: the mark travels in the actor record) gets an orange health bar (`EnemyHealthBarRenderer::Draw::pet`, `GameplayUiSkin::petHealthMeterTexture`) in every `enemy_health_bar_mode` but off, within the bars' reach and outside the enemies' eight (`petHealthBarShown`, `CombatActorHealthBarPolicy.h`); its HP numbers need no Identify Monster. The minimap shows an orange `PetActor` dot for it with or without Wizard Eye (both worlds' `collectGameplayMinimapMarkers`, `GameplayUiRenderer`). Scenario check: `summoned_pets: {minimap_dots: N}`. Wisps and reanimated allies keep their green dot and no bar. |
| Spellbook | `assets_dev/engine/ui/gameplay/spellbook.yml` (Arcane and Summoning tabs in the left column), `game/ui/SpellbookUiLayout.*`, Summoning page art in `level_generation/ui/summoning_school_20261211/`. A spell's popup shows the caster's own numbers in the damage line's place (`summoningSpellPreview` in `game/gameplay/SummoningSpellCasts.cpp`: the creature's HP, blow, armour and resistance bonus, the ward, the heal, ...); the mastery lines are the layer's `spells.append.txt` and `english/spells.append.txt` (edit both) |
| Keys | Actions `pet_attack` (`,`), `pet_defend` (`.`), `pet_stay` (`;`), `pet_follow` (`'`), `pet_recall` (`[`), `pet_move` (Shift + right-click), `pet_aggressive` (no key); solo bar slots of kind `PetCommand` |
| Move To | `GameInputSystem::applyPetMoveShortcut` consumes Shift + right-click during play. `movePetsTo` validates the ground and sets a temporary destination without changing stance or Stay anchors. The marker lasts 1.5 s. `checkPetInterception` ends travel on arrival, melee contact or lack of progress. `selectIndoorActiveActors` checks for visible pets on the monster's regular sight tick. `PetThreatTrace::pursuedPetId` keeps a pursuer on that pet briefly around corners (`summoner/pull_indoor.yml`). Guests send `ReplicaWorldCalls::petMove` (CO-246). |
| The Defend/Aggressive stance (2026-12-12) | One button, two stances: the Defend button, `pet_defend`, a solo bar slot and the ring's entry toggle Defend and Aggressive (from Stay or Follow: Defend) through `resolvePetCommand` in `SummonerPetRuntime`, resolved where the order is given (a guest sends the order its game applied). `pet_aggressive` sets Aggressive. The pad's mode cycle treats Aggressive as Defend (next: Stay). The HUD (`GameplayPetHud`: `aggressiveStance`, `orderName`, `orderGlyph`) shows the stance's name, picture (`obsidian_pet_glyph_aggressive`, `level_generation/ui/summoner_hud_20261210` README "third round") and light (ember red `0xc4553a`, Defend's blue otherwise) on the Defend button, the touch Pet button, the ring and a bar slot. Rules: `choosePetTarget` (Aggressive takes what has the party as its target or attacks a pet, within `aggressive_engage_radius`, unseen too), `applySummonerPets` (a Fiend walks into `fiend_range` with a clear shot; a pet walks to a target it chose but does not hold yet) |
| Co-op | `game/coop/` (`ReplicaWorldCalls::petOrder`, `commandTalents`, the `WorldLooks` and `BondGains` messages, the `CharacterVitals` pet tail), `OutdoorWorldRuntime::teleportPartyFlying`. The host runs every pet, including a guest's. |
| Sounds and effects | The Bear's monster sounds are 47118-47121 (`bear_*`); the other pets keep their stand-ins' rows' sounds. `assets_dev/engine/audio/summoner/`, `assets_dev/engine/effects/authored/sprites/summoning_*.yml`; sources in `level_generation/sounds/summoner_20261211/`, `level_generation/ui/summoner_presentation_20261211/` |
| School enchants | `special_item_enchants.txt` rows 74 and 75, `rulesets/maw/content/special_item_enchants_schools_patch.txt`, `game/items/ItemEnchantTables.*`, `ItemEnchantRuntime.cpp` (`addHalfLearnedSkillBonus`), MAW `applyMawSpecial` |
| Simulation | `docs/maw/solo_sim/`: README "The Summoner calibration" and "The power unit", `SUMMONER_RESULTS.md`, `scripts/summoner*.py`, `validation/*summoner*` |

## From symptom to code

| Symptom | Look first |
|---|---|
| A pet stands in the view, wanders, won't follow, gets stuck | `SummonerPetRules` spots (`guard_*`, `view_clear_angle`, `follow_distance`), then `SummonerPetRuntime` catch-up (`stuck_seconds`, `teleport_distance`). Check `IndoorWorldRuntime::placePetBodyNear` and `summoner/bear_corridor` for tight rooms. |
| A pet fights something it shouldn't, or doesn't fight a threat | The threat rule in `SummonerPetRules` (`engage_radius`, `guard_radius`, `threat_memory_seconds`, `melee_reach`; Defend's are 1536 indoors and outdoors since 2026-12-12); a peaceful target: `resolvePetTargetPolicy` |
| In Aggressive a pet runs too far, ignores a monster that targets the party, or a Fiend stands out of range | `aggressive_engage_radius` (5120), `aggressive_leash` (5632) in `pets.yml`; the Aggressive branch of `choosePetTarget` and `applySummonerPets`; the world gives a pet only a target it has a line to (both worlds' pet target filter); scenarios `aggressive_outdoor`, `aggressive_indoor` |
| A monster ignores or wrongly picks a pet; it attacks through a wall | `petTargetRank`; the indoor combat line in `IndoorWorldRuntime`; outdoor hostility in `OutdoorWorldRuntime`; `partyLineOfSight` |
| The party is hurt by a blow meant for a pet that has died | `attackImpactVictim` in `GameplayActorAiSystem` (a blow strikes the one it was swung at); scenarios `slain_pet_swing_*` |
| Attack is refused or runs off too far | `applyPetCommand`, `leash`, `petsReachActor` |
| A walking pet is wrong while the party flies or swims | `SummonerPetRules` flying rules (`melee_reach_height`), `SummonerPetRuntime` catch-up; scenarios `flying_*` |
| A pet is too strong or weak, or HP and damage look wrong | `computePetNumbers` and `pets.yml`. Any change goes through the simulation, and the scenarios that pin numbers change with it (below). |
| The party appears to hurt a pet | `CombatRules::harmsPets` for HP, `GameplayCombatController::handlePartyAttackPresentation` for melee status messages. Check `summoner/bear_corridor` and `aggro_friendly_fire*`. |
| A pet's kill gives no experience, bounty or MAW map progress | `killedByParty` (outdoors), `markPetKill` (indoors), `rewardRulesetMapProgress` |
| A Summoning spell does the wrong thing | `SummoningSpellRules` (numbers by mastery), `SummoningSpellCasts` (target, cost, cooldown); battle orders skipping a spell on cooldown: `GameplayActionController` and `PartySpellSystem` (the advanced classes' phase 3) |
| HUD: wrong badge, button or tooltip, or it overlaps | `GameplayPetHud`, `PetHudLayout.h` (unit-tested in `PetHudLayoutTests`); touch: `TouchHudLayout.h` |
| Co-op: a guest's pet or HUD is wrong | `game/coop/` first; also the co-op open items |
| Save or load loses pets | The party record (`SummonerPets`), respawn in `SummonerPetRuntime`. A save change needs a version number, so ask the advanced classes session. |
| A promotion quest skips the Summoner | The promotion hook (`promotion_lines`, `EventRuntime`'s class-setting path, `PlayerClassMatches`) |

## Reproduce and test

### Building and running

- **Build:**
  `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake --build build --target openyamm openyamm_unit_tests -j16`.
  Another session builds the same tree. A SIGSEGV in a destructor right after a build means stale objects from a
  half-edited header: touch that struct's header and rebuild.
- **Run scenarios from a private copy of the binary,** because other sessions relink `build/game/openyamm`. Copy it,
  then run it with its own `--user-data` folder. Ready scripts:
  - `build/tmp_summoner_coop/run_suite.sh <binary> <out> 'summoner/*'`: a suite, four runs at a time;
  - `build/tmp_summoner_coop/rerun_scenario.sh summoner/<name>.yml <runs>`: one scenario N times, for flakes.
- **Unit tests:** `./build/tests/openyamm_unit_tests --source-file='*Summon*,*PetHud*,*SchoolEnchant*'`. The files
  are `tests/Summoner{Layer,Pet,Spell,Command,Flying,PetLooks}Tests.cpp`, `PetHudLayoutTests.cpp`,
  `SchoolEnchantTests.cpp` and `SoloTalentTests.cpp`.
- **Scenarios:**
  - `tests/scenarios/summoner/`: `pets_*`, `spells_*`, `command_*`, `flying_*`, `aggro_*`, `aggressive_*`,
    `maw_*`, `standard_*`, `pet_hud_orders*`, `every_game`, `orders_swarm_cooldown`, `orders_care`, `new_sorpigal`;
  - `tests/scenarios/coop/net_summoner_*.yml` (10). Run `tests/scenarios/coop/run.sh` with and without
    `COOP_LINE="40 10 0"`;
  - `tests/scenarios/arcane/*school_enchant*`.

### Writing a scenario

- **Asserts and steps:** `tests/scenarios/README.md` (around line 262) documents them:
  - `assert: {summoned_pets: {...}}`, with `report: true` to print every pet's mode, HP, ward, target and position;
  - `pet_looks`;
  - `press_action: {action: pet_attack|pet_defend|pet_stay|pet_follow|pet_recall|pet_aggressive}` (`pet_defend`
    toggles Defend and Aggressive as the key does; `summoned_pets: {mode: aggressive}`);
  - `pet_hud_click`;
  - `damage_actor` with `by: monster`, to hurt a pet without the party.
- **Console commands:**
  - `actor pets move <x> <y> <z>` gives Move To a point in a headless game;
  - `actor pets <index|last>` sends the pets at an actor, as `pet_attack` does; a headless game has no crosshair;
  - `actor immobile <index> on`;
  - `coop damage <player> <amount>` deals a fixed blow to every member of that player's party, with no hit roll;
  - `coop petattack <player> <actor>` sends a guest's pets from the host.
- **Hits that must land:** use `coop damage`, not a monster missile. Standard rolls monster missiles to hit, and
  `spells_standard_solo` missed one run in three until it switched.
- **Mana:** the user's `settings.ini` has `unlimited_mana=true` under `[debug]`. Set spell points in a scenario
  (`set_member_points`); four Arcane scenarios fail on that setting alone.
- **Light from the visible game:** `./tools/run_game.sh --isolated <name>`, a Summoner party, the keys above, Settings
  → Interface → Pet orders. Shots for the user go with `render hud off` unless the HUD is the point.

### Scenarios that pin exact numbers

These must change whenever `pets.yml` or `SummoningSpellRules` numbers change:

- `maw_school_enchant` and `standard_school_enchant` (the Beast's HP with and without the ring);
- `command_path`;
- `spells_maw_solo` and `spells_maw_party` (Mend's heal against the blow);
- `maw_two_summoners`;
- the unit cases in `SummonerPetTests.cpp`.

### Changing numbers

Edit `pets.yml` (or the spell rules), then rerun the Summoner calibration (`docs/maw/solo_sim/README.md`, "The
Summoner calibration": `summoner_builds.py`, `gen_pool.py` with `SUMMONER=1`, `summonerfight.py`, then
`summoner_tables.py`) against the targets in [FOLLOWUP_CALIBRATION_V2.md](FOLLOWUP_CALIBRATION_V2.md):

- MAW solo inside the class spread;
- a Fiend Summoner never both faster and safer than the member it replaces;
- stacked Summoners at most about 15 % faster;
- Standard inside its spread at 10, 30 and 60.

Then update `SUMMONER_RESULTS.md` and the results page (https://claude.ai/artifact/SJysKXQxU7R77dgn33Ex3P).

## Known open points

| Item | Where |
|---|---|
| MM9 monsters that hold a target are offered only that one, so taunt and Bulwark do not reach them | MM9 actor scripting and AI; targeting audit entry |
| A guest's bond meter drained while its pets fought away from it (fixed; watch for it again) | CO-235, [MULTIPLAYER_OPEN_ITEMS.md](../MULTIPLAYER_OPEN_ITEMS.md) |
| A guest's Feeding Frenzy effect shows only in its own game | CO-236 |
| Two guest Summoners at once are untested (the host and one guest are tested) | CO-237 |
| "Your pets fight only enemies" shows only in the guest's own game when the host refuses its Attack (the order path has no reply) | CO-238 |
| MAW at level 10 on Doom to Madness is soft: 32 s per monster against the slowest class's 25 s. Accepted, because raising it made parties twice as strong. | `SUMMONER_RESULTS.md` |
| The simulation wears no school rings, so "of Summoning" is not in the tuned numbers | `SUMMONER_RESULTS.md` |
| The 2026-12-12 early curve predates the 2026-12-15 balance pass. See the latest measurements in `SUMMONER_RESULTS.md`. | `pets.yml`, `computePetNumbers` |
| Bulwark and Sacrifice Ally are not cast in the simulation, so Iron Hide and Bloodied Pact count for nothing there | `SUMMONER_RESULTS.md` |
| `pets_standard_party` and `pets_standard_solo` failed once each under heavy load, then passed (9/9 and 6/6); `flying_attack` once on 2026-12-11 (the Griffin had not yet killed the Bat), then 3/3 | Rerun with `rerun_scenario.sh` before chasing them. A likely cause (the advanced classes session, 2026-12-11): the outdoor world's session seed (`m_sessionChestSeed`) comes from the clock and ignores the scenario runner's fixed seed, so actor ids and AI rolls vary run to run (`mm6/goblins_mixed_close_in` flakes in HEAD for that reason) |

## Ownership and coordination

- **The advanced classes session** (Barbarian, Jarl, Marksman; plan
  [ADVANCED_CLASSES_IMPLEMENTATION.md](../ADVANCED_CLASSES_IMPLEMENTATION.md)):
  - it owns the class registry, spell rows from 155, save versions 218-221, battle-order cooldown skipping, and the
    knockback and ledge guard in `pushActor` and `applyOutdoorActorPhysicsStep`;
  - it shares `Party`, `PartySpellSystem`, `GameplayActionController`, `SpellbookUiLayout`, `GameDataLoader` and the
    special enchant table: re-read a shared file right before editing it, keep the edit small, and tell that session;
  - the Summoner relies on one thing in its ledge guard: it limits knockback only, never a pet's own walk, because
    walking pets must step down ledges after the party.
- **Co-op:** check and update [MULTIPLAYER_OPEN_ITEMS.md](../MULTIPLAYER_OPEN_ITEMS.md); reproduce a players' report
  as a two-game scenario first; do not change `ProtocolVersion` without a reason recorded there.
- **New player-visible text:** goes through `Engine::tr()`, then `tools/l10n.py` (drafts in every language).
- **Generated event Lua is never edited.** The promotion hook sits in the engine for that reason.

## After a fix

1. Add a test that fails before the fix: a unit case for pure rules, a scenario for world, HUD or co-op behaviour.
2. Rerun:
   - the unit suite;
   - `summoner/`;
   - `coop/` with and without the line, when co-op or the pet record is touched;
   - `rulesets/` and `turn_based/`, when combat or targeting is touched;
   - the calibration, when numbers change.
3. Add a dated line under the area's Progress entry in
   [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md), with the cause, the fix and the test. Also update
   CLASSES.md if a rule changed, and this page's open points.
