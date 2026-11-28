# Lane KI2: the implants redesign (DECISIONS H-91)

Owner: a Claude agent of the Hesper program, orchestrated by the main session. Spec (binding):
`concept/implants_ui/REDESIGN_20261126.md`, its last section included (the user's final Adrenaline Gland numbers and
the held key). Supersedes H-83's three stages and every mastery line (lanes/KI.md, EVOLUTION_DRAFT.md).

## State

2026-11-26 phase 1 done (09:xx); phase 2 under way (10:00 on): built, installed, tested (results below).

**Incident 1, fixed:** at 09:20 something copied `world/events/common/hesper_common.lua` and `hesper_crown.lua` from
`world/` into the shared root while they held this lane's H-91 edits; restored in `world/` and the root (byte-identical)
within minutes, and the H-91 Hesper data was staged as patches from then on (`lanes/KI2/staged/`).

**Incident 2, fixed:** the private root's `engine` is a symlink to `output/hesper_hive/W/engine_package`, so my first
write of the MAW `balance.yml` into the private root went into the shared one (about a minute, 09:58; the file was
still readable by every binary, only MAW's evolve factor read 3 instead of 1.6). Restored; the private root
(`output/hesper_hive/KI2/proot`) now has its own hard-linked `engine` copy.

**Install gap (the orchestrator's brief):** build-hesper was rebuilt at 10:03 with the H-91 reader before the data was
installed, so the shared root loaded no map until the install at about 10:15 (V-O's Kreegfall and Vharakesh loads
failed with "implants table has no 'effect' column"). Lesson: stage the data install to land within a minute of the
binary that needs it.

## Phase 2 results

- `-fsyntax-only` with `build/compile_commands.json` over all 26 changed translation units (game, tests): all clean
  (the build/ tree compiles with these headers; `tests/HeldKeyRepeatTests.cpp` is new, built in build-hesper).
- build-hesper (`tools/slot.sh 24`, -j16): openyamm 10:03, openyamm_unit_tests and openyamm_runtime_tests 10:08. The
  held-key cases moved to `tests/HeldKeyRepeatTests.cpp` in openyamm_runtime_tests (`tests/CMakeLists.txt` one line):
  GameplayActionController is not linked into the unit tests. Binary snapshot `output/hesper_hive/KI2/bin/openyamm`.
- Unit tests: implants 20/20 cases (1731 assertions); full suite **3245/3245**. Runtime: held key 1/1; full runtime
  suite 124/128: the 4 failures are not implant code: "HUD text colour codes ...", "New Sorpigal temple braziers ...",
  "party creation offers all starting characters with continent-specific caster classes" (fail alone too) and "party
  creation race card groups ..." (passes alone, fails in the full run: order-dependent). For the orchestrator to route.
- Private root (`KI2/proot`, patches applied to a copy of `world/` in `output/hesper_hive/KI2/world`): Kreegfall load
  passed. Then the patches went into `world/` (clean), `build.py` installed into `output/hesper_hive/root`; shared root
  headless Kreegfall and Vharakesh loads pass; windowed minimized Vharakesh (40 s): scene loaded, no "load failed".
- Scenarios (`output/hesper_hive/KI2/run.sh`, KI2 binary, shared root), now in the project's `tests/`: ki2_evolution,
  ki2_archive, ki2_effects, ki_implants, ki_evolution, ki_kinetic_coil (+55 % and +110 % arrows still hit outdoors and
  indoors), ki_boss_credit_d11: all pass. `tests/ki_meteor_lattice.yml` retired (it tested the removed Master line;
  its MAW rewrite is inconclusive, the burn kills the plain member). Fixes on the way: the Archive's `evt.GiveItem`
  items never reach the bags in a headless `lua_event` (KI granted them by hand; the scenarios now check the lectern's
  four keys and grant them); hit-rate floors lowered for an unarmed Cleric.
- **Harness finding:** in scenario frames the party's recovery step runs twice (the world update's party step and
  `ScenarioRuntimeDriver`'s own `updateRecovery`, `ScenarioRuntimeDriver.cpp:4815`): Berserker's drain and Siphoner's
  payout ran at exactly 2x in `ki2_effects` (unit tests show the game's rate per call is exact). The scenario bounds
  allow 1x-2x; regeneration and recovery in scenarios likely run double too. Not changed (other lanes rely on the
  harness); for the orchestrator.
- Parity (`output/hesper_hive/KI2/parity.sh`, KI's MM7/Xeen tours, assets_dev): all 27 captures identical to KI's
  BEFORE (HEAD binary), `captures/parity.txt`.
- Release scenarios (`output/hesper_hive/KI2/release.sh`, assets_dev, as CI): **16/16 pass**, the turn-based ones
  included (held keys there unchanged); `tests/scenarios/implants_hidden_without_hesper.yml` (MM7, no Hesper) passes.
- Text polish (orchestrator, 11:0x): values one decimal at most (`implantPercentText`, a half rounds up past float
  error: -29.05 -> "-29.1"), base and per-level rates three significant digits (`implantRateText`), a no-break space
  before every "%" in the implant texts, "every attribute except Speed". `engine/FontAsset.cpp`
  `FontAtlas::glyphIndex` draws U+00A0 as a space (every font; `Utf8::wrap` already never breaks there). Unit tests
  20/20 implant cases; shared-root Kreegfall load passes; templates re-extracted.
- No colour circles (the user, via the orchestrator, 11:1x): the implants view draws one plain brass rim for open and
  fitted sockets, no glow behind a fitted one, no stage tint (the stage shows in the name and the popup). Art: KU's
  `concept/implants_ui/tools/ku_art.py final` makes the open rim without its ember line; `obsidian_implant_socket_glow`
  and `_filled` deleted from assets_source, assets_dev, `W/engine_package` and `assets_cooked/android` (the Android
  `obsidian_implant_socket_open.oytex` still has the old ember line until the next Android cook, which runs only on
  request). Code: the glow pass, `StageRimAbgr`, `SocketView::stage` and `GameplayUiRuntime::itemIconAccentAbgr` (its
  only user) removed; `character.yml` note updated. No-break spaces keep "(4 % + 0.4 % per level)" and "(counts up to
  50)" whole. Rebuilt; implant tests 20/20; shared-root Kreegfall load passes.
- `tools/l10n.py extract` re-run; `check`: 11 problems, all font coverage of other languages (not this lane).
- Review captures (helper agent, `output/hesper_hive/review/implants/ki2/`, `run_ki2.sh`, `tours/ki2_*.yml`): first run
  found the Adrenaline Gland popup at its height limit (description cut, qps "Your Implants" on the divider), per cents
  rounded to two decimals, no minus on a cost's growth, and the skill popup's "Normal:" line. Fixed (10:5x rebuild):
  one line per part with its growth, Stage II's parts on one line, "Your Implants: n (counts up to 50)", three
  decimals, the Normal column of skill_des empty (the body says every level opens all six sockets). Re-captured: all
  28 inspects whole. The root's engine package hard-links assets_dev's tables, and my temp-and-rename of
  skill_des.txt left the root with the old inode until `build.py` re-linked it (10:5x).

## What changed

Engine (live in the tree; untested until phase 2):

- Data model, `game/tables/ItemTable.h:88` `ImplantEffect` (13 kinds: IntellectPersonality, BerserkDamage, Converter,
  MaxHealth, MaxSpellPoints, AllStats, Siphon, Recovery, FireResistance, ArmorClass, Reflect, ProjectileSpeed,
  Accuracy), `ImplantShare` (base and per level per stage), `:198` `ImplantComponent` (Standard and MAW shares, `except`
  stats), `ImplantDefinition` (socket, parts, stage II kills, sound). Helpers `implantStage` (1-2),
  `implantEffectPercent` (base + per level x min(level, 50)), `implantEffectText` (`ItemTable.cpp:134`, all through
  `Engine::tr` with `{percent}`), `implantShareOf` (rounded down, signed), `implantRecoveryCut`/`implantRecoveryFactor`
  (product of (1 - share), at least 1/30), `implantConverterChanges` (tie: Might, Intellect, Personality, Endurance,
  Accuracy, Speed, Luck). Removed: `scaledContentEffect`, `implantStagedLevel`, `ContentEffectColumnCount`, the seven
  implant-only `item_effects` columns (`recovery_pct` ... `reflect_pct`) and the flags HalfBurnDamage, NoKnockback,
  (Spell)RegenerationDoubledWhenCalm, LeechSpells, ReflectDoubleDamage, ReflectSpells, MonsterRadar<n>, Fearsome:<f>.
- Loader `ItemTable.cpp:1249` `loadImplantRows`: columns by header name, one row per part, `maw_` cells default to
  Standard's, only all_stats/max_health/max_sp may be negative, `except` only on all_stats, an item's rows must agree.
- Application, `game/party/Party.cpp:72` `fittedImplants` (rules' values via `SkillRules::implantShare`), `:149`
  `applyImplantStats` (order: Converter first, then every other stat share on the converted totals, added together),
  `:199` `applyImplantResources` (max HP/SP share of the effective maximum); called in the rebuild's last member loop
  (`:10058`) after the class stat bonuses and after `applyResourceBonuses`. Armour class and fire resistance are applied
  in `GameMechanics::buildCharacterSheetSummary` (`GameMechanics.cpp:2561`, `:2611`), so Standard and MAW sheets and
  combat read them.
- Recovery: one time factor per member (`Character::implantRecoveryFactor`, `Party.h:250` block) applied in
  `Party::applyRecoveryToMember` (`Party.cpp:8777`): every recovery time and whichever floor it holds (melee 30, bow/
  wand, energy gun, blaster setting, spells). Turn-based: `TurnBasedCombatRuntime::applyPlayerAction`
  (`TurnBasedCombatRuntime.cpp:792`) multiplies the action's ticks and the 30-tick floor (never below 1 tick), wearer
  only. The old rate bonus (`recoveryPercentBonus`) is gone.
- Berserker's Seed: `Party::implantMeleeReachCheckDue` (`Party.cpp:2208`; every 0.25 s, only while a member wears one),
  `partyHasHostileInMeleeReach` (`PartyHostileAlert.cpp:105`, edge distance 407.2, any live hostile), asked from
  `GameSession.cpp:2143` (replaces the calm-regeneration hook). Damage bonus while `implantBerserkActive`: weapon
  profile (`GameMechanics.cpp:2835`) and spells (`PartySpellSystem.cpp:922`). Drain in `Party::updateImplantTimers`
  (`:2259`): 5 % of max HP and SP per second, never below 1 HP, SP to 0; real seconds via `updateRecovery`, one second
  per turn via `GameplayController.cpp:126`.
- Siphoner: `Party::addImplantSiphon` (`:2246`) from the melee hit (`GameplayActionController.cpp:1975`) and every party
  projectile/spell impact (`GameplayCombatController.cpp:1929`); paid evenly over 2 s as HP and as SP. Runtime only.
- Mirror Carapace: physical missiles only, a real per-cent roll, no cap, no double damage
  (`GameplayCombatController.cpp:2111`). Kinetic Coil: no cap (`implantProjectileSpeedMultiplier`).
- No masteries: `Character::implantSocketOpen` opens all six at level 1; `ImplantSocketMastery` removed
  (`ImplantSocket.h`); `ClassSkillTable::getClassCap` gives Normal for Implants (`ClassSkillTable.cpp:359`);
  `SkillRules::implantEffectLevel` (`SkillRules.cpp:90`) is min(level + item bonus, 50) in every ruleset (MAW's
  override removed); `MawSkillRules::implantShare` (`MawSkillRules.cpp:1654`) picks the `maw_` values; MAW balance keeps
  only `implants.evolve_factor` (default 3, `MawMonsterLevels.h:51`).
- Removed with the mastery lines: `Party::implantMonsterRadarRange/implantFearsomeLevels/resistsKnockback/
  wantsNoHostileNear/setNoHostileNear`, `implantLeechHeal`, heal-on-kill, the floor-burn halving, the minimap radar
  (`GameplayMinimapState::monsterRadarRange`, both runtimes' minimap functions, `GameplayUiRenderer.cpp`), fear
  (`MonsterTable::fearsPartyImplants`, both AI facts builders), knockback (both runtimes), Lua
  `evt.MasteryRequiredLevel` and `evt.PartyMemberHasEffectFlag` (both unshipped; `MULTIPLAYER_EVENT_SWEEP.md` row
  dropped).
- UI: inspect popup (`GameplayPartyOverlayRenderer.cpp:6591` area) lists each part now, its growth, "Implants count up
  to level 50", kills to II or "Fully evolved", Stage II's parts dimmed, "Your Implants: n"; sealed socket label
  "Implants"; stage rim tint I/II (`:9126`); hover "opens with the Implants skill", refusal "Learn Implants to open this
  socket" (`GameplayPartyOverlayInputController.cpp:570`).
- Held key (the user's addition, every world): `quickRecoveryMember` in `AttackActionConfig`/`QuickCastActionConfig`
  and their decisions (`GameplayActionController.h`, `.cpp:1469`), `Party::quickRecoveryReadyMember` (`Party.cpp:8198`:
  a ready member whose last `recoveryTotalSeconds` was under 0.14 s), filled only while the key is held
  (`GameplayInteractionController.cpp:3002`, `GameplayInputController.cpp:1146`), which make that member active and act
  without moving the others' repeat; never in turn-based mode, never during the first-repeat pause unless Fast attack
  repeat is on.
- Text: `assets_dev/engine/data_tables/english/skill_des.txt` Implants row (no masteries; Normal: "Opens all six
  sockets"); `tools/l10n.py` drops the implants.txt text columns; `tools/l10n.py extract` run once (re-run in phase 2,
  later texts came after it). `devdocs/hesper/IMPLANTS_SPEC.md` has an H-91 status paragraph.

Hesper data (staged, `lanes/KI2/staged/`): `items.yml.patch`, `build_world.py.patch`, `maw_balance.yml.patch`,
`hesper_common.lua.patch`, `hesper_crown.lua.patch`, full new copies in `staged/new/`. Generated privately in
`output/hesper_hive/KI2/world/` (a copy of `world/` with the staged files; `data_tables/implants.txt` has 15 rows, the
Adrenaline Gland three). Items: ids reused (11409 Berserker's Seed, 11404 Mana Gland, 11410 Siphoner, 11408
Converter), Adrenaline Gland 11413; implants have no `item_effects` rows; `implants.txt` one row per part with `maw_`
columns and `except`; `build_world.py` Table `repeat_keys` for it. Lua: the Archive hands out Neural Loom, Berserker's
Seed, Kreegan Heart, Mana Gland; `Hesper.lanternImplants` only explains; the meteor burn takes plain `DamagePlayer`
(fire resistance, Ember Lattice's share included); `hh_implants_grandmaster` is no longer set or read.

Icons (helper agent, one Codex round, `art/tools/hh_implants_art.py` `icons3`/`sheet3`):
`art/ui/install/icons_x2/hh_implant_{berserkers_seed,converter,mana_gland,adrenaline_gland}.png` (57x60, 55x60, 48x60,
60x60), masters `art/ui/finished/hh_implant_<key>_master.png`, comparison sheet of all 13
`art/ui/finished/implants_sheet3.png`. Siphoner keeps the Blood Siphon icon.

Tests: `tests/ImplantTests.cpp` rewritten (23 cases: every part at 0/25/50 and both stages in both rulesets, the
cap, stages 250/750, sockets, shares and rounding, Converter's tie rule and order, Adrenaline in Standard and MAW,
the recovery factor and floor, Berserker's timer and drain floors, Siphoner over 2 s, no caps, the loader's errors,
the held key both ways, plus the kept skill/gate/loot/lava walk/save/Lua cases; `-fsyntax-only` it first in phase 2).
The old file could not compile against the new code, so it changed in place; an identical copy is in `staged/tests/`. `tests/scenarios/implants_hidden_without_hesper.yml` now asserts
`evt.MasteryRequiredLevel == nil`. Scenarios staged in `staged/tests/` (README there).

## Numbers

- Save version: unchanged, **205**. The saved layout is the same (kill counts on the item; the stage is computed: an
  old stage III implant reads as II). Siphoner payments and Berserker state are runtime only.
- Co-op protocol: unchanged, **20**. Nothing new travels; implants still travel whole in the save encoding.

## Phase 2 plan

1. `touch` the changed headers (ItemTable.h, Party.h, ImplantSocket.h, SkillRules.h, MawSkillRules.h,
   MawMonsterLevels.h, GameplayActionController.h, PartyHostileAlert.h, GameplayOverlayTypes.h, MonsterTable.h), then
   `tools/slot.sh` -> `tools/heavy.sh 24 cmake --build build-hesper --target openyamm openyamm_unit_tests -j16`.
2. Unit tests: `./build-hesper/tests/openyamm_unit_tests --test-case='*implant*,*Implant*,*held*'`, then the full run.
3. Private root: hard-link copy of `output/hesper_hive/root` (as `KI/proot`), apply the five patches to `world/`
   copies there only, regenerate with the staged `build_world.py`, headless Kreegfall load with the new binary; then
   apply the patches to `world/` (`patch -p1` from the project dir; merge by hand if another lane changed a file),
   `build_world.py`, install with `build.py`, one headless Kreegfall load on the shared root.
4. Scenarios: `staged/tests/*.yml` (README there) with a copy of `output/hesper_hive/KI/run.sh` that runs the new
   build-hesper binary (the KI script runs KI's snapshot `KI/bin/openyamm`), `KI_ROOT=` the private root first; then
   move them into `tests/`, KI's scenarios that the new data breaks replaced by their staged copies. A scenario stops
   at its first failing step, so `ki2_effects.yml` reports one implant at a time.
5. Parity: MM7 and Xeen captures as KI's `captures/parity.txt` (character screen, jewelry shut/open, class cards,
   Xeen inn) must stay pixel-identical; the held key needs an MM7 check that a normal party's repeat is unchanged.
6. Captures: inspect popups of all 13 (en and qps), the overlay with sockets, the character screen; refresh
   `output/hesper_hive/review/implants/` data (`make_web.py`) for the orchestrator to republish.
7. `tools/l10n.py extract` and `check`.

## Open questions (defaults taken, cheapest to undo)

Accepted by the orchestrator (10:00): items 1, 3, 6 and Mirror Carapace reflecting any non-spell missile (13).

1. (Superseded at 11:1x: no stage tint at all, the user's "without the color circles".)
2. A sealed socket (implant fitted, skill unknown) is labelled "Implants".
3. Speed is spared by Adrenaline Gland's stat cut in MAW too (one `except` column shared by both rulesets).
4. Berserker's melee reach counts any live hostile, seen or not, visible or not, 3D distance from the party's feet
   minus the actor's radius <= 407.2; tested every 0.25 s.
5. Berserker's bonus is rounded to whole per cent where it meets the existing per-cent damage code (5 + 1/level is
   whole anyway).
6. Siphoner's pending payments are not saved (at most 2 s of healing lost on a save).
7. Turn-based: Berserker's drain and Siphoner's payments advance one second per completed turn
   (`advanceTurnBasedGameMinutes`), not per member turn.
8. The held key's fast lane needs the key-repeat to have started (or Fast attack repeat), so a tap still acts once;
   co-op guests run it in their own game (to be checked in phase 2).
9. Item keys changed (`soul_wick` -> `berserkers_seed`, etc.), so the canonical ids change; saves hold numeric ids.
10. Adrenaline Gland's Endurance cut also lowers maximum HP through the ordinary Endurance bonus, so the real HP loss
    is a little above the table's 12.5 / 25 % (and not zero in MAW). Taken as the plain consequence of the stat cut.
11. The held key's fast lane: 30 ticks are 0.5 s and 9 ticks 0.15 s (`ticksToRecoverySeconds`), so only recoveries
    under about 8 ticks qualify. Melee never does (floor 30, at best x 0.528 = 0.264 s); bows, wands and blasters near
    their 5-tick floor do.
12. Meteors in Standard: `evt.DamagePlayer` applies no resistance, so with the Master line's halving gone the Ember
    Lattice no longer softens a meteor in Standard (MAW's trap damage does read the sheet's fire resistance). Options:
    give the meteor burn a fire type that resists, or accept it.
14. The qps Adrenaline Gland popup is 882 of 900 px tall (fits; little room for a longer language).
13. Mirror Carapace reflects any monster missile that is not a spell (`spellId == 0`), as before. The spec says
    "physical", but no Hesper monster shoots a physical missile (the Troopers' bolts are Energy), so a Physical-only
    test would make the implant do nothing on Hesper.
