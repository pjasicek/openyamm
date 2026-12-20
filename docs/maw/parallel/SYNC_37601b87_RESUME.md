# MAW sync 37601b87: resume plan (2026-12-06)

The user asked on 2026-12-06 to resume and finish the sync paused on 12-05. Read
[SYNC_37601b87_BRIEF.md](SYNC_37601b87_BRIEF.md) first: its rules, build and test steps still hold. Rows and user
decisions are in [UPSTREAM_SYNC_37601b87.md](../UPSTREAM_SYNC_37601b87.md).

## State found on 2026-12-06

Nothing has been committed since the pause; every wave-1 edit is uncommitted in the shared tree (about 50 files). No
row has been verified. What the tree shows per area:

- **Combat and model** (`build-maw-a`): B2 (`mawLegendaryDamageTakenStack`), B4 (enchant crit from the hit's own
  draw), B5/B6/B8/B9 (`MawBalanceModel`, `difficulty.yml`, `balance_golden.csv` regenerated, `harness.lua`), B7
  (`mawMonsterResistanceHealthFactor`, kill experience divides it out), B10 (`delay / 100`), B11
  (`turnBasedMinimumRecoveryTicks`), K1, K2 (`mawMostHurtMember`), K3 (`reviveRecoverySeconds`, called from
  `Party.cpp`) have code. **B1** is half done: `mawCarnageShare`, `carnageTargets` on `MonsterDamageHit` and
  `PartyMissileSource`, and the impact count in the world runtimes exist; the agent stopped while editing the indoor
  world's target count. **I1** (legendary 36) is not started (`MawLegendaryAffixCount` is still 25), nor is **I2**'s
  text verified, nor **O3**. `mawmodel.py` has not been updated for B5/B6/B8/B9. No test file yet.
- **Austerity spells** (`build-maw-b`): F (focus helpers in `MawClassRules`, `MawSpellFormulas`, `texts.yml`
  variants), C1 (`fireSpikeReplacesOldest`, both worlds), C2, C3 (`mawMassDistortionShare`, cost, recovery, tooltip),
  C5 (Shared Life) have code. `tests/MawSync37601b87SpellTests.cpp` (13 cases) did not compile because
  `OutdoorWorldRuntime.h` used `GameplayMinimapLineState` without including its header; fixed on 12-06.
- **Economy and items** (`build-maw-c`): E1/E2 (`shopServicePrice`, `shopSellPrice`, `HouseServiceRuntime`), P1/P2
  (`grantAusterityMastery`), P4, C6 (`mawBareHandedMultiplier`), I3/I4 (crafting odds), I6 (`crafting.yml`), I7
  (Endless Potion pouch), K4 (DEVIATIONS 18 and 35 rewritten) have code. `generate_ruleset_patches.py` has
  `MAW_COMMIT = "37601b87"`; whether the patches were regenerated is unknown. `tests/MawSync37601b87EconomyTests.cpp`
  (11 cases).

Full unit suite on 12-06 (private link of `build/`): 6 failing cases, all MAW combat and balance (Carnage bows, MAW
healing potions, hit chances and monster hits on the Champion, Blaster Shotgun, challenge-mode balance model, the
fire enchantment spec example). They match wave 1's unfinished combat and model work.

Unrelated uncommitted change in the same files: issue #82 (quest items with a price, flag `QuestItem` in
`items.txt`) edited `ItemRules.cpp`/`.h`, `WorldItemShape.*` and two tests. Keep it.

## Plan

1. **Wave 1 finish**, three agents in parallel, same areas and build trees as before. Each first audits its rows
   against MAW and the diff, then finishes, tests and reports.
2. **Wave 2**, three agents in parallel:
   - A: Ascension formula (A1-A6) and the Shaman in Austerity (C7), which share `mawCasterSpellDice`/`mawAscension`;
     one golden-file regeneration for A5.
   - B: old chance-based crowd control in Austerity (C8).
   - C: repair and identify by skill rolls (E4, E5), **SaveVersion 208**.
3. **Wave 3**, one agent: Spellstrike (S1-S7) with the hold-back key (P3). P3's saved bool goes into SaveVersion 208
   as well (nothing has shipped between), not a new version.
4. Coordinator after each wave: build `build/`, the whole unit suite in shards, all ruleset scenarios, merge the
   reports into the sync doc's rows. The melee school (M) waits, by the user's decision.

## Wave 1 results

- **Austerity spells (done 2026-12-06):** F1-F6, C1, C2, C3, C5 ported and checked against MAW; F7 nothing to port.
  New today: equal dice add the caster's own top value per point in every MAW mode (MAW 797cbc04; Fire Bolt at
  Ascension 0 now adds 1 per point, not 2); a focused caster's Immolation text says "no dice" and shows the cast cost
  (DEVIATIONS 143 note). Tests: `MawSync37601b87SpellTests.cpp` (14 cases) and the outdoor Fire Spike case in
  `MawSync37601b87SpellRuntimeTests.cpp` (`openyamm_runtime_tests`). Unit suite in `build-maw-b`: 0 failures of 3391.
  Scenarios: 77/81; `combat_log`, `maw_dragon_push`, `maw_difficulty_change` and
  `maw_solo_multishot_carnage_no_flinch` fail, none casts a spell (monster HP B7 / Carnage B1, combat area). Open: does
  the F5 Immolation refusal apply to scrolls in MAW?
- **Combat and model (done 2026-12-06):** B1-B11, K1-K3, I1, I2, O3 ported or verified. B1 counts the struck monster
  plus our area-impact list (DEVIATIONS 210). I1: `MawLegendaryAffixCount` 26, `items.yml` line edited by hand (its
  generator needs a `/tmp` folder that is gone), `legendary_affixes.yml`. O3: `GameplayCombatController` counts
  distinct monsters for spells and Carnage; Standard unchanged. Tests: `MawSync37601b87CombatTests.cpp` (12 cases).
  Expectations moved by MAW: `MawGapTests` Carnage (96daa328), `MawPotionTests` pool 1896→1764, Champion hit chances
  and monster hits, `MawSpecExampleTests` weapon/enchant/Fire Aura (499a0c56, aecde600), `difficulty.yml`
  `relative_to_maw` recomputed from the golden file, `maw_difficulty_change.yml` Hell HP 68→61, Easy 22→21. Unit
  suite: 1 order-dependent failure ("extended mastery teacher topic uses mapped description text" after RulesetTests'
  MAW global events case: MAW skill names left in a shared table). Scenarios 80/81:
  `maw_solo_multishot_carnage_no_flinch` line 54, a Tree placed 240 units east at spawn. Both to check against HEAD.
  Language pass needed for legendary 36 and the Carnage text.
- **Economy and items (done 2026-12-06):** E1, E2, P1, P2, P4, C6, I3, I4, I6, I7, K4 ported; E3, I5 nothing to port.
  C6 fixed today: the bare-hand bonus multiplies only the item row, then Might is added (`zzzzzzMaw_Unarmed.lua:30-38`).
  Generator at 37601b87 produces identical patches (only REPORT.md's commit line). Tests:
  `MawSync37601b87EconomyTests.cpp`. Open: Austerity shop prices also apply in vendor-profile houses, where MAW limits
  them to shop types 1-4 (user to decide); existing saves keep an Endless Potion in the crafting pouch until the 208
  migration (wave 2).

## Coordinator integration after wave 1 (2026-12-06)

- `build/` builds the merged tree. Two old test-isolation bugs surfaced under the new shard order and were fixed:
  `GameDataLoader` now unbinds its solo talent table when destroyed (a test's local loader left `soloTalentTable()`
  dangling: SIGSEGV in "A dragon's bite gives spell points..."), and the two MAW-loading cases in `RulesetTests.cpp`
  restore Standard's skill display names (MAW's "Ascension" leaked into "extended mastery teacher topic uses mapped
  description text").
- Wave 2 started: E4/E5 (SaveVersion 208, with the Endless Potion migration) in `build-maw-d`. A/C7 and C8 wait until
  openyamm-38 hands back MawSpellRules.cpp, MawSpellFormulas.cpp and texts.yml (GitHub issues #74, #57, #60).
- Merged-tree check (build/): unit suite 1 failure, openyamm-38's own in-progress test "MAW stat auras raise the stats
  again after a load (issue #74)". Scenarios 77/81: `maw_solo_multishot_carnage_no_flinch` fails identically at HEAD
  (dc51d5153c, checked in the code-only worktree /home/pjasicek/github/OpenYAMM-headcheck, cook off): predates the
  sync. `maw_solo_talent_targets` passes alone (2/2), fails only under 8-way load. `combat_log` and `maw_dragon_push`
  ("died on attack N; use a sturdier target") went back to the combat agent.
- `combat_log` and `maw_dragon_push` fixed in the scenarios only (MAW's intended lower monster HP, B5/B7/B8): a Swift
  Ruby Dragon instead of the Swift Chaos Overlord; an Adamantite Mercenary Captain with `accuracy: 500`. 6/6 runs each.
- openyamm-38 finished its MAW edits (2026-12-06): Blind (102) in `mawCrowdControlSpell` (#60, DEVIATIONS 211), stat
  auras refresh after a load (#74, `updateAuras`), Meditation text (#57).
- Wave 2 running: E4/E5 (`build-maw-d`), A1-A6 + C7 (`build-maw-a`), C8 (`build-maw-b`).

## Wave 2 results

- **Ascension formula and Shaman (done 2026-12-06):** A1-A5 and C7 ported, A6 nothing to port. One struct
  `MawAusteritySpellFormula` (MawCombatFormulas); `mawCasterSpellDice` checks focus first, then Austerity. Shaman in
  Austerity: `MawShamanAusterity` constants and helpers in MawClassRules (Fire part, Earth multiplier after Spirit,
  Water flat cut, damage spells read Learning only, costs, HP per level -1, Dagger capped at Expert); texts under the
  class-line key `class_skills.shaman_austerity` (a variant cannot override a class line's text); an "In Austerity"
  paragraph in `content/class_patch.txt`. Golden file regenerated: only the `aust_*` `spell_power` column moved;
  `relative_to_maw` unchanged. DEVIATIONS 199 now excludes Austerity. Tests: `MawSync37601b87AscensionTests.cpp` (8
  cases; Fire Bolt at A20 x1.5382). Unit suite 0 failures; scenarios: only the two known ones. Language pass needed
  for the Shaman texts and the class paragraph.
- **Old crowd control (done 2026-12-06):** C8 ported for Austerity: old chance (15 % floor except Stun, doubled on
  bosses, Unstoppable immune), flat durations (2 x old game minutes in seconds), Stun keeps the engine length, no
  diminishing returns, old mana by difficulty, normal-path recovery, Austerity tooltips (texts.yml variants for 13
  spells). `CrowdControlCast::tableLevel` added (Standard path untouched). Blind (102, added by openyamm-38): MAW's
  old code has none; Austerity treats it like old Enslave (0.07 per point, 8 s flat), table mana and recovery
  (DEVIATIONS 211 note). Notes on DEVIATIONS 19, 59, 188, 189. Tests: `MawSync37601b87CrowdControlTests.cpp` (7
  cases). Open: artifact on-hit Slow passes no resistance or table level (every mode, predates the sync).
- `maw_solo_vanguard`: 55 % HP at HEAD, 56-66 % after the sync against a 65 % limit (monsters hit softer, 499a0c56);
  both phases now run 8 seconds instead of 6.
- **Repair and identify (done 2026-12-06):** E4, E5 ported, E6 nothing to port. **SaveVersion 208**
  (`SaveVersionMawRepairIdentify`): `ItemRulesetFields` gains failedRepairs and failedIdentifies (u8, at the block's
  end); `SaveVersionMawEndlessPotionInAlchemyPouch = 208` runs `movePouchItemsToTheirPouches()` on older saves. Per
  elapsed tick rolls with `RandomDomain::RepairIdentify` (22); every bag and the pouches roll (MAW: the open bag only;
  DEVIATIONS 212). Austerity refuses click identify/repair in the bags (`ItemRules::skillClicksRepairAndIdentify`);
  one identify try outside the bags (`identifyOutsideBags`). Tests: `MawSync37601b87RepairIdentifyTests.cpp` (8) and
  `...RepairIdentifyRuntimeTests.cpp` (1). Open for the user: every bag or only the open one; the right-click "Identify
  Failed" speech in Austerity every time (MAW's literal behaviour).
- Wave 3 started: S1-S7 + P3 (`build-maw-c`); P3's bool goes under SaveVersion 208
  (`SaveVersionMawHoldBackMasteries = 208`, end of `writeValue(CharacterRulesetState)`).
- Merged-tree check after wave 2 (build/): unit suite 0 failures; scenarios 80/81, only the HEAD failure
  `maw_solo_multishot_carnage_no_flinch`. `maw_solo_vanguard` 5/5: 38-44 % HP without the talent (limit 65), 81-88 %
  with it (limit 70).

## Wave 3 results

- **Spellstrike and the hold-back key (done 2026-12-06):** S1-S7 and P3 ported, Austerity only. Stage
  `spellstrike-weapon` after `carnage-share`, before `resistance` (`spellstrikeWeaponDamage`); both worlds pass the
  party, caster index and edge distance (3 sites each). Mass Distortion takes the part as MAW does (DEVIATIONS 213:
  in real HP). Hits without a caster (Fire Spike traps, Immolation ticks) get none (214); heal edge cases (215).
  Channeled heal after the class hit effects; status lines split spell/weapon and heals. S6's Skill Points text is
  built with `Engine::tr` in `MawSkillRules::statTooltip` (the stats section of texts.yml has no variants). P3:
  `CharacterRulesetState::holdDivisorMasteries`, `SaveVersionMawHoldBackMasteries = 208`, key
  `KeyboardAction::HoldBackMasteries` (default H, on the Stats/Skills page, blocks History there like Mana Shield's
  M), settings entry `hold_back_masteries`. Tests: `MawSync37601b87SpellstrikeTests.cpp` (10) and
  `...SpellstrikeRuntimeTests.cpp` (2). `maw_solo_chaining_arrows` flaked once under 8-way load.
