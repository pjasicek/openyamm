# The Summoner: implementation plan and progress

The Summoner class, the Summoning school, its pets, the solo Command path and the pet HUD, built end to end (user,
2026-12-10: "implement the summoner class and summoner spellbook, talents and the overall archetype end to end ...
command buttons ... hud mockups for the party hud with summoners and summons, the solo hud (check WoW) ... android to
not be sad"). Design: [CLASSES.md](../hotn/CLASSES.md), "The Summoner". Modes: [GAME_MODES.md](../GAME_MODES.md).
Like [ARCANE_IMPLEMENTATION.md](ARCANE_IMPLEMENTATION.md), this file is the hand-off: each phase lists what is done,
where, and what is left. Update it as work lands. For a bug, start with the short
[bug-fixing hand-off](summoner_implementation/HANDOFF.md): where each part lives, how to reproduce, open points.

## Decisions taken for the build (beyond CLASSES.md)

These are choices made so that the work can start. A later word from the user replaces any of them.

| Topic | Decision | Why |
|---|---|---|
| Where it lives | **The first layer**, `summoner`. Every game has it, under every ruleset (the user, 2026-12-11: no new-game toggle; removed in [ADVANCED_CLASSES_IMPLEMENTATION.md](ADVANCED_CLASSES_IMPLEMENTATION.md) phase 0: no `RulesetOptions::layers`, no Rules panel switch, nothing in the save or the co-op rules string; `rulesetLayers()` is the code registry and `GameDataLoader` loads them all). Built first (2026-12-10) as a toggle "Summoner class" in the new game's Rules panel, saved (215) and compared in co-op. A layer is a package `assets_dev/engine/layers/<id>/layer.yml` with the same table patch format as `ruleset.yml` (`append`, `appendColumns`, `key column value`), applied after the active ruleset's patches, with optional per-ruleset files (`rulesets/<ruleset id>/`) | GAME_MODES.md: a whole new class arrives as a layer; this is the smallest version of the planned layer mechanism (HotN README H0), and Doomfall and Rise of Baa reuse it |
| What stays in code, outside the layer | The skill `Summoning` (id 50), the spell ids 144-154, the spellbook page enum, the pet runtime | Skills and spells are code-known (`SkillData`, `SpellIds`); only the layer's tables offer them, so nothing changes for the other classes |
| Class line | Kind 21, ids 65 (Summoner, step 0), 66 (Conjurer, step 1), 67 (Archsummoner, step 2); one step-2 class (no light or dark choice: promotions grant no passives, user 2026-12-10). `CanonicalClassNames` grows to 68 | MAW uses kinds 17-20 and ids 53-64; appending keeps every id. Names are placeholders a word from the user can change (saves store the class by name, so rename only before release) |
| Class numbers | HP and SP as the Sorcerer (`class_multipliers`: 20 2 15 3, ManaStat Intellect; under MAW as MAW's Sorcerer). Skills: Summoning G (A at step 0 cap E, step 1 M, step 2 G), Fire, Air, Water, Earth M (step 2; E before), Staff and Dagger E, Leather E, Meditation M, Learning E, Identify Monster E; Arcane E, E, M and a pick at creation (the user, 2026-12-12); no Light, Dark, Spirit, Mind, Body | CLASSES.md "Skills" |
| Promotions | The layer's class follows **the Sorcerer line's promotions**: `class_extra` gains no column; the layer declares `promotion_line: 14` (the Sorcerer kind). In Standard, an event that promotes a Sorcerer-line member (sets a kind-14 class of step n) promotes a Summoner of step n-1 to the Summoner of step n instead (one engine hook in the class-setting event path, `EventRuntime`), and the scripts' class checks (`PlayerClassMatches`, family match) count kind 21 as kind 14 for the promotion quests. MAW: `promotions.yml` gets kind 21 with kind 14's bits | No generated Lua is edited; every world's Sorcerer quests (MM6-MM9, Xeen) work at once |
| Learning the spells | No books and no guilds: a Summoner knows every Summoning spell of its mastery and below (the spellbook shows them as known once the mastery is reached). Masteries are trained at any teacher of the Sorcerer's elemental schools (Fire guilds offer "Summoning" training to Summoners), at the usual skill levels and prices (E 4, M 7, G 10 points) | Tight content: no new buildings or loot tables in every world; works in MM6-MM9 and Xeen alike |
| School and page | `SpellbookSchool::Summoning` appended after `Arcane`; its tab is in the left column under Arcane's (since 2026-12-11; the right column's `SpellbookFixedTabCount` is 9). Page art: a re-tint of the Arcane page until painted art exists (phase 6) | Only Summoners have the page |
| Spell ids | 144 Summon Beast, 145 Ward Ally (Novice: a damage shield on each of the caster's pets; phase 3), 146 Mend Ally, 147 Summon Fiend, 148 Empower Ally, 149 Swap, 150 Spirit Link, 151 Bulwark, 152 Sacrifice Ally, 153 Conjure Swarm, 154 Greater Summoning. Spell level = position. MAW's "id >= 132 is a class ability" checks (`MawCombatRules.cpp` 4146/4343/4999, `MawClassRules.cpp` 1119) treat 144-154 as spells | CLASSES.md school table, in its mastery order |
| Pets: data | A party-side record per pet (`Party::m_summonedPets`: owner member, owner PlayerId in co-op, kind Beast/Fiend/Swarm/Champion, the pool tier's monster id, HP, expiry for timed ones, cooldowns), saved with the party with the party's one pet order; the world spawns an actor for each living pet on map load and beside the owner on a summon, and writes the actor's HP back into the record | The MM9 hireling record (`Mm9PartyHireling`) is the closest model; today's summons stay on their map |
| Pets: monsters | Pool rows are installed monsters (the actor model comes with the row): Beast N wolf (MM8 `Wolf`), E bear (the layer's row 949, `rob_bear`, made for it in the Rise of Baa job; until 2026-12-11 the MM8 Dire Wolf Pack Leader, 87), M griffin (`mm7_m258`), G earth elemental (`mm8_m504`). Fiend: the layer's own rows since 2026-12-11 (952 Imp `rob_imp`, 955 Pit Fiend `rob_devil`, 957 Archdevil `rob_archdevil`; before, the stand-ins `mm6_wdm`'s row 499 and the MM7 Devil's 220 and 222, whose numbers the new rows keep). Swarm: three of the Novice tier of the last pet kind. Champion: Beast an elemental lord (the earth elemental's top tier at 1.5x scale), Fiend the Archdevil at 1.5x | No new art for the first build; Rise of Baa's models replaced the stand-ins once installed |
| Pets: numbers | See CLASSES.md "What the pet scales from" for the current curve. Both mental stats contribute equally to both pets and their support spells. The Beast and Fiend can fight together from Expert. | `pets.yml`, `computePetNumbers`, `SummoningSpellRules.h` |
| Pets: cost | Standard: a one-time SP cost and a cooldown per summon. MAW: the pet reserves SP while it lives (as MAW's auras); Swarm and Champion are timed casts | CLASSES.md |
| Pets: behaviour | One order for all of a party's pets (in co-op each player's party's own), saved with the party: **Defend** (default) fights only threats and keeps the leash; **Aggressive** (since 2026-12-12, the Defend button again) goes out after any hostile that fights the party's side, out to 5120 (the party's yellow alert), seen or not, leash 5632; **Stay** holds where the pets stand and fights threats near them (a Beast within 768 of its stay point, a Fiend in its range from there), and does not follow; **Follow** disengages, follows and never fights, even when hit. The **Attack** command sends every pet at the party's target (crosshair or cursor, else the nearest a quick spell would take), even an idle one; refused past the leash ("Too far for your pets"); during it the pets fight only that target, and when it dies or passes the leash they return to the mode. **Threat**: a hostile that fights the party or a pet (its AI target, pursuing or attacking, or did within 4 s), seen from the party (its line to the party is clear) or attacking a pet, and within the engage radius of the party (1536 indoors and outdoors since 2026-12-12; was 1024/1536): idle monsters are never threats and pets never start fights; a monster notices a pet only as it notices the party (or once the pet hit it). **Beast** (bodyguard): keeps a spot ahead and aside, 200 + 1.5 x its radius out (350 for the radius-100 pets) and 40° off the facing (or off the nearest threat), on the side away from the Fiend's (phase 4, user 2026-12-10: a pet must not block the view); no idle pet stands within 12° of the line of sight (its width added), fights threats in melee with a member or a pet first, else within the guard radius of the party (1536 since 2026-12-12; was 512/768); it never runs out to a far monster by itself, even one shooting the party (in Defend and Stay; Aggressive and Attack send it). **Fiend** (artillery): keeps a spot 200 behind and to the side, never walks to a target, shoots threats within its range (1536) and sight (shooters first), stepping at most 150 from its spot. **Leash** from the party: 2048 indoors and outdoors (since 2026-12-12; was 1536/2048); a pet past it drops its target and returns (Defend, Attack). Taunt: hostile monsters prefer a Beast within 512 of it; Fiends never. One pet below Grandmaster (the other summon spell replaces it), two at Grandmaster in any mix. All distances in `pets.yml` | CLASSES.md "How the pet behaves"; the user's orders and threat rule, 2026-12-10; Aggressive and Defend's 1536, the user and a decider, 2026-12-12 |
| Pets: turn-based | A living pet takes its turn right after its owner | CLASSES.md |
| Pets: kills | Each ruleset's rule for a kill by the party's ally: Standard gives 0 experience today, which would make a Summoner's pet kills worthless; **pets count as the party** (full experience, as if a member killed it); MAW keeps its own ally rule (split among conscious members) | Standard's 0 is for charmed monsters; a pet is the Summoner's weapon |
| Pets: rest, death, map change | Rest heals pets to full; a dead pet is gone until summoned again (cooldown); a map change or a load respawns living pets beside the party; a dismiss (the pet bar, phase 5) removes it; today a summon of the other kind below Grandmaster dismisses the pet | |
| Pet commands | Keyboard actions `pet_attack` (comma), `pet_defend` (period), `pet_stay` (semicolon), `pet_follow` (apostrophe), `pet_recall` (left bracket): every letter is taken. Each shows a status line ("Pets: Defend"). **Recall** is a command, not a spell: free, a shared 15 s cooldown (`pets.yml`, not saved), every pet of the party is placed beside its own summoner at once on walkable floor and drops its target, the mode unchanged; refused with the time left during the cooldown and with "No pets" without one. On the solo bar as slots of a new kind `PetCommand`; in party play on the pet bar next to the portraits (phase 5, after the mockup pick); on touch, a pet button on the action pair (phase 5) | Mockups decide the look; the actions exist first |
| Solo Command path | A fourth path `command` in `talents.yml`, offered when the hero has the Summoning skill; nine talents (CLASSES.md table), MAW solo only, as the other paths today | GAME_MODES.md rule 1 |
| Talents page | Tabs before the first point, one path after the lock (CLASSES.md "The Talents page, for every path"), for every path | Four columns do not fit the 800 canvas beside the card |

## Phases

1. **Layer and foundation.** `RulesetOptions::layers`, save, co-op string, Rules panel toggle, the layer package and its
   patch pass; the class line (kind 21, ids 65-67), its tables and texts in the layer for both rulesets; the skill 50,
   spells 144-154 (rows in the layer's `spells.txt` append with Standard and MAW numbers), the spellbook page, spells
   known by mastery, mastery training for Summoners, the promotion hook and MAW's promotions. Casting a Summoning spell
   is refused cleanly ("not yet"). Tests: unit (ids, tables with and without the layer, promotion hook) and scenarios
   (new game with the layer in Standard and MAW, party and solo; the class offered only with the layer).
2. **Pets.** The party-side pet record, spawn on cast and map load, the scaling table, orders, follow and leash, no
   fight-starting, taunt, Summon Beast, Summon Fiend, two pets at Grandmaster, rest and death, saves,
   turn-based turns, kill experience, co-op (host runs, guest casts through the host, ownership by PlayerId).
   The party's pet orders (Defend, Stay, Follow), the Attack and Recall commands: keyboard actions `pet_attack`,
   `pet_defend`, `pet_stay`, `pet_follow`, `pet_recall`.
3. **The other spells.** Ward Ally, Mend Ally, Empower Ally, Swap, Spirit Link, Bulwark, Sacrifice Ally, Conjure Swarm,
   Greater Summoning, with Standard and MAW numbers, solo rules where they differ, effects and sounds bound from what
   exists (new sounds in phase 6).
4. **Solo Command path and the Talents page.** The fourth path, its nine talents, the tabbed page for every path, the
   solo bar's `PetCommand` slots.
5. **HUD.** The user's pick from the mockups (party, solo, Android), built natively: pet frames, the pet bar, the
   stance indicator, touch buttons, gamepad.
6. **Presentation.** Sounds (ElevenLabs where nothing fits), spell icons, the page art, the class icon
   (`hud_x2/menus/classes/summoner.png`), the summon effect.
7. **Calibration.** The MAW solo and party simulations with the pet as an extra attacker and target
   (`devdocs/maw/solo_sim/`), Standard against Standard's classes; the numbers in `pets.yml` and the spell rows.

The mockups (party HUD with one or more Summoners and their pets, the solo HUD, Android) run beside phase 1:
`level_generation/ui/summoner_hud_20261210/`.

## Progress

**2026-12-16 · Bear and pet feedback.** Fixed westward indoor placement that could put a pet in the crosshair.
Try its rear follow point first, then behind the owner, then either side. The bear now renders at scale 225
(previously 300). Catch-up keeps the circle and fade silently. Recall has its own sound. Empower Ally uses a
quieter rising tone (the unused `summon_ward_cast/v2.wav` take, installed as `summon_empower_cast.wav`).
Refused melee hits no longer report rolled damage in the status bar. See
`summoner/bear_corridor`, `summoner/aggro_indoor`, `summoner/move_to` and `summoner/flying_water`.

**2026-12-15 · Pet damage numbers.** Actor attacks skipped floating combat text. Both worlds now report hits
after mitigation and wards. Interface → Combat messages → Pet damage numbers adds mint numbers for damage dealt
and coral for damage taken when floating combat text is enabled. Pet attacks have no critical roll in Standard
or MAW. See `summoner/beast_accuracy.yml` for both directions and `summoner/aggro_outdoor.yml` for Fiend shots.

**2026-12-15 · Move To.** Shift + right-click sends pets to the brief green ring without changing their stance.
Arrival or melee contact ends the trip. Monsters can spot a pet around a corner while its owner stays out of sight.
Follow leads enemies back and Recall regroups the pets immediately.
See `summoner/move_to.yml`, `summoner/pull_indoor.yml` and `coop/net_summoner_pets.yml` for the solo and guest commands.

**2026-12-15 · Pet balance and Battle Orders.** Expert unlocks the Beast and Fiend together. Living pets upgrade
when trained, retain their health fraction and cannot be refreshed by casting again. The combined mental stats
scale both roles, Mend and Ward. Pets regenerate on game time, resist monster hits including missiles, and reveal
all inspect rows. Fiends assist attacks and targeted spells between shots. Caster and Upkeep check the owner's pets.
See [class rules](../hotn/CLASSES.md), [orders](../BATTLE_ORDERS.md) and [calibration](../maw/solo_sim/SUMMONER_RESULTS.md).
The scenarios `orders_care`, `new_sorpigal` and `training` cover the opening rotation, an unaided level-five encounter
and pet upgrades through both promotions. The new numbers deliberately exceed the original party speed targets.

1. **Layer and foundation.** Status: built 2026-12-10 (uncommitted; brief
   `summoner_implementation/PHASE1_FOUNDATION.md`). A new game turns on "Summoner class" in the Rules panel (Standard
   and MAW, party and solo); a Summoner can be created, sees the Summoning page with the spells of its mastery, trains
   Summoning at the Fire teachers, is promoted along the Sorcerer line and saves and loads. Casting a Summoning spell is
   refused ("The summoning fails") before it costs anything. Without the layer nothing changes.
   - **Layers** `RulesetOptions::layers` (sorted ids; `rulesetLayers()` is the code registry of known layers with
     their Rules panel name and description, so validation needs no file). Option id `summoner` (`--ruleset`,
     scenarios), `rulesetOptionsValid` (sorted, unique, known), `describeRulesetSelection` (" · Summoner class").
     Saves: `SaveVersionLayers = 215`, after the loot filter in the ruleset (summary block). Co-op: the rules text
     ends with the layer ids (a game without layers sends the old text, so no `ProtocolVersion` bump; an old peer
     refuses the unknown word); `coopRulesRefusal` says "only games with the same layers play together". The pause
     menu shows no layers. `GameApplication::activateRuleset(id, layers, error)` reloads on a change of either; a load
     takes the save's layers; `applyRulesetOptions` refuses a change of layers.
   - **Rules panel** (`NewGameScreen::drawRulesPanel`): section "Layers" with a toggle per known layer, for every
     ruleset; Standard with a layer installed shows the Rules button and the footer summary.
   - **Package** `assets_dev/engine/layers/summoner/layer.yml` (`LayerDefinition`, `RulesetDefinition.h`):
     `tables` in `ruleset.yml`'s format (a contribution may have only `append`/`appendColumns`), a contribution whose
     path starts `rulesets/<id>/` applies only under that ruleset; `promotion_lines: {21: 14}`; `classes:
     [{class: Summoner, races_like: Sorcerer}]`. `GameDataLoader::applyActiveRulesetTable` applies the ruleset's
     contributions, then each layer's in id order, then the named mods; `setActiveLayers` before a load.
   - **Class line**: `class_extra` 65-67 kind 21; `class_multipliers` as the Sorcerer line (MAW: Archsummoner HP per
     level 4 as MAW's ArchMage); `class_skills` columns (decisions table caps; Bow, Blaster, Merchant, Perception,
     Repair, IdentifyItem copied from the Sorcerer line, Alchemy M M G) and the `Summoning` row; starting skills (Summoning
     and Staff fixed; Fire, Air, Water, Earth, Meditation, Learning, Identify Monster choosable; MAW: no Learning, as its
     Sorcerer); `english/class.txt`. Creation: `MergedCharacterSelectionTable::addClassLike` offers the class to every
     race offering the Sorcerer and on every continent (Xeen's and MAW's replaced files included, since it runs after
     them). Icon `hud_x2/menus/classes/summoner.png` is the sorcerer's. Code: `CanonicalClassNames` 68, display names,
     `nextPromotionClassName`/`promotionClassNames`, shop tiers (`PriceCalculator`), monster preferences (`Party.cpp`).
     MAW's class lists (`mawClassLine`, hybrids, Meditation aura) do not list the Sorcerer line, so nothing maps there;
     MAW's SP rule goes by mana mode.
   - **Skill 50** `Summoning` (`SummoningSkillId`, alias `summoningmagic`, magic sheet after Arcane) in the views'
     `MagicSkillNames`, `NewGameScreen`, `PartyCreationSheet`, starter magic, `NpcFollowerRuntime`, `SoloTalents`; not
     in the scroll, `Party.cpp` seed or MAW shared-cost lists (no Summoning scrolls or books). Rings and amulets "of
     Summoning" since 2026-12-11 ("School enchantments" below).
   - **Spells 144-154** (`SpellIds.h`, `SpellSchool` `isSummoningSpell`, `summoningSpellMastery`,
     `summoningSpellsKnownAt`), rows in the layer (Arcane's mana and recovery by position, MAW's Arcane numbers under
     MAW; no objects, cooldown 0; texts say "Not yet castable"). `PartySpellSystem` refuses them before
     `resolveBackendSpellRule`. MAW's "is a spell" checks count them (`appendedSchoolSpell`, `mawFocusSpell`).
   - **Page** `SpellbookSchool::Summoning` (last in the definitions, a stacked tab), `spellbook.yml` page `sbsm000`,
     tab `stsmd`/`stsmu`, spells `sbsm01a/b`..`sbsm11a/b` (copies of the Arcane art). Since 2026-12-11 the tab
     stands in the left tab column under Arcane (`stsmd_l`/`stsmu_l`, its own paw emblem; `stsmd`/`stsmu` now carry
     that emblem too): `level_generation/ui/spellbook_left_tabs_20261211/`. The page art is still Arcane's copy.
   - **Known by mastery**: `Character::knowsSpell` answers Summoning spells from the skill's mastery alone (N 1-3, E
     4-6, M 7-10, G 11); `sortedKnownSpellIds` feeds the solo bar.
   - **Training**: `masteryTeacherTopicExtraSkills` gives Summoning on a Fire topic to a member whose class can learn
     it; the dialogue adds a second lesson row (`EventDialogAction::argument = "Summoning"`), taught at the topic's
     price and skill rule (`evaluate`/`applyMasteryTeacherTopic` take the skill); Summoning prices as Fire.
   - **Promotions**: `ClassSkillTable::promotionLineClassName` (scripts read a Conjurer as a Wizard: `ClassId`,
     `GetPlayerClass`, `GetPlayerClassName`, the family match) and `promotionTargetClassName` (a kind-14 class of step
     n makes a Summoner the kind-21 class of step n; a promoted class of another kind is refused, a step-0 one passes).
     Checked paths: MM6 (`SetValue(ClassId)`, light/dark `SetPlayerClass`), MM7 (`PromotePlayers`), MM9
     (`mm9_common.lua` by class name), Xeen (`xeen_common.lua`). MM8 has no Sorcerer-line promotion (Necromancer
     only), so a Summoner is not promoted in MM8's own quests. `Party::applyLichTransformation` refuses a layer class;
     MM7's jar event 847 (hand-written supplement) gives the honorary reward then. MAW: `promotions.yml` is no
     patchable table, so `MawClassRules::updatePromotions` copies the followed kind's worlds to the layer kind and
     reads its mid bits.
   - **Tests**: `tests/SummonerLayerTests.cpp` (8 cases); scenarios `tests/scenarios/summoner/` (Standard and MAW,
     party and solo, and without the layer; new assert `member_state`). `SaveIndoorResetCarryCuts::eraseLayers`
     cuts version 215's empty list for tests that write older saves. 2026-12-10: unit suite 3530/3530; summoner 5/5;
     co-op 105/105; arcane 42/47 and rulesets 81/83, the failures outside this work (`settings.ini` [debug]
     `unlimited_mana=true` breaks the two Power Draw and the two books scenarios; `6d01.blv` and knockback checks).
   - **Left for later phases**: everything about pets; spell numbers and cooldowns are placeholders; the page and
     class icon art are stand-ins.
2. **Pets.** Status: built 2026-12-10 (uncommitted; brief `summoner_implementation/PHASE2_PETS.md`). Summon Beast (144)
   and Summon Fiend (147) call a pet beside the summoner (Standard: the spell's SP once; MAW: no cost, 20 % of the
   summoner's maximum SP reserved while it lives); one pet below Grandmaster (the other kind replaces it), two at
   Grandmaster, each at `grandmaster_pair_share` 0.75. Pets follow, fight by the party's order, come along through map
   changes and saves, take their turn right after their owner, heal on a rest, and a dead one starts its kind's 30 s
   cooldown. Spell 145 is now Ward Ally (phase 3, still refused).
   - **Record and table** `game/party/SummonerPets.{h,cpp}`, `SummonedPetTypes.h`: `SummonedPet` in
     `Party::summonedPets()` (owner member and `PlayerId`, kind, monster id, HP), `PetMode` Defend/Stay/Follow on the
     party (`Party::petMode`), the Attack target and Recall cooldown (not saved). `SummonerPetTable` reads
     `layers/summoner/pets.yml` (pools, shares, anchors, every distance of "Pets: behaviour"). Saves:
     `SaveVersionSummonerPets = 216` (records, then the mode); the actors' pet marks are saved with the map.
   - **Bodies** are Enslaved allied actors marked with kind and owner, spawned and updated by
     `game/gameplay/SummonerPetRuntime.{h,cpp}` (`GameSession::updateSummonerPets`, host only) through
     `IGameplayWorldRuntime` (`spawnPetBody`, `updatePetBody`, `movePetBody`, `collectPetBodies`); unclaimed bodies
     vanish; a pet left behind (past the leash or on another floor) that gets no nearer for 4 s, or is over 3072
     away, is placed by its summoner, as Recall places every pet at once.
   - **2026-12-16.** The Archdevil's height blocked Castle Darkmoor's low doorway and the world radius limit still
     left pets too wide for Barrow XIII. `indoorActorMovementBody` caps pet movement, pathfinding and placement at
     the party's dimensions. Combat keeps the monster's size. Covered by `pets_low_ceiling` and `pets_narrow_door`.
   - **Whom they fight** `game/gameplay/SummonerPetRules.{h,cpp}`: `applySummonerPets` runs in both worlds' AI step
     after scripted moves; it gathers the threats from the frame facts (`collectPetThreats`, 4 s memory), chooses each
     pet's target (`choosePetTarget`) and home spot (`petHomePoint`); the world's candidate filter then lets a pet
     target only that actor (`petMayTarget`). A monster notices a pet only within its party notice range or once the
     pet hit it. Beasts fight with blows only (no spells or missile); a Fiend whose first attack is a blow always uses
     its missile and stands still while shooting.
   - **Commands** `applyPetCommand` (`PetCommand` Attack, Defend, Stay, Follow, Recall); keys in `KeyboardBindings`
     and the settings catalog (comma, period, semicolon, apostrophe, left bracket; every letter is taken). Attack takes
     the crosshair's living hostile, else the first a quick spell would take. Console `actor pets <index|last|last-N>`
     orders an Attack in scenarios (headless games have no crosshair).
   - **Turn-based**: `actorCanEnterTurnQueue` and `rebuildInitialQueue` queue a living pet right after its owner.
     **Kills**: `MonsterKillReward::byPet`; Standard pays a pet's kill as the party's own, MAW keeps its ally split.
   - **Co-op** (`ProtocolVersion = 29`): the host runs every pet; a guest's Summon is cast by the host with the guest
     as owner; the record lives in the guest's party and merges as character state (`CoopCharacter`, with the mode);
     the actor record carries pet kind and owner (`replicaActorSignature`); a guest's command is
     `ReplicaWorldCalls::petOrder` (command, target, distance).
   - **Tests**: `tests/SummonerPetTests.cpp` (9 cases: table, numbers in both rulesets, caps, MAW reserve, target
     rules, commands, save, kill experience); scenarios `tests/scenarios/summoner/pets_*.yml` (Standard and MAW, party
     and solo, turn-based, `pets_threats` and `pets_wall` for the threat rule) and
     `tests/scenarios/coop/net_summoner_pets.yml`; assert `summoned_pets`. 2026-12-10: unit suite 3539/3539 cases;
     summoner 12/12; arcane, turn_based and rulesets 137/144, the seven failures outside this work (the five known
     arcane failures from `unlimited_mana=true` and `6d01.blv`, `maw_solo_multishot_carnage_no_flinch`, and
     `maw_endless_arena_level`, which passed 3/3 alone); co-op 106/106 with and without `COOP_LINE="40 10 0"`.
   - **Left for later phases**: the pet bar and frames (phase 5), dismiss, numbers calibration (phase 7), the other
     spells (phase 3).
   - **2026-12-11: the Fiend's own rows.** The Fiend's stand-ins gave way to Rise of Baa's installed models (final,
     the Rise of Baa session). Its rows will not exist soon (its layer step H3 is not scheduled), and the Summoner is
     in every game, so the layer has rows of its own: `monster_data.append.txt` and `monster_descriptors.append.txt`
     (952 Imp, 955 Pit Fiend, 957 Archdevil; descriptors `Summoner Imp`, `Summoner Pit Fiend`, `Summoner Archdevil`),
     each a copy of its stand-in's numbers (499, 220, 222) so the calibration holds, with the body's height and
     radius. The bodies are bound in the layer's `actors.yml` (Rise of Baa's draft blocks plus `cast: AttackRanged`:
     the validator refuses a spellcasting row without a cast clip). `GameDataLoader::ensureActorModelManifest` now
     reads every layer's `actors.yml` beside the worlds'. Grandmaster and the champion are the Archdevil, as
     CLASSES.md names them; its Magog King at 15 points is not built. Faces: `obsidian_pet_face_imp` and `_devil`
     recut from the new masters, `_archdevil` new (`install_art.py`); the pet HUD art is now cooked for Android too
     (none of its 17 pictures was). Tests: unit `SummonerLayerTests` (`checkFiendBodies`, both rulesets: rows, pool,
     champion, bindings, models), the pool ids in `SummonerPetTests` and `SummonerSpellTests` (the three Summoner
     test files that read the monster tables take the layer's rows through `tests/SummonerTestTables.h`); scenarios
     `pets_*_party`, `spells_maw_party`, `aggro_town` on the new ids; `--headless-validate-actor-models --all-worlds`
     1381 descriptors, 0 refused. Results (one private build): unit 3635/3635; `summoner/` 40/41 (`flying_attack`, Beasts
     only, then 3/3); co-op `net_summoner_*` 10/10 plain and 10/10 over `COOP_LINE="40 10 0"`.
   - **2026-12-11: the Bear.** The Beast's Expert tier is the layer's row 949 (`Summoner Bear`, the Pack Leader's
     numbers; height 170, radius 100; its own ElevenLabs sounds 47118-47121, `level_generation/sounds/summoner_20261211`
     jobs `bear_*`, 310 credits; `checkPetBodies` resolves each to its file) on `rob_bear` (lane L11 of the Rise of Baa job, made for it:
     one look, its walk and run inside the gait window for the row's Spd 315). Face `obsidian_pet_face_bear`. Tests:
     `checkPetBodies` (the renamed check), `SchoolEnchantTests` reads the layer's rows too (its Expert Beast),
     `net_summoner_pets`, `pets_*_party`, `flying_follow` and `flying_water` on 949. Results (one private build from
     the tree that loads again): unit Summoner files 87/87; validator 1382 descriptors, 0 refused; `summoner/` 41/41;
     co-op `net_summoner_*` 10/10 plain and 10/10 over `COOP_LINE="40 10 0"`.
   - **2026-12-12: early levels, the spellbook's numbers, pet bars.** The user's MAW level-1 wolf (15 HP, 2 a blow)
     died in seconds to four New Sorpigal goblins. Deciders' rulings: Standard's anchor never below level 10's
     (`anchor_min_level`, taper 0.8 at level 1: the wolf 4 HP to 29), MAW's level scale 0.36 at level 1 and 0.32 at 5
     (the wolf 18 HP, 3 a blow; the stage-10 party check in `SUMMONER_RESULTS.md` "Levels 1-9"); level 10 and up
     unchanged, the pets never weaken by level (unit test). Ward and Mend take the mastery's step (0.6-1.2). The
     mastery lines name each tier's creature and strength (the Fiend's said demon fly, devil worker and captain; the
     Beast's Expert a pack leader), and each spell's popup shows the caster's numbers in gold
     (`summoningSpellPreview`); drafts in every language. Pets carry an orange health bar and an orange minimap dot
     (HANDOFF). Results: unit Summoner and health-bar files 100/100; `summoner/` and `net_summoner_*` 51/51 (the
     final numbers rerun below), `net_summoner_*` 10/10 over `COOP_LINE="40 10 0"`.
   - **2026-12-12: Defend reaches 1536; the Aggressive stance.** The user: Defend "should be 1536 range, like when
     they are near", and a switch to an aggressive mode that goes after whatever fights the party once the HUD is
     yellow. A decider's ruling: `pets.yml` engage and guard radius 1536, leash 2048, indoors and outdoors (were
     1024/1536, 512/768, 1536/2048). No sixth order: `PetMode::Aggressive = 3`, `PetCommand::Aggressive = 5`; the
     Defend button, the `pet_defend` key, a solo bar slot and the ring's Defend entry toggle Defend and Aggressive
     (from Stay or Follow: Defend; `resolvePetCommand`, resolved where the key is read so a guest sends the order it
     applied), the new Hidden action `pet_aggressive` (no default key) sets it, the pad cycle goes Aggressive to Stay.
     In Aggressive a pet takes any non-pet hostile that fights the party's side (`fightsParty`, moving or not) or is a
     threat, within `aggressive_engage_radius` 5120 of the party, seen or not (the pet must still reach it); the Beast
     charges with no guard limit, the Fiend walks until it is within 1536 with a clear shot and then stands (no
     `fight_slack`); past `aggressive_leash` 5632 it drops the target; Attack keeps Defend's 2048. The HUD's Defend
     place shows the stance: the new glyph `obsidian_pet_glyph_aggressive` (three claws over the shield; `art/g4`
     third round) and a red-ember light (0xc4553a), the name and tooltip "Aggressive"; the status line "Pets:
     Aggressive". Saves need no migration (Defend stays the default); co-op protocol 30 (CO-240: an older game would
     light Recall for mode 3). Tests: unit `SummonerPetTests` (Aggressive targets, the Fiend's walk and stand, the
     toggle, save and co-op merge, Defend's 1400 indoors); scenarios `aggressive_outdoor`, `aggressive_indoor`
     (6d17), `net_summoner_pets` (the guest's toggle and `pet_aggressive` reach the host). Scenarios moved for the new
     radii: `pets_threats` (the 1200 archer is now the Beast's too; the provoked bandit moved from 1200 to 1800),
     `pets_maw_party` and `pets_maw_solo` (the map's monsters at the end of the 50 m walk cleared first; the Beast
     went for one). Results: Summoner unit files 104/104; `summoner/` and `net_summoner_*` 53/53 (three fixed and
     rerun singly), `net_summoner_*` 10/10 over `COOP_LINE="40 10 0"`.
   - **2026-12-12.** Aggressive inherited Defend's role priorities and distance from the pet. Both kinds now
     retarget the nearest eligible enemy to the party and keep their current target on a tie (`SummonerPetTests`).
     A pet's Meteor Shower used the same collision and blast rules as a hostile caster's. Its meteors now carry
     `SparesParty` from launch through impact (`GameplayProjectileServiceTests`, `summoner/meteor_shower`).
3. **The other spells.** Status: built 2026-12-10 (uncommitted; brief `summoner_implementation/PHASE3_SPELLS.md`).
   Spells 145-154 are castable in Standard and MAW, party and solo, real time and turn-based, and by a co-op guest
   (the host casts it with the guest as owner, as phase 2's summon). The phase-1 refusal is gone; a spell that needs
   a pet says "You have no pet", Bulwark "Bulwark needs a Beast", a second Greater Summoning "Greater Summoning is
   spent until you rest", all before any cost.
   - **Numbers** `game/rules/SummoningSpellRules.{h,cpp}` (`SummoningSpell::StandardNumbers`, `MawNumbers`): Ward
     0.4 and Mend 0.6 of the pet anchor HP x (1 + skill x skill_percent / 100) x Personality factor (pets.yml's, so
     they follow the ruleset as the pets do); Ward 30 s; Empower 30 s + 1 s a point, damage +20/20/30/40 % and Haste
     on the body; Spirit Link 60 s, 30/30/30/40 % (MAW 25/25/25/35), to the caster's pet with the most health, ward
     first, never below 1 HP; Bulwark radius 768, 5/5/5/6 s, bosses half; Sacrifice 0.6/0.6/0.6/0.8 of the pet's HP
     with its ward within 512; Swarm 3 minions for 20 s at 0.4 of a Novice pet; Champion 30 s at 2.0 of a
     Grandmaster pet, 1.5x size (`pets.yml` `champion: {beast: 81, fiend: 222}`, earth elemental lord and the
     Devil's top tier). Rows (`spells.append.txt`): Standard SP 3/3/10/5/10/15/20/30/50, MAW mana
     4/6/15/7/15/20/30/50/60; cooldowns Swap 10 s, Bulwark 20 s, Sacrifice 20 s, Swarm 60 s.
   - **Casting** `game/gameplay/SummoningSpellCasts.{h,cpp}` (`summoningCastRefusal`, `castSummoningSpell`), called
     from `PartySpellSystem` as an area effect; a replica (co-op guest) only checks the refusal. Swap and Sacrifice
     take the crosshair's pet, else the nearest; Swap uses `swapActorPlaces` (party fit and floor checked, the pet
     keeps its new place on Stay). Sacrifice resets its kind's summon cooldown (`clearSpellCooldown`).
   - **Record and timers**: `SummonedPet` gained role, remaining time, ward HP and time, empower time and percent;
     `Character` gained the Spirit Link time and percent, the last pet kind called and `greaterSummoningSpent`
     (cleared by a rest, so "once per rest" survives saves). Swarm and Champion are timed pets saved with their time
     left; they follow the global orders, are outside the cap and reserve nothing in MAW. Everything counts down in
     `Party::advanceTimedStates` (real seconds; a turn-based turn advances them as Arcane's). Saves:
     `SaveVersionSummoningSpells = 217` (pet fields, character fields, the actors' Bulwark taunt);
     `tests/SaveIndoorResetCarryCuts.h` cuts 217's bytes for the older-save tests. Co-op: the host's Spirit Link and
     Greater Summoning win the merge; no protocol bump (admission compares save versions).
   - **Bodies**: `PetBodyEffects` (ward, Haste, Spirit Link damage) in `updatePetBody`; a ward absorbs in both worlds'
     `applyActorShieldHit`; Bulwark is the arcane effect `Taunt` (`tauntedByActorId` in the target policy, notice range
     waived for the taunter). Buff looks through `showActorSpellBuff`.
   - **Borrowed art for phase 6 to replace**: projectiles.yml `summoning_swap` and `summoning_conjure` (spirit
     impact), `summoning_bulwark` (mind_blast), `summoning_sacrifice` (death_blossom); spell_auras.yml 145 shield, 146
     creature_heal, 148 hammerhands, 150 pain_reflection; sounds 145 11050, 146 16010, 148 14060, 149 12100, 150
     14090, 151 15060, 152 13090, 153 13030, 154 18000.
   - **Tests**: `tests/SummonerSpellTests.cpp` (11 cases); scenarios `summoner/spells_standard_party`,
     `spells_standard_solo`, `spells_maw_party`, `spells_maw_solo`, `spells_swap_indoor` (6d01.blv),
     `spells_turn_based`, and `coop/net_summoner_spells`. Results recorded in the line below.
   - **Results (2026-12-10)**: unit 3556/3556; `summoner/`, `arcane/`, `turn_based/` and `rulesets/` 159 of 164
     pass, the 5 failures all known before this work (arcane `standard_power_draw`, `maw_power_draw`,
     `standard_arcane_books`, `maw_arcane_books`; rulesets `maw_solo_multishot_carnage_no_flinch`); `standard_indoor`
     passed. `pets_standard_party`, `pets_standard_solo` and `maw_solo_multishot_cooldown_per_hit` failed once at
     six runs in parallel (a kill not done in time) and passed on rerun, as did 9 turn_based runs that hit another
     session's relink. Co-op 107/107 plain and 107/107 over `COOP_LINE="40 10 0"`. No fixes were needed.
   - **Open points**: guests see the buff auras and spell visuals only where the host's world shows them (not
     replicated); the ward is not shown on the body; numbers are starting points for phase 7.
4. **Solo Command path and the Talents page.** Status: built 2026-12-10 (uncommitted; brief
   `summoner_implementation/PHASE4_COMMAND.md`). A MAW solo hero with Summoning takes the fourth path; its nine talents
   work on the pets; the Talents page shows one path at a time for every path; the pets keep out of the view.
   - **Pet spots** (`SummonerPetRules::petHomePoint`, `petBlocksView`; `pets.yml` `guard_distance 200`,
     `guard_size_share 1.5`, `guard_angle 40`, `view_clear_angle 12`): a Beast 200 + 1.5 x radius out (350 for the
     radius-100 pets), 40° off the facing (or the nearest threat) on its follow point's side, so away from the
     summoner's other pet; a spot inside the view's clear cone (12° plus the body's width) turns to its edge, and an idle
     pet (not on Stay) standing in it walks out. The walk now arrives within 32 units of the spot, not its radius plus
     32 (it stopped a radius short, in view). At 1.0 x radius the earth elemental's 3D model (drawn about twice its
     table radius) still covered a quarter of the screen: 1.5. Scenario fixes for the new spots: `spells_swap_indoor`
     (the Beast follows behind before Stay: its spot ahead stood in the corridor), `pets_threats` (a Fiend missile in
     flight struck the Follow test's monster). New `summoned_pets` asserts `max_hp_min`, `max_hp_max`, `view_clear`; the
     report shows each body's angle off the facing.
   - **Path** `TalentTree::Command` (`paths: [arms, archery, arcana, command]`), the Summoning skill's mastery and share,
     `talentPathOffered` (Command only with Summoning: the skill exists only with the layer), `suggestedTalentPath`,
     refusal "Only a hero with the Summoning skill can take the Command path". Nine talents appended (places 32-40,
     stand-in icons), numbers as CLASSES.md (Kinship adds percentage points to Spirit Link's share).
   - **Effects** (`MawSoloTalents`, scope `commandTalentsApply`: solo and MAW): Pack Leader in
     `computeSummonedPetNumbers`; Mark Prey in `MawCombatRules::applyPartyHitEffects` (the party's Attack order on the
     monster, ended with the mark unless replaced) and `summonerPetHitDamage` (the world runtimes' actor-on-actor
     melee and missile hits call it when a pet deals or takes the hit); Feeding Frenzy (`useSoloTalent`; Haste on the
     hero's pet bodies, `bond_cost: 100`); Bloodied Pact (`SummoningCastResult::cooldownReset`); Swift Return
     (`startPetCooldown`, the HUD's sweep); Kinship; Iron Hide (Bulwark seconds, `SummonedPet::bulwarkSeconds`, the
     taken scale); Twin Bond (`memberPetCap`); Last Stand (after Cheat Death in `absorbCharacterDamage`: the weakest
     living pet gets `killRequested`, the world kills its body; cooldown in the saved talent cooldowns). The bond meter
     (`bond:` in talents.yml, `SoloBondRules`) fills from the hero's pets' hits, drains while calm and no pet of the
     hero fights, drawn on the solo pet frame in the rage arc's look; not saved, so no SaveVersion. Console `talent bond
     <n>`, `talent list` shows bond, frenzy, mark and Last Stand.
   - **Talents page** (`GameplaySoloTalentsPage.cpp`, `CharacterScreenState::talentTab`): tabs for the paths the hero
     may take before the first rank, opening on the suiting one; the shown path's nine at the left in 31-unit rows with
     a fitted effect line, the Any tree at the right, the keystones above; after the lock the chosen path alone. Captures
     `level_generation/ui/summoner_command_20261210/captures/` (talents_*, spots_*, hidden_*).
   - **Pet orders: Hidden** (user, 2026-12-10): `PetHud::BarStyle::Hidden` (Interface, "Pet orders": Compass / Grid /
     Hidden; `GameSettings::petBarStyle` replaces `petBarGrid`, ini words unchanged plus `hidden`; `pethud style
     hidden`). No basebar compartment (the bar today's width, `barGrowth` 0), no order row under the solo frames; the
     badges, the solo frames, the touch Pet button and its ring, the keys, the pad and the "Pets: ..." status lines stay.
   - **Tests**: `tests/SummonerCommandTests.cpp` (7 cases), `PetHudLayoutTests` (Hidden), `SoloTalentTests` (41
     talents, four paths), `SummonerPetTests` (spots); scenarios `summoner/command_path`, `command_not_offered`,
     `command_mark_prey`, `command_feeding_frenzy`, `command_last_stand`. 2026-12-11: unit suite 3567/3567; summoner
     25/25; rulesets `maw_solo_*` 17/18 (`maw_solo_multishot_carnage_no_flinch`, known; `maw_solo_talent_targets`
     fails only under six parallel runs); co-op 107/107.
   - **Open**: (a co-op guest's Command talents: done in the co-op audit below; MAW solo runs do play together); in
     a narrow corridor the guard spot lies in the wall and the Beast stands at the nearest reachable point ahead and
     aside; Feeding Frenzy's stand-in clip is Spell Surge's; the new texts await `tools/l10n.py`.
5. **HUD.** Status: built 2026-12-10 (uncommitted; brief `summoner_implementation/PHASE5_HUD.md`; the user's picks G4 +
   proposal A, S1, T2 with the touch G4). Captures (read against the mockup):
   `level_generation/ui/summoner_hud_20261210/native/captures/raw/` (one, two, five pets at 4:3, 16:9, 21:9 in both
   styles; no pets; a dead pet; three; hover texts and the aggro mark; solo with one, two and timed pets; the ring;
   touch at 2:1 and 20:9).
   - **Art**: the g4 pieces (panel, pillar, compass, grid, three rims, five glyphs) and five face crops installed by
     `level_generation/ui/summoner_hud_20261210/native/install_art.py` as `assets_source/engine/icons_x2/obsidian_pet_*`
     and cooked to `assets_dev/engine/icons_x2/`; `layers/summoner/pets.yml` `hud_faces` names a face per monster
     (`SummonerPetTable::hudFace`; a monster it does not name shows the wolf or the imp by its role).
   - **Geometry** `game/ui/PetHudLayout.h` (pure, unit-tested): the compartment (divider pillar, panel, compass or
     grid with the wells from `masters.json`), the basebar's growth (compass 100, grid 69 units; desktop grows both
     ways, touch to the left with the compartment at the left end), badges, solo frames and row, the ring's plates.
     `GameplayScreenRuntime::resolveHudLayoutElement` widens the bar (party_bar group) while `petCompartmentShown()`
     (the party has a living pet, no solo HUD).
   - **Drawing and input** `game/ui/GameplayPetHud.{h,cpp}`: `memberPets` (lasting pets first, a swarm as one face
     with a count, a dead pet while its summon cools down); the compartment (mode lit, Recall's cooldown sweep,
     Attack pressed while `petAttackActorId`), badges (face, HP ring in the portraits' HP bands, the dead's veil and
     seconds, a red halo and the combat diamond for 3 s after the pet lost HP), solo frames (name, HP bar, timer,
     "summon ready in N s") and the orders' row, the touch Pet button. Targets `PetOrder`, `PetCompartment`,
     `PetButton`, `PetBadge` (hover only; a click selects nothing), `PetFrame`; the status plate names the order, what
     it does and its key, a badge the pet's name, HP and the mode. A click pulses the order's key action.
   - **Solo bar**: `ActionBarSlotKind::PetCommand` (id: the order 0-4); the selector's Actions list the five orders
     ("Pets: Attack" ...) to a hero with Summoning; a key gives the order as its key action, the mode's key and a
     running Attack are framed gold, Recall shows its cooldown; right-click shows the order's card. Saved as the slot's
     kind byte (no new SaveVersion; an older build reads it as empty).
   - **Setting** `pet_bar_style` compass|grid (Interface page, Party group; `GameSettings::petBarGrid`, regenerated
     `settings_interface.yml`); console `pethud style compass|grid` (this run) and `pethud ring [close]`.
   - **Touch** (`TouchHudLayout.h`: Android/iOS, or `OPENYAMM_TOUCH_LAYOUT=1` on desktop for captures): the
     compartment is one tap target opening the menu ring's pet page (`GameplayMenuRing::openPetOrders`: Defend, Stay,
     Follow, Recall with its cooldown, the pets' faces, Close; pauses as the ring does); `OutdoorMobileButtonPet` (80
     units over Spell, the context popup rises above it): a tap is Attack, a long press the ring; a solo run's frames
     take a tap for the ring. `ANDROID_ACTION_GAPS.md` "The pets' orders".
   - **Gamepad**: Back + D-pad right (`pet_pad_order`): tap Attack, hold (450 ms) Recall; Back + D-pad left
     (`pet_pad_mode`): tap the next of Defend, Stay, Follow, hold the ring. Land and Always Run left the Back layer
     (keyboard only; GAMEPAD.md). The ring lists its plates as pad targets.
   - **Tests**: `tests/PetHudLayoutTests.cpp` (7 cases: widths, fit at both ends, buttons in their wells at each
     style, badges clear of the pillar, solo frames and row, the sweep, a PetCommand slot through a save); scenarios
     `summoner/pet_hud_orders.yml` (compass and grid) and `pet_hud_orders_solo.yml`: a click on each button gives its
     order (step `pet_hud_click`, clicking under the Classic scheme). 2026-12-10: unit suite 3557/3557; summoner 20/20,
     gamepad 3/3, the HUD/touch scenarios (`mm9/touch_pickup_quest_keys`, `portrait_click_not_through_to_world`,
     `mm8_right_click_portrait_item`, `mm8/bank_amount_enter`) 4/4 and rulesets 82/83
     (`maw_solo_multishot_carnage_no_flinch`, known before; `pets_standard_party`, `maw_solo_chaining_arrows` and
     `maw_endless_arena_level` failed once under the load of builds and capture runs and passed alone).
   - **Open points**: Attack's outcome is not asserted headless (its target needs a rendered view, as the key's); the
     aggro mark means "lost HP in the last 3 s" (the HUD keeps each body's last HP), not "a monster targets it"; the
     bond meter (phase 4) has its hook in `renderFaces`; the badges are small (12.4 units, as the mockup) and the
     faces read best on the ring and solo frames; the touch layout was checked on the desktop preview, not on a
     device.
6. **Presentation.** Status: built 2026-12-11 (uncommitted; brief `summoner_implementation/PHASE6_PRESENTATION.md`;
   study `level_generation/ui/summoner_presentation_20261211/`, sounds `level_generation/sounds/summoner_20261211/`,
   both with a README). The spell page and pictures, the tab, the talent icons and the pet HUD art came earlier.
   - **Summon and fade**: a pet's body appearing (summon, catch-up, Recall, map change) shows a summoning circle with
     a short rise of light, a living body removed or a pet dying shows the fade, by kind: Beast amber and teal,
     Fiend red and ember, Swarm small and quick, Greater Summoning large. `spell_auras.yml` kinds `creature_summon`
     and `creature_dismiss` keyed by the summon spell (`SummonerPetLooks::lookSpellId`), played by
     `WorldFxSystem::spawnPetSummonFx` from the world runtimes' `spawnPetBody`/`movePetBody`/`removePetBody` and a
     per-frame `SummonerPetLooks::Tracker` (`showPetLooks`: deaths and wards). Nothing in `SummonerPetRuntime`
     changed.
   - **Own effects** (18 in `summoner_effects()` of `tools/fx/generate_projectile_effects.py`, two Codex textures):
     Ward, Mend, Empower and Spirit Link on the pets, the ward held on a warded pet's body while it lasts
     (`creature_hold` of 145, kept each frame by `showPetLooks`), Swap, Bulwark, Sacrifice and the conjuring in
     `projectiles.yml`; Feeding Frenzy's look on each pet through the new `talents:` map of `spell_auras.yml`
     (`showActorTalentLook`), its own red cast and clip in `FirstPersonViewModel` (was Spell Surge's).
   - **Sounds** 47101-47117 (ElevenLabs, 813 credits charged, 2,952 committed at the docs rate of the 5,000 cap):
     the eleven cast sounds in the spell rows, appear, dismiss, pet death, Recall, bond full, Feeding Frenzy. Pet
     orders play the interface click when given; Attack adds the first living pet's own attack sound at its body.
   - **Class picture** `hud_x2/menus/classes/summoner.png`: the hooded summoner with a wolf and an imp (Codex). No
     other Summoner art was still a copy.
   - **Localization**: `tools/l10n.py` reads the layers' tables; 140 new texts drafted in all eight languages
     (machine translation, review); the pet order Recall has its own context (`trc("pet order", "Recall")`).
   - **Tests**: `tests/SummonerPetLooksTests.cpp`; `EffectDefinitionLoaderTests` counts the new effects, kinds and
     talents. 2026-12-11: unit suite 3572/3573, the failure Swap in `SummonerSpellTests` ("no room to swap", the
     walker-floor check the flying-pets work added); summoner scenarios 25/30, the five failures pet placement and
     flying (`flying_indoor`, `pets_standard_party`, `pets_threats`, `pets_wall`, `spells_standard_solo`) from that
     work in progress, none in the looks.
   - **Open points**: the looks play once, not for Feeding Frenzy's whole 6-10 s. (The catch-up's extra conjuring
     look and Sacrifice's fade under its burst were settled in "Flying and water" below.)

**Flying and water.** Status: built 2026-12-11 (uncommitted; brief `summoner_implementation/PHASE_FLYING.md`; rules in
`devdocs/hotn/CLASSES.md` "How the pet behaves", "Flying and water").
   - **Rules** (`SummonerPetRules`, pure): a pet flies when its monster row flies (`monster_data.txt` Fly is reliable
     for the pool, so `pets.yml` has no `flies:`); `petHomeFootZ` puts a flier at the party's height and a walker on
     the floor under a flying party (`PetActorOrders::ownerAirborne`, `ownerFloorZ`); `petReaches` /
     `pets.yml melee_reach_height: 128` (new key): a walking Beast leaves a threat whose feet are that far above its
     head, Fiends and fliers take it; distances stay horizontal. `advancePetCatchUp`: beyond the leash 4 s, or away
     from its spot (or 384+ on another floor while the party stands) without coming 32 nearer for 4 s, or beyond
     `teleport_distance`: the pet comes beside the party (never on Stay or while it fights).
   - **Runtime** (`SummonerPetRuntime`): `petPlaceBeside` (spawn, Recall, catch-up: a flier in the air, never under a
     ledge; a walker on the party's floor, none over water: it waits); world hook `walkerFloorHeight` (outdoors: no
     floor on a water tile, so Water Walk counts as flying); `petsReachActor` refuses Attack "Your Beast cannot reach
     it" (console, key, replica). Swap: a flier's place keeps a flying party in the air
     (`OutdoorPartyRuntime::teleportFlying`), a walker drops to the floor, refused over water. A pet moved outdoors
     drops its old route and takes the new place as home (`movePetBody`: it ran back along the old route).
   - **Presentation follow-ups (phase 6's notes)**: the catch-up plays only the new circle (old conjuring call gone);
     Sacrifice Ally removes the Beast without its fade (`removePetBody(id, false)`).
   - **Scenario tools**: `summoned_pets` `below_party`, `level_with_party`, `on_floor`; `wait_until: {until: <assert>,
     timeout_runtime_seconds}`; `movement_segment` `flying: true` (start in the air). `pets_standard_party` and
     `pets_standard_solo` wait for the Defend fight (up to 40 s); the solo one clears the map's own Lizardmen first.
   - **Tests**: `tests/SummonerFlyingTests.cpp` (5 cases); scenarios `summoner/flying_follow`, `flying_water`,
     `flying_attack`, `flying_swap`, `flying_indoor` (Fly is refused indoors: a ledge 900 over a floor in 6d01).
     Capture: `build/tmp_summoner_flying/captures/flying_pets_hud_{off,on}.png` (party 450 up, Griffin beside, Pack
     Leader below). 2026-12-11: summoner unit cases 78/78 (full suite 3572/3573 earlier, then a crash in "merged
     continent weather settings", map data loading only); summoner scenarios 26/30; co-op 107/107 plain and 104/107
     over `COOP_LINE="40 10 0"` on an earlier build, the three failures passing on the final build.
   - **Open points**: failing, not from this phase: `pets_wall` (the Queen Cobra targets the Devil through the wall,
     `targeting_party=false`, so the Fiend shoots it), `command_path` (max HP 728), `spells_maw_party` and
     `spells_maw_solo` (pet HP after Mend): numbers and monster AI under calibration. A co-op guest's Swap with a
     flier landed it (fixed in the co-op audit below); indoors there is no flying party, only other floors; the walk
     east from New Sorpigal's start now sticks at x -7168 and climbs an obstacle (without a pet too: map data).
7. **Calibration.** Status: done 2026-12-11 (uncommitted; brief `summoner_implementation/PHASE7_CALIBRATION.md`;
   results `devdocs/maw/solo_sim/SUMMONER_RESULTS.md`, the simulation's extensions in its README, "The Summoner
   calibration").
   - **Before**: MAW's Summoner sat above the strongest classes from Doom up (Madness end 100 % of monsters beaten in
     whole groups against the Dragon's 35 %); its Beast never died (the anchor's armour against the monster hit roll by
     table row level, the anchor growing faster than a hero, Mend healing 40 %). Standard was inside its spread.
   - **After**: inside the MAW class spread at every stage and difficulty, never above the Dragon or the Seraph: strong
     at 10, around or above the median at 50 and 200, the median or below late on Doom to Madness. Party: a Fiend
     Summoner for the Sorcerer within about ±20 % on clear time and damage taken; a Beast Summoner clears 0-50 %
     slower with far less damage taken (taunt); for the Cleric about even. Standard unchanged.
   - **Numbers** (MAW only): `pets.yml` `stat_divisor` 8000 and the MAW ruleset row's new knobs `skill_percent 0.25`,
     `damage_scale 4.2`, `armor_scale 0.1`, `level_scale [[10, 0.7], [50, 0.22], [200, 0.11], [500, 0.05]]`
     (`SummonerPetRulesetRow`, `readRulesetRow`, `computePetNumbers`; `summonerScaling` gives Ward and Mend the same
     row); `MawNumbers` Ward 0.13, Mend 0.2. CLASSES.md updated.
   - **Tests**: `SummonerPetTests` (the MAW row, the level scale, the MAW formula), `SummonerSpellTests` (MAW Ward and
     Mend shares); scenarios `summoner/command_path` (HP bounds), `spells_maw_solo` and `spells_maw_party` (a party
     hit of 2, not 20: the smaller pets died). Validation runs: `devdocs/maw/solo_sim/validation/validate_summoner_*.yml`,
     `standard_fight_*.yml`.
   - **Results (2026-12-11)**: unit 2989/2990 (the crash in "merged continent weather settings", map data loading,
     known before); `summoner/` and `rulesets/` from a private binary copy 105/113: `maw_solo_multishot_carnage_no_flinch`
     (known), `maw_quick_load_warning` (passes alone), `pets_standard_party`, `pets_threats`, `pets_wall` (placement,
     Standard numbers unchanged; failing before this phase), and the three scenarios above, which then failed on the
     numbers and were changed. Their reruns were blocked: another session's always-on layer (`layer.yml` 11:28) does
     not load with the built binaries, and the tree did not compile at 11:40 (`GameApplication.cpp`). Rerun
     `summoner/command_path`, `spells_maw_solo`, `spells_maw_party` once it builds.
   - **Open points**: the monster-versus-pet hit roll uses the monster's table row level against an anchor-sized armour
     (the tuning lives with it; a MAW-level roll would be cleaner); `level_scale` follows `MawBalanceModel`'s growth,
     so a change to the model wants this calibration again; before tuning one of two Beasts stood beside its target
     without landing a blow (pet runtime); headless quick cast cannot pick a target, so the Standard fights measure
     pets only; a lone Standard Beast against three monsters of its level dies in seconds.

**Verification 2026-12-11** (after every layer became always on). The solo harness no longer selects layers
(`activateLayers` and `SOLO_LAYERS` gone; same rows as the calibration for a Knight and two Summoner cases); the
validation scenarios and their generators carry no `layers:` or `summoner` option. Fixes: `pets_wall` (indoors an
actor's target counted as in attack line of sight through walls: `IndoorWorldRuntime` now tests the combat line to the
chosen actor as it does to the party; the threat rule waives the party's sight only for a monster in melee with a pet or
shooting one along a clear line, and sees a monster in the party's sight whatever it targets,
`ActorTargetFacts::partyLineOfSight`, both worlds); `spells_maw_party` (no damage in Follow: one MAW Mend, 0.2 of the
anchor since phase 7, heals 53 of the 90 HP Spirit Link and the test hit took, so the scenario casts it twice);
`maw_solo_talent_targets` and `_indoor` (a 150 % blow sometimes kills a Mercenary Captain outright and a dead one was
not counted as struck: they now assert no living one left unhurt; no pet code involved). Results: unit 3582/3586 (the
four failures old-save tests of the other session's `SaveVersionClassResources = 219`); `summoner/` 30/30;
`rulesets/` 82/83 (`maw_solo_multishot_carnage_no_flinch`, known); co-op 107/107 plain and 107/107 over
`COOP_LINE="40 10 0"`; arcane, turn_based and indoor monster-infighting scenarios 70/70 on the build before.

**Co-op audit 2026-12-11** (brief `summoner_implementation/FOLLOWUP_COOP_AUDIT.md`; `ProtocolVersion` stays 29 and no
save change: two message kinds an older game skips, `WorldLooks` and `BondGains`, a world call `CommandTalents`, and a
tail on the vitals read only when present). Each item has a two-game scenario `tests/scenarios/coop/net_summoner_*.yml`.
- **HUD** (`net_summoner_hud_live`): fixed. The pets' timers and Spirit Link were left out of the whole state as
  vitals but never sent as vitals, so a guest's badge timers, wards and Spirit Link stood still between whole states;
  now `CharacterVitals` carries each pet's HP, ward and timers and each member's Spirit Link (the pets' HP no longer
  sends the whole character in a fight). A guest's records knew no body (`bodyActorId` 0: no hit marks, the ring's
  share wrong): `SummonerPetRuntime` links them on a replica by owner, member and kind (`GameSession` names the
  guest's player). The guest's Attack light stayed on after its target died: a replica ends it when the target is dead
  or gone. Mode, summon cooldowns and Recall's cooldown were already live. Assert `summoned_pets matches_host`. Also
  fixed (from the targeting audit): the host took a guest's Attack target as hostile; it now takes the target as its
  own world has it, so "Your pets fight only enemies" holds for a guest's order too (CO-238).
- **Spells** (`net_summoner_spells_all`, `net_summoner_swap_flier`): all of 145-154 cast by a guest Archsummoner work
  with the guest as owner (Swap moves the guest's party, not the host's). Fixed: a flying guest swapping with its
  Griffin landed, because the host's move order was placed with `teleportParty`; the acting body now carries `flying`
  (`OutdoorWorldRuntime::teleportPartyFlying`) and the guest's game places it in the air.
- **Looks** (`net_summoner_looks`): fixed. Summoning circles and fades, the spells' looks on pets (Ward, Mend,
  Empower, Spirit Link) and the bursts (Bulwark, Swap, Sacrifice, Swarm, Greater Summoning) played in the host's world
  only; the host's world now keeps them (`takeReplicaWorldLooks`) and the guests' replicas play them
  (`playReplicaWorldLook`); a pet's death and its held ward are seen on the body (pose flag `PetWarded`; outdoor
  replicas now run `showPetLooks`). Sounds were already sent with the host's world sounds; a replica's own pet sounds
  are silent. Assert `pet_looks`.
- **Two Summoners** (`net_summoner_two_summoners`): verified with the host and one guest (two guests: CO-237): each
  player's orders reach its own pets, four pets side by side hurt neither party nor each other, and both players' pets
  fight the monsters, which fight both players.
- **Maps** (`net_summoner_maps_and_leaving`, MAW, MM8): verified. The pets travel with both players, survive the
  host's save and load with the guest joined, and come back on a rejoin. Decided: a leaving guest's pets go home with
  its character, as on a map change (the records are saved with the party): the host's world drops their bodies at
  once, the guest's own game calls them beside it, and MAW's reserve stays held while they live.
- **Command talents** (`net_summoner_command_guest`, MAW solo): co-op lets two solo runs play together, so a guest
  can play the Command path. Its passives already reached the pets (the host works the numbers out from the guest's
  talents: `numbers_as_own`). Fixed: a pet's hit in the host's world looked at the host's party only, so Mark Prey,
  Iron Hide and the bond meter did nothing for a guest's pets (`summonerPetHitDamage` now also takes the world's
  guests' parties); the bond the host's world fills goes to the guest's game, whose meter it is (`BondGains`); and
  Feeding Frenzy and Mark Prey used in the guest's game reach the host, which runs the pets
  (`ReplicaWorldCalls::commandTalents`); the guest's meter drained while its pets fought away from it, as its records
  never knew their targets (each pet's target now comes with the vitals, CO-235). Open: CO-236 (Feeding Frenzy's look
  shows in the guest's game only).
- **Turn-based**: cannot happen; a co-op session has no turn-based combat (`coop/no_turn_based.yml`).
- **Latency** (`net_summoner_slow_line`, 120 ms with jitter): verified; one cast or order is one pet, one look, one
  cooldown. No client prediction was added.
- **Tests** (one private build, 16:26): co-op 115/115 plain and 115/115 over `COOP_LINE="40 10 0"`; `summoner/`
  39/40 (`spells_standard_solo`, step 15's Spirit Link hurt, fails one run in three on the same binary); unit
  3599/3599; runtime 156/157 (party creation's class list, the advanced classes' work).

**School enchantments 2026-12-11** (brief `summoner_implementation/FOLLOWUP_SCHOOL_ENCHANTS.md`). Rings and amulets
"of Summoning" and "of Arcane Magic" drop, sell and roll as "of Fire Magic" does (Ring 10, Amul 10, value 2000,
level D: treasure levels 5 and 6, MAW pools 5 and 6 and the Eye of Void's add-a-special, no class filter).
- **Ids**: Standard 74 (Arcane) and 75 (Summoning), appended after "of Sparking" in `special_item_enchants.txt`; MAW
  81 and 82, after its class specials 74-80, in `rulesets/maw/content/special_item_enchants_schools_patch.txt` (its
  `ruleset.yml` entry below the hand-written specials). `tools/maw/generate_ruleset_patches.py` takes MAW's rows
  from 77 whole (`maw_keys`), so a regeneration keeps the class specials over the engine's new rows; the patch and
  its REPORT line regenerated (195 cells). Next free: 76 Standard, 83 MAW (ADVANCED_CLASSES_IMPLEMENTATION.md
  "Coordination").
- **Effect**: `SpecialItemEnchantKind::ArcaneMagic` / `SummoningMagic` (`parseSpecialEnchantKind`): Standard adds
  half the trained skill (`addHalfLearnedSkillBonus`, "ArcaneMagic", "Summoning"); MAW's `applyMawSpecial` item power
  / 4 + 5 at most the trained skill (`addCappedSkillBonus`), inspect line "Arcane Magic Skill +N" / "Summoning Skill
  +N". Every Arcane and Summoning number already read the skill with its item bonus (`resolveSpellSkill`,
  `summoningSkillLevel`, MAW `skillLevel`): none needed a fix. Trained-only on purpose: which spells a Summoner knows,
  the pet HUD's mastery, solo talents' base level. Pets out take the new skill at the runtime's next check (1 s).
- **Texts**: three engine texts (the two suffixes, "Summoning Skill +{amount}"), drafts in all eight languages.
- **Tests**: unit `SchoolEnchantTests` (rows, Standard and MAW bonus and cap, inspect lines, Magic Arrow damage and a
  Beast's HP and blow rising in both rulesets, Standard random rings and amulets at levels 5 and 6 rolling them within
  a third of Fire's count), `RulesetTests` (MAW's composed 81 and 82, MAW's pick at pools 5 and 6), `RulesSeamTests`
  (the table now ends at 75). Scenario step `member_state` gained `skill_level_min`/`max` (trained plus bonuses).
  Scenarios `arcane/standard_school_enchant`, `arcane/maw_school_enchant` (Arcane Mark 600 s, then 900 and 1200 s),
  `summoner/standard_school_enchant`, `summoner/maw_school_enchant` (the Beast 131 to 136 HP, MAW 162 to 166).
- **Results**: unit 3594/3597 (the advanced classes' Fury and Runes caps, the co-op Summoning merge: other sessions'
  work in progress); `arcane/` and `summoner/` 78/83 from a private binary: `standard_/maw_arcane_books` and
  `standard_/maw_power_draw` fail on the user's `unlimited_mana` setting, `summoner/aggro_indoor` on monster
  targeting (the targeting audit's); item scenarios (tag `items`, `special` or `roll_level` steps, MAW loot and
  crafting) 22/23 (`maw_solo_multishot_carnage_no_flinch`, known).

**Targeting audit 2026-12-11** (brief `summoner_implementation/FOLLOWUP_TARGETING_AUDIT.md`; the settled rules are
CLASSES.md "Monsters and pets"; scenarios `tests/scenarios/summoner/aggro_*.yml`).
- **Nearest, notice, walls** (`aggro_outdoor`, `aggro_indoor`): verified outdoors. Fixed indoors: a monster took a
  pet it could reach only round a wall (the portal detection by which it tracks a party it has detected); a pet is now
  noticed along a clear combat line, as outdoors, unless it hit the monster or its Bulwark names it.
- **Taunt and Bulwark** (`aggro_outdoor`, unit `SummonerPetTests`): fixed. Bulwark ranked with a plain taunt, so a
  monster under one Beast's Bulwark could take a nearer taunting Beast; `petTargetRank` (Bulwark, taunt, nearest)
  orders both worlds' choice. The Fiend draws no one and is fought when nearest. Boss half time: `SummonerSpellTests`.
- **A pet gone** (`aggro_outdoor`, `aggro_indoor`, `aggro_turn_based`): verified for death, Recall and Swap (the
  next step's target). A monster fighting a pet forgets the party as when it loses sight of it, so it then takes the
  party only within its notice range (engine rule, unchanged).
- **Relations and towns** (`aggro_town`, unit): fixed. Outdoors a pet kept its own row's factions, so peaceful archers,
  soldiers and peasants (who hate Devils) fought a Fiend and a map's relation rows reached pets, unlike indoors;
  `GameplayActorService::resolvePetTargetPolicy` now decides pet against monster in both worlds (a monster fights a pet
  when hostile to the party or berserk). Attack on a non-hostile actor is refused ("Your pets fight only enemies",
  key, console), never redirected to another enemy (the key did). Decided: pets never hit a peaceful monster, so they
  never turn a town; the party still can.
- **Friendly fire** (`aggro_friendly_fire`, `aggro_friendly_fire_maw`, unit): fixed. Under Standard the party's
  blows, missiles and blasts hurt pets and turned them hostile, and its missiles stopped on them;
  `CombatRules::harmsPets` (Standard never, MAW the friendly-fire preference): when false, blows do nothing, missiles
  and blasts pass
  (`friendlyToProjectileSource` now also for party missiles); when true they hurt without turning the pet.
  `damage_actor` gained `by: monster` (`debugDamageActorUnattributed`) for scenarios that hurt pets under Standard.
- **Kills** (`aggro_kill_credit`): fixed. A pet's kill paid experience and dropped loot but was not marked the party's
  (statistics, bounties, `MonsterKilled` by party, MAW map progress): `killedByParty` outdoors, `markPetKill` indoors,
  and `rewardRulesetMapProgress` after a pet's kill.
- **Turn-based** (`aggro_turn_based`): verified; same choice, the pet queued after its summoner and gone at its death.
- **Results** (private binaries): the seven `aggro_*` pass (`aggro_outdoor` 4/4 repeats); unit 3595/3598 (the
  advanced classes' caps and `pets.yml` pools: other sessions' work in progress); `summoner/` 36/39 (`command_path`,
  `maw_school_enchant` and `spells_maw_solo` on the pets' numbers being retuned in `pets.yml` meanwhile);
  `turn_based/` 14/14; `rulesets/` 82/83 (`maw_solo_multishot_carnage_no_flinch`, known; `_cooldown_per_hit` failed
  once under six parallel runs, passed alone); co-op `net_summoner_looks` and `_hud_live` pass.
- **Open**: an MM9 monster holding a target is offered only that one, so taunt and Bulwark do not reach it; the co-op
  host does not check a guest's Attack target is hostile (co-op files, not touched); the new text awaits
  `tools/l10n.py`. Two co-op scenarios (`net_summoner_looks`, `net_summoner_hud_live`) now hurt pets `by: monster`.
- **2026-12-15, #176.** A wisp could attack a monster outside the party's full AI range or in another room while
  the monster had no chance to choose a target. A party ally's visible opponent now gets full AI on the next step
  without detecting the party. Player summons also skip street dialogue. Covered by `mm6/wisp_retaliation` and
  `mm6/wisp_no_dialogue`.

**Calibration v2 2026-12-11** (brief `summoner_implementation/FOLLOWUP_CALIBRATION_V2.md`; results and decisions
`devdocs/maw/solo_sim/SUMMONER_RESULTS.md`, page https://claude.ai/artifact/SJysKXQxU7R77dgn33Ex3P).
- **Power unit**: `realfight.py` and `sim.py` scaled the harness's per-100-tick rates by ticks/60 (MAW sync
  `630c7712a7`), so bows and spells read 1.67× too strong; now each harness row states its unit
  (`power_unit_ticks`) and `scripts/power_unit.py` converts and checks it against the resolver (README "The power
  unit"). Class spread: medians 0-2 points, lows up to 9 lower, slow builds up to 1.9× slower; the reference party
  9-47 % slower, so phase 7's party numbers were too strong.
- **Rules**: `mastery_resistance` in pets.yml (Standard E 10 / M 20 / GM 30, MAW 20 / 40 / 60) on every resistance
  of the pet's row, never to immunity, against monsters' blows (`petBodyResistance`, both world runtimes), shown in the
  inspect panel (`petResistanceBonus`); a monster's hit roll on a pet at the summoner's level in both rulesets
  (`petArmorRollLevel`; `PetBodyNumbers::setsRulesetFacts` keeps Standard's ruleset facts empty).
- **Numbers**: MAW `damage_scale` 3.0, `kind_damage_share: {fiend: 0.45}` (new knob), `level_scale` 0.3 at 10 and
  0.10 at 200, `extra_summoner_share: 0.4` (new: `partySummonerCount`, `PetScalingInput::summoners`,
  `SummonerPetRulesetRow::summonerShare`); Standard `level_scale [[30, 1.0], [60, 0.65]]`.
- **Where it landed**: MAW solo inside the spread on groups beaten everywhere, never above the Dragon or the Seraph
  (weak at level 10 on Doom to Madness; Doom 10 clear speed the slowest); in the party from 200 up a Fiend Summoner
  0.87-1.15 of the time with 1.00-1.42 of the damage, a Beast Summoner 1.07-1.38 and far safer, Beast and Fiend
  0.94-1.21, two and three Summoners at most 12 % faster and safer; Standard inside its spread at 10/30/60.
- **Tests**: unit `SummonerPetTests.cpp` (mastery resistance and hit roll, stacking, MAW's Fiend share, Standard's
  level scale); scenario `summoner/maw_two_summoners.yml` (new); bounds moved in `maw_school_enchant` (100 / 102),
  `command_path` (625 / 719) and `spells_maw_solo` (a 10 HP hurt Mend makes good). Unit 3599/3599; `summoner/` 40/40
  and `rulesets/` 81/83 from a private binary (`maw_solo_multishot_carnage_no_flinch`, known;
  `maw_solo_chaining_arrows` fails on its arrow leap, outside the Summoner files, others' projectile work in progress).
