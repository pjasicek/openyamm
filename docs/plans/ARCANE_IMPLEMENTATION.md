# Arcane Magic: implementation plan and progress

The tenth magic school, built end to end (user, 2026-12-08): the skill, eleven spells with Standard and MAW numbers,
solo-play rules, the spellbook page, books and scrolls, Arcane guilds on five town maps, teachers in MM6-MM9.
Design: [spellbook expansion study](SPELLBOOK_EXPANSION_STUDY.md) sections 4 (spells, numbers, rules), 8 (art,
effects, sounds) and 9 (guilds, teachers). Guild buildings: [Arcane guilds](../../level_generation/projects/arcane_guilds/README.md).
This file is the hand-off: each phase lists what is done, where, and what is left. Update it as work lands.

## Decisions taken for the build (beyond the study)

| Topic | Decision | Why |
|---|---|---|
| Skill id | `ArcaneMagic`, appended after `Implants` (skill id 49); aliases `arcane`, `Arcane` | Saves store skills by name; appending keeps every other id |
| Spell ids | 133-143 (`ArcaneMagicArrow` .. `ArcaneTimeStop`), level = position 1-11 | First free block after the racial pages; 104-110 etc. stay free |
| Spellbook page | `SpellbookSchool::Arcane` appended after `Dragon` | `spellbookSchool` is saved as the enum index |
| Damage type | new `CombatDamageType::Arcane`; resistance = the nine magic columns averaged, Imm = 200 (study section 4) | Never immune, slightly below Fire on average |
| Time Stop recovery | 30 ticks (0.5 s) in party and solo play alike, plus a 30 s cooldown (`spells.txt` Cooldown Seconds) | User (2026-12-08, replacing party 500 / solo 20 ticks): "uniform across solo play and normal play", low recovery, internal cooldown 30 s, shown at a glance and on inspect, respected on the solo bar |
| Arcane Missiles, solo | a channel: the missiles leave one per interval while the hero holds still; each is paid as it flies, moving or any other action ends the channel (unfired missiles are not paid); recovery after the channel 30 ticks instead of 60 | A channel roots only the lone hero (the reason the volley was chosen for parties does not apply); paying per missile makes stopping early fair |
| Arcane Missiles, party | the volley (study): whole cost at the cast, fire-and-forget, recovery = volley + 60 | Study round 5 |
| Turn-based | a volley or channel fires every missile in the one action, one per interval as in real time (since 2026-12-24; all at once they flew inside each other and looked like one); the queue waits for a volley with missiles to send; Time Stop ends turn-based mode, which cannot start again while the stop holds (user, 2026-12-08, replacing 1 + 1 per 15 skill free rounds) | Study; players' report |
| Co-op | the host runs volleys and Time Stop; missiles keep the caster's PlayerId; Time Stop is a per-actor freeze replicated with the actor records | No global world message exists; actor records already replicate effects |
| Time Stop casts a day | per caster, reset at dawn, saved (new field; Armageddon's counter is neither saved nor reset indoors: fixed for both here) | Study |

## Phases

1. **Foundation** (skill, ids, tables, damage type, page, books, guild school, MAW tables). Status: done 2026-12-08
   (uncommitted; brief `arcane_implementation/PHASE1_FOUNDATION.md`). Arcane spells can be learned and seen; casting
   one is refused cleanly (`resolveBackendSpellRule` has no rule for 133-143 yet, so the cast fails as unsupported).
   - **Skill** `ArcaneMagic` = 49 (`SkillData.h` `ArcaneMagicSkillId`, alias `arcane`, display "Arcane Magic", magic
     sheet after Dark). Added to every nine-school list: `Party.cpp` seeded spell skills, `SoloTalents.cpp`,
     `NewGameScreen.cpp`, `PartyCreationSheet.cpp`, `GameApplication.cpp` starter magic, `NpcFollowerRuntime.cpp`,
     `ItemEnchantRuntime.cpp`, `GameplayQuickItems.cpp` scroll colour, the views' `MagicSkillNames`. Teachers price it
     like Light/Dark (`MasteryTeacherDialog.cpp`). No race rule. Starting skill (user, 2026-12-12): a class whose own
     Arcane cap is Expert or higher may pick it at creation (`class_starting_skills.txt` column `ArcaneMagic`, last so
     the layers' and MAW's positional rows keep their cells: `C` for Sorcerer, Necromancer, Druid, GreatDruid, DarkElf,
     WarriorMage, Master Wizard; the Summoner layer's own row, its line capped E, E, M). Basic-only classes (Archer,
     Cleric, Vampire) learn it from a teacher. Checked under Standard and MAW in `SummonerLayerTests.cpp`.
   - **Spells** 133-143 (`SpellIds.h`, `SpellSchool.cpp` both directions) in `spells.txt` and `english/spells.txt`
     (a section row, then the rows with the brief's Standard numbers; Res `Arcane`, Time Stop `none`; Magic Arrow and
     Arcane Missiles borrow Mind Blast's objects 6030/6031, Power Draw Psychic Shock's 6090/6091 until phase 2/4).
     `english/skill_des.txt`: the `Arcane` row appended at the end (the MMerge import maps that file by row index).
   - **Class caps** (`class_skills.txt`, row `Arcane` after `Dark`): G ArchMage, Dark Archmage, Master Wizard, Lich
     (user, 2026-12-08: otherwise no MM8 class line reaches Grandmaster); M Wizard, Warlock, ArchDruid, Patriarch; E Sorcerer, Necromancer, Druid, GreatDruid, DarkElf, WarriorMage,
     MasterArcher, Sniper (Sniper: the dark-path twin of Master Archer); B Archer, Cleric, Priest, PriestLight,
     PriestDark, High Priest, Vampire, Nosferatu; every other column `-`.
   - **Damage type** `CombatDamageType::Arcane`, appended after `Irresistible` (saved projectiles; co-op `readEnum`
     maxima in `ReplicaWorldCalls.cpp` raised to it). `arcaneResistanceFromMagicResistances` (`GameMechanics`):
     the nine magic resistances clamped to 0-200 and averaged; used by both world runtimes'
     `monsterResistanceForDamageType`, `MawCombatRules::monsterResistanceFor`, MAW `resistancesAgainst` (grouped with
     Energy). Combat log name `arcane`; playthrough statistics school `arcane` (13 schools, stored by name).
   - **Spellbook page** `SpellbookSchool::Arcane` (enum appended after `Dragon`; the definitions array lists it after
     Dark, so Tab and the MAW skin tabs order it there). Layout ids `SpellbookPageArcane`,
     `SpellbookSchoolButtonArcane`, `SpellbookPageArcaneSpell<Magicarrow..Timestop>`. `spellbook.yml`: page `sbar000`,
     tab `stard`/`staru` at y 353 (the slot the page art was drawn for), spells `sbar01a/b`..`sbar11a/b` centred from
     `level_generation/ui/arcane_school_20261207/mockup/page.json` (offset = centre - (320, 240)). The tabs' places are
     computed since 2026-12-08 (`spellbookStandardTabs`, `game/ui/SpellbookUiLayout.cpp`; the debug Lich with every
     school showed Arcane and the Dark Elf tab on one place): Fire to Dark and Arcane keep the ten fixed places
     (`SpellbookFixedTabCount`), the racial pages (Dark Elf, Vampire, Dragon) and any later school stack from the 11th
     place in order, only those the member has; a column that would pass the book's bottom closes up evenly. The
     school buttons in `spellbook.yml` give only the art and size. Drawing, clicks and the gamepad use the same rects;
     unit test "spellbook tabs: ..." in `ArcaneSchoolTests.cpp`. **Since 2026-12-11** (the user's request) Arcane
     and Summoning stand in a left tab column on the left page's edge strip, 40 x 35 left-facing tabs
     (`stard_l/staru_l`), and the definitions list Arcane after the racial pages; the right column keeps nine fixed
     places (`SpellbookFixedTabCount` 9): SPELLBOOK_EXPANSION_STUDY.md section 8, "Tab place". The 25 runtime PNGs
     are copied
     (0644) from that folder's `runtime_x2/` into `assets_dev/engine/icons_x2/` (spellbook
     pages are PNG there, no cook step).
   - **Books and scrolls** (`items.txt`, rows after 2201, copies of the same-place Dark book of each world with
     "Arcane magic skill" notes and the Dark pictures until new ones are painted): MM8 books 2202-2212 (`World:mm8`),
     MM7 2213-2223, MM6 2224-2234, scrolls 2235-2245 (no world, MM8 scroll pictures). Random drops since
     2026-12-08 (user): `random_items.txt` rows 2202-2245 with the weights of each one's Dark counterpart (same
     picture and type, Dark spell 88 + place; written by `build/tmp_arcane/arcane_loot.py`), MAW's in the hand-written
     `rulesets/maw/content/random_items_arcane_patch.txt` (MAW's Dark book weights; registered in `ruleset.yml`,
     headerRow 2); `ArcaneSchoolTests` pins them. MM9 sells its own Arcane books since phase 5 (its Elemental and every-school shops).
     MM9's own Arcane books (10889-10899) drop too since 2026-12-08: `mm9_spellbooks.py` copies the weights of the
     engine MM8 book, so the re-run of `import_mm9_items.py` gave `worlds/mm9/data_tables/random_items.txt` eleven
     rows, the weights of MM9's Dark books (the only change of the run). MAW (2026-12-08, user: "scaled as the other
     books"): `rulesets/maw/content/items_patch.txt` prices each Arcane book as MAW prices its Dark counterpart (MM8
     200-20000, MM7 and MM6 100-10000, Time Stop 100000 as Souldrinker; scrolls are not repriced by MAW) and adds
     the sealed Arcane Magic Book 980; `MawItemRules.cpp` seals the Arcane books (all three copies and MM9's) into
     980, opened with Arcane Magic at the book's mastery, gives them Road to Insanity's place multiplier, and prices
     MM9's Arcane books as the MM8 one (`pricedBook`). Tests: `MawContentUiTests` (sealing, Insanity, MM9 price),
     `ArcaneSchoolTests` (MAW values and weights against Dark, MM9 weights).
   - **Guild school**: house type `Arcane Guild` (`HouseTable.cpp` spellbook house, offers ArcaneMagic + Learning;
     `HouseInteraction.cpp` guild service with shelf "Buy Arcane Spells", no membership; `HouseServiceRuntime.cpp`
     ten schools, stock through `spellIdRangeForMagicSkill`). Shop ledger tab `ArcaneBooks` (`HouseShopLedger.cpp`
     maps a book to its school by `resolveMagicSkillName`, so no `/11` arithmetic). `house_rules.txt` "Spellbook shops"
     rules 9 (spells up to 7, the Expert guild) and 10 (up to 11) for the phase 5 house rows. Row `8 10` above them is
     another session's uncommitted line.
   - **MAW**: `content/spells_patch.txt` rows 133-143 (study "MAW numbers": costs 2/2/2/1, 4, 6, 6, 15, 7 per missile,
     15, 20, 30, 50, 60; delays as the study; damage add + 1-dice: 6+3, 2+2, 5+3, 5+6, 8+8, 15+10, 10+11). Time Stop
     keeps the base 500 delay (the plan's party-play decision, not the study's 250). Class caps for MAW's own lines in
     the new `content/class_skills_arcane_patch.txt` (registered in `ruleset.yml` below the "Written by hand" marker):
     Shaman B, Sekhem E, Marabou E; Seraphim, Death Knight and Elementalist lines `-` (the last two read no books, their
     spells come from masteries). `MawDamageSpells` (+133, 134, 137, 138, 139, 140, 142), area set (+134, 137, 139,
     142), `MawSpellFormulas` damage and crowd-control (135, 141) lists, spellstrike/leech/status "from spell" checks
     (Arcane ids are spells, not the >= 132 class abilities), `MawAuras` school by `resolveMagicSkillName`,
     `MawClassRules` spellstrike schools and focus spells, `MawSkillFormulas` shared costs, `MawSkillRules` switched
     skills. MAW skill texts are not rewritten for magic schools, so no `skill_des` patch.
   - **Tests**: `tests/ArcaneSchoolTests.cpp` (resistance average, ids and ranges, tables, books, caps, page);
     `TechnologySkillTests` (skill 49, Magic group 13), `SpellRegressionTests` (table ends at 143);
     scenarios `tests/scenarios/arcane/standard_arcane_books.yml` and `maw_arcane_books.yml` (new game, learn the MM8
     book once, Expert book refused at Novice, Arcane casts refused).
   - **Left for later**: the CCMAP duration rows for Silence and Cage (done in phase 2A); the
     Elementalist `(spellId - 1) / 11` rule stays (only ids 1-44 reach it); no free EVT skill variable for Arcane
     (FireSkill 0x50 .. DarkSkill 0x58 are contiguous); Arcane books in loot tables (MM9 vendors: phase 5); new book
     pictures; `tools/l10n.py extract` + `update` for the new C++ texts ("Arcane Magic", "Buy Arcane Spells", "Arcane") and the
     table rows. (`EffectDefinitionLoaderTests` failed on the 2026-12-07 effect install until phase 2B bound it.)
2. **Spells** (the eleven mechanics, Standard and MAW numbers, solo rules). Status: **2A done 2026-12-08**
   (uncommitted; brief `arcane_implementation/PHASE2A_SPELLS.md`): Magic Arrow, Force Wave, Silence, Arcane Mark, Spell
   Reaver, Power Draw, Arcane Cage and Mana Storm cast under Standard and MAW, outdoors and indoors. **2B done
   2026-12-08** (uncommitted; brief `arcane_implementation/PHASE2B_SPELLS.md`): Arcane Missiles, Warding Rune and Time
   Stop, the two solo exceptions and the effect binding; see "Phase 2B" below.
   - **Numbers**: `game/rules/ArcaneSpellRules.h` (namespace `ArcaneSpell`) holds every number `spells.txt` has no
     column for, in one constants block, and the pure rules on them (`forceWavePushDistance`, `silenceSeconds`,
     `markDamagePercent`, `reaverRadius`, `reavedResistance`, `powerDrawRefund`, `cageSeconds`, `manaStormRange`,
     `insideCone`, `standardCrowdControl`). Costs, recovery and dice stay in `spells.txt` / MAW's `spells_patch.txt`.
     Units: 105 world units to the metre (Force Wave 4 m = 420, pushes 2/3/4/5 m = 210-525, Silence GM 5 m = 525,
     Reaver 3/4/5 m = 315-525, Cage 3/4 m = 315/420, Mana Storm 15/20 m = 1575/2100). Durations: a game minute is 2
     effect seconds, as `ActorEffectTime.h` counts every monster debuff (Silence 1/1.5 min a
     point = 2/3 s, Mark and Reaver 1 min a point); Cage's are the study's seconds. MAW's Silence and Cage come from
     its crowd-control rows (`MawSpellFormulas.cpp` CCMAP: `{135, 6, 2, ...}`, `{141, 3, 3, ...}`; a game minute is
     2 s there, doubled for a party of one); Cage never holds past 6 s under any ruleset.
   - **Cast routing** (`PartySpellSystem.cpp` `resolveBackendSpellRule`): 133 actor/projectile (homing: the request's
     new `homing` flag, the weapons' homing turn rate), 135/136/140 actor effects (quick cast and the actor flow),
     137/141 ground point (circle at the target point), 134/142 no target (cone from the party along the view yaw,
     `request.viewYawRadians` or the world's camera yaw; line of sight; a body's radius widens the cone). Area casts
     take living hostile monsters only and are paid with none in reach.
   - **Per-actor state** `GameplayActorArcaneState` (`GameplayRuntimeInterfaces.h`: silence, mark seconds/percent/jumps,
     reaver, cage, `powerDrawn`) inside `GameplayActorSpellEffectState` (indoor) and `MapActorState::arcane`
     (outdoor); ticked by `GameplayActorService::updateSpellEffectTimers` (real time, and each turn's game time in
     turn-based play); `clearSpellEffects` keeps `powerDrawn`. New world call `applyActorArcaneEffect` (Mark jump,
     Reaver, the drained flag; a guest's dry run returns true and changes nothing). Replicated through the actor
     record and both worlds' `replicaActorSignature`. Saved: **SaveVersion 210** (`SaveVersionArcaneActorState`); an
     older save reads every actor with no Arcane state.
   - **Silence**: its own timer, not the solo talent's `silenceRemainingSeconds` (unchanged). `GameplayActorAiSystem`
     refuses spells and magical ranged attacks (`attack1IsMagical`/`attack2IsMagical` constraints) while it runs;
     physical shots and blows still work. Master staggers a monster in the middle of a cast for 0.5 s; Grandmaster casts
     it on every hostile monster within 5 m of the target too, each under its own diminishing returns. Group: control.
   - **Mark**: `resolveDamageToMonster` adds the percent to a party spell's damage (Standard: a new "arcane-mark" stage
     after "resistance"; MAW: in the additive "damage-taken-stacks" stage). One mark a monster (a new one keeps the
     longer time). GM: as the bearer starts to die (`ArcaneWorldEffects.cpp` `jumpArcaneMarkOnDeath`, both worlds) the
     mark moves with its time left to the nearest living hostile monster within 15 m (a choice: the study names no
     range).
   - **Reaver**: halves the nine magic resistances (`reavedResistance`: capped at 200 first, so an immunity counts 100)
     for every party missile, blast and spell on the monster; Master and Grandmaster strip its spell buffs; energy
     shields take its hit x3 (`shieldDamageMultiplier`).
   - **Power Draw**: the drained flag is per actor and saved; the refund (half the damage dealt, at most 30 Standard,
     2 x the cost MAW: `SpellRules::powerDrawRefundCap`) is shared a point at a time among members who can act and are
     below their reachable maximum, after the cast is paid for.
   - **Cage**: a paralysis plus the `cageRemainingSeconds` marker. Standard monsters now get diminishing returns from a
     per-world history (`GameplayActorModifiers::crowdControlHistory`, all monsters, Silence and Cage only);
     boss-modifier monsters keep MAW's numbers through `bossCrowdControlSeconds` (half hold).
   - **Presentation**: sounds in `spells.txt` (134 47001, 135 47002, 136 47003, 137 47004, 140 47011, 141 47012, 142
     47014; Magic Arrow keeps 42775); debuff auras bound in `spell_auras.yml` for 135 (`arcane_silence`) and 136
     (`arcane_mark`). Not yet: area effects for Force Wave, Reaver, Cage, Mana Storm, Magic Arrow's own projectile,
     the cage break sound (47013) and the reaver impact (47005): phase 2B/4.
   - **Hooks for 2B**: `applyActorArcaneEffect` takes new kinds (a Time Stop freeze is one more timer in the arcane
     state, ticked and replicated with it); the homing flag on `GameplayPartySpellProjectileRequest` serves a volley.
   - **Tests**: `tests/ArcaneSpellTests.cpp` (cone membership, numbers, Mark multiplier Standard and MAW, reaver
     halving, Power Draw caps and drain-once, Standard and MAW Silence/Cage diminishing returns and boss half, effect
     state and timers, the 6 s cage cap, save round trips of both worlds); `RulesSeamTests` (Standard stages) and
     `RulesetTests` (the version-202 save cut also removes the Arcane bytes) updated. Scenarios
     `tests/scenarios/arcane/{standard,maw}_{magic_arrow,force_wave,silence,mark,spell_reaver,power_draw,cage,`
     `mana_storm,indoor}.yml` and `standard_turn_based.yml`; the two books scenarios now try 138 and 143.
     Scenario checks `turn_based.actor_effect`: `arcane_silence`, `arcane_mark`, `arcane_mark_percent`,
     `spell_reaver`, `arcane_cage`, `power_drawn`.
   - **Open**: a guest sees the effects through the actor records, not the cast's immediate FX; MAW Austerity's costs
     for 135/141 come from the old crowd-control formula; melee weapons' elemental damage is not reaved (only hits
     through `resolveDamageToMonster`); Magic Arrow homes as weapons do (2 pi rad/s for 1.5 s), so a very long shot
     at a fast monster can still miss; no co-op two-game scenario yet (phase 6).

   **Phase 2B** (Arcane Missiles 138, Warding Rune 139, Time Stop 143):
   - **Numbers** (`ArcaneSpellRules.h` "Phase 2B" block): missile interval 0.4/0.35/0.3 s (Expert/Master/GM),
     channel recovery 30 ticks, retarget range 20 m; rune trigger 2 m, blast 3 m, 1d6 a point, 1/2/3 runes, root
     2/3/4 s; Time Stop 3 s + 0.2 s a point (at most 10), bosses half, 1 + 1 per 10 points a day (at most 3),
     always in real time (it ends turn-based mode, below). Time Stop recovers the table's 30 ticks (0.5 s) in a
     party and solo alike, with a 30 s cooldown (item 13 below; until 2026-12-08 a party recovered 500 ticks and a
     solo hero 20 through `ArcaneSpell::tableRecoveryTicks`, now gone). `prepareViewModelCast` fits a solo
     Missiles cast clip to the channel's 30 ticks.
   - **Arcane Missiles** (`PartySpellSystem.cpp`, `PlayerCommands.cpp`): every missile rolls its own damage and
     critical; MAW's weapon enchantment rides the first only (`CharacterSpellCast::withoutWeaponEnchantments`). The
     first leaves at the cast, the rest from a host-side scheduler (`PlayerCommands::updateMissileVolleys`, run by
     `GameSession` after `updateActorAi`; the volley keeps its `PlayerId`, so a guest's missiles, kills and log
     lines are its own). The interval runs faster with the caster's recovery speed (the rules' share, implants,
     haste). Missiles home their whole flight (`ProjectileHoming::retarget`): one whose monster dies turns on the
     nearest living one in flight, and the next shots aim at the nearest visible hostile within 20 m; with none the
     volley ends. Party: the whole cost (5 a missile Standard, 7 MAW) at the cast, recovery = the volley's flight +
     the table's 60 ticks. Solo: a channel (`Character::channelledSpellId`, not saved), each missile paid as it
     leaves; a step (16 units), any recovery (a blow, a cast), turn-based combat or too few spell points ends it,
     then 30 ticks of recovery; a second cast during a channel is refused. Turn-based: the one action sends every
     missile at once. **Save/load: a volley or channel in flight is not saved** — a map change, a load or a new game
     drops it (`dropMissileVolleys`); unfired missiles of a party volley stay paid.
   - **Warding Rune**: the Fire Spike machinery, generalised by spell id (`FireSpikeTrapState::spellId`, the limit
     and trigger in `GameplayProjectileService`, the settled look, the save): a rune lies where it is thrown until
     a living hostile monster comes within 2 m (plus its radius); its blast hits every eligible monster within 3 m
     (plus radius) for 1d6 a point and roots the survivors (`GameplayActorArcaneEffectKind::Root`: no movement,
     attacks and spells still go). The oldest rune goes when the limit is passed. The root is crowd control in the
     control group: Standard's diminishing returns (`standardCrowdControl`), MAW's for MAW (Standard's seconds, as
     MAW has no row; an Unstoppable boss shrugs it off; Austerity holds Standard's flat time). Both worlds share the
     hit code (`applyFireSpikeTrapHit`).
   - **Time Stop** (`ArcaneWorldEffects.cpp` `startTimeStop`, both worlds' `tryStartTimeStop` / `updateTimeStop`):
     one stop per map (`TimeStopState`, saved after Armageddon) and a per-monster freeze (`timeStopRemainingSeconds`
     in the arcane state: saved, in the actor record and both worlds' replica signature). A frozen monster has no AI,
     movement, animation (the 3D models hold their pose), timers or turn-based actions; monster missiles in flight
     hold still (summons' and the party's fly on). Damage lands at once (experience and kill credit with it), but a
     frozen monster neither flinches (no GotHit, wince or turn to the attacker; a crowd-control spell's timer lands
     without its pose) nor makes a sound. One killed during the stop does not start dying (user, 2026-12-08): it
     stays standing as it froze, its 0 HP already dead to targeting, the living-monster counts and further hits, and
     dies when its freeze ends (the stop's end or its own timer): `updateTimeStop` then
     begins its full death (dying clip, death cry, killed event, corpse, drops, death blast; outdoors
     `beginOutdoorActorDeath`, indoors `beginMapActorDyingState`), which held it until then (only the HP set to 0).
     A save keeps the freeze and the 0 HP, so the death follows after a load. Bosses (the boss modifier, a ruleset
     boss affix, MAW's Unstoppable) freeze half as long. A second cast
     during a stop is refused ("Time already stands still"), as is one past the day's casts ("No Time Stop casts
     left today"). Casts a day per character (`timeStopCastsToday`), reset at 03:00 with Armageddon's
     (`dailySpellDay`, `refreshDailySpellCasts`): both counters are now saved and reset indoors and outdoors.
     Turn-based (user, 2026-12-08: turns would go against the stop's premise): a stop cast in turn-based combat
     ends turn-based mode in the next frame (`GameSession`, with the end sound and "Realtime mode"; the members'
     turn recovery carries over as when the mode is turned off) and the combat key refuses to start it again
     while the stop holds ("Not while time stands still", `GameplayScreenRuntime::toggleTurnBasedMode`). The stop
     runs in real time only: its free rounds and the saved turn-based flag are gone (**SaveVersion 213** reads
     past the flag in 211 and 212 saves). Scenario `standard_turn_based_volley_and_stop.yml`.
   - **Co-op** (**ProtocolVersion 26**): the root and freeze travel in the actor records; a guest's world follows the
     longest freeze for its dial (`followReplicaTimeStop`) and its own try refuses a second stop while its copy
     shows one. The character merge keeps the host's daily counters and `channelledSpellId`. Scenario
     `tests/scenarios/coop/net_guest_arcane_volley_and_time_stop.yml`.
   - **Saves**: **SaveVersion 211** (`SaveVersionArcaneTimeStop`): the actor root and freeze, the map's
     `TimeStopState` (both worlds), a character's `armageddonCastsToday`, `timeStopCastsToday` and `dailySpellDay`.
   - **Presentation**: see phase 4.
   - **Tests**: `ArcaneSpellTests.cpp` (2B numbers; the daily counters' dawn reset; rune limit, reach, blast and
     dice; root and freeze effects, Standard and MAW rune crowd control with diminishing returns and Austerity; save
     round trips of the root, freeze, `TimeStopState` and the counters); `EffectDefinitionLoaderTests` (285
     definitions, every aura bound except the held ones). Scenarios `tests/scenarios/arcane/`
     `{standard,maw}_{missiles,missiles_solo,warding_rune,time_stop}.yml`, `standard_turn_based_volley_and_stop.yml`,
     `standard_indoor_2b.yml`; the books scenarios now check why 138 and 143 are refused there (no target, too few
     spell points). Scenario steps: `cast_spell: {keep_recovery: true}` keeps the cast's recovery for
     `recovering_members`; `turn_based.actor_effect` `arcane_root` and `time_stop`. The save-version cuts of
     `RulesetTests` (`eraseArcaneTimeStop`, `eraseActorArcaneStates`) and the two `MawSync37601b87*` version-207
     tests remove the 211 bytes. Run 2026-12-08: unit suite 3485/3485; arcane 36 and turn_based 14 scenarios pass;
     co-op 104/104 with and without `COOP_LINE="40 10 0"`; of the 91 spell-tagged and MAW ruleset scenarios, 89 pass:
     `maw_dragon_release` (event 789's feeding, outside this phase) and `maw_solo_multishot_carnage_no_flinch` (the
     second Tree spawns 240 east of its point, before any shot) fail for reasons outside it.
   - **Open**: the volley is not saved (by choice, above); a monster's spell timers stand still while it reels from a
     blow (an older engine rule, so a root that comes with the rune's blast lasts about 0.6 s longer); MAW's Missiles
     cost and Int/crit come from its `spells_patch` row and the rules' damage roll, untested beyond the scenario.
3. **World state** (Time Stop freeze, Warding Runes, Mark, Reaver, Silence: saves, co-op, turn-based). Status: Mark,
   Reaver, Silence, Cage and the Power Draw flag done with phase 2A (saved, replicated, ticked per turn); Time Stop and
   Warding Runes done with phase 2B (SaveVersion 211, ProtocolVersion 26): the freeze and the root per actor (saved,
   replicated, per turn), the map's stop and the daily counters saved, runes saved as Fire Spike traps are. Missile
   volleys in flight are not saved (phase 2B, "Save/load").
4. **Presentation** (sounds installed from the picks, icons, effects bound, Time Stop dial and tint, view-model cast).
   Status: **sounds v2 installed 2026-12-08** (lane S of `arcane_implementation/FEEDBACK_20261208.md`) by
   `level_generation/sounds/arcane_school_v2_20261208/install.py` (its README; rerun `mix.py` and `install.py` after a
   `choice:` change in its `picks.yml`). The v1 set (`arcane_school_20261207/`, IMA ADPCM 22 050 Hz mono) is
   superseded and kept untouched. `assets_dev/engine/audio/<name>.wav` are now 16-bit PCM, 48 kHz, stereo, and
   `sounds.txt` ids 47001-47021 in one block (47000-47099 reserved for Arcane): arcane_force_wave 47001,
   arcane_silence 47002, arcane_mark 47003, arcane_reaver_cast 47004, arcane_reaver_impact 47005,
   arcane_missiles_charge 47006, arcane_missile_launch 47007, arcane_missile_impact 47008, arcane_rune_place 47009,
   arcane_rune_detonate 47010, arcane_power_draw 47011, arcane_cage_cast 47012, arcane_cage_break 47013,
   arcane_mana_storm 47014, time_stop_cast 47015, time_stop_loop 47016, time_stop_tick 47017, time_stop_tick_final
   47018, time_stop_end 47019, **arcane_arrow_cast 47020, arcane_arrow_impact 47021** (Magic Arrow's own, new; lane E
   binds them). Phase 2 uses these names/ids. New book pictures: later.
   - **Time Stop sync moments** (seconds from the start of the installed file; lane V syncs its visuals to them):
     `time_stop_cast` (3.00 s) **creation impact at 1.10 s** (a rising reversed swell before it, its last 30 ms
     silent; the world's sound drains from 1.55 s into a low hum gone by 3.0 s); `time_stop_end` (2.40 s) **shatter
     at 0.55 s** (a reversed suck-in before it, small glass cracks at 0.25-0.51 s for the screen cracks, 15 ms of
     silence, then the break, shards until about 2.0 s, the world rushing back). Fixed in `mix.py`
     (`TS_CAST_IMPACT`, `TS_END_SHATTER`) and checked on the installed files by `moments.py`.
   - **How v2 is made**: 92 ElevenLabs takes (31 layer jobs; 6,960 credits at the docs rate, 1,929 charged, cap
     12,000) layered in `mix.py` with its own synthesis: one family (a glass and bowed-metal tonal core on D Lydian,
     D A E G# C#; a sub drop or thump; sparkling glass grains; one shared hall), a master per sound to a loudness
     target through a soft clipper and a capped limiter. Measured against v1 and the engine's strongest spells
     (`measure.py`, the README's table): heavy shots -6.5 to -7.5 LUFS (momentary max; Inferno -8.9, Armageddon
     -8.3), medium ones -8.0 to -8.5, every spell with a low end (22-75 % below 200 Hz; v1 had none in 10 of 19, or
     only sub) and a tonal core on the family's notes. PCM, not ADPCM: ADPCM's error is only 16-22 dB under the
     sparkle above 4 kHz (`adpcm_check.py`); 7.4 MB for the 21 files.
   - **Mana Storm v3** (2026-12-08, after the user's listen: v2 was "bells and chimes"): aggressive and not tonal,
     from 13 new takes (940 credits at the docs rate, 262 charged; all of lane S: 7,900 / 2,191 of the 12,000 cap):
     a hard attack, a distorted torrent roaring on the family's D through a comb, a growl over a distorted D-A power
     chord, tears, crackling clipped discharge, sweeping out from 0.9 s. -6.5 LUFS (Inferno -8.9, Armageddon -8.3),
     crest 11.1 dB (Armageddon 11.3), attack 30 ms, chime share 0.04 (v2 0.52). Same name and id (47014), same
     format; v2 kept in `rejected/`. Force Wave, Rune detonate and Reaver impact were checked for the same mistake
     and left as they are (their glass chord rings low under the blast; the README says why).
   - **Review**: `level_generation/sounds/arcane_school_v2_20261208/review/compare.html` (old beside new per sound,
     with what each is made of; self-contained in review/) and `review/index.html` (every take; a `choice:` in
     `picks.yml`, then `mix.py` and `install.py`, swaps a layer).
   Bound with phase 2B (2026-12-08):
   - **Sounds**: `spells.txt` 138 47007 (launch; the impact plays effect + 1, 47008), 139 47009 (place; detonation
     47010), 143 47015; Spell Reaver's burst 47005 where it strikes and Arcane Cage's break 47013 where a cage ends
     (`spawnSpellAreaVisual`, both worlds); the Time Stop loop 47016 under the stop, 47017 each second, 47018 for the
     last three, 47019 at the end (`GameplayFxService::updateTimeStopPresentation`).
   - **Effects**: recipes `arcane_*` (`ParticleRecipes`, chosen by spell id in `classifyProjectileRecipe`) bound in
     `engine/effects/projectiles.yml`: Magic Arrow and Arcane Missiles fly their own looks with their hits and light;
     Warding Rune lies as `arcane_rune_armed` and goes off as `arcane_rune_detonate` (a settled look now ends at once
     when its projectile goes off, `WorldFxSystem`, so the rune's circle does not linger; Fire Spike's mine too);
     Power Draw flies its shard and returns its thread; Force Wave and Mana Storm play along the cone from the party's
     feet, Spell Reaver its burst at the point, Time Stop its cast ring at the party (`spawnSpellAreaVisual`,
     `WorldFxSystem::spawnSpellImpactEffect` with a yaw); a cage ending plays `arcane_cage_break`. `spell_auras.yml`:
     139 `arcane_rooted`, 140 `arcane_power_draw` and the caster's `arcane_power_gain`.
   - **Time Stop screen** (lane V, 2026-12-08; replaced the first tint and pulses). Drawn by the world's screen pass,
     under the HUD: `CinematicGrading` runs a Time Stop variant of `fs_cinematic_grading.sc` (`TIME_STOP=1`, numbers
     in `u_timeStop[6]`, the sigil on stage 3) while a stop shows, even with every post effect off, then the shards
     and cracks (`vs/fs_time_stop_shard.sc`, transient buffers). Timeline, fracture and shard motion:
     `game/fx/TimeStopScreenEffect.{h,cpp}`, on the presentation's own clock; sounds and the dial:
     `GameplayFxService::updateTimeStopPresentation` / `renderTimeStopOverlay`. **Creation**: 1.1 s of gathering
     (the picture pulled inward, edges darkening, a glow at the centre), then at the impact a white flash, a chromatic
     split, a violet-white shockwave crossing the screen in 0.6 s with the colour drained behind its front (a cold
     violet-grey grade, `time_stop.sh`) and the great clock sigil (Codex master `time_stop_vfx/masters/`, installed as
     `engine/icons_x2/time_stop_sigil.png`) flashing large, slowly turning and fading by about 1.0 s; the dial then
     settles in at the top centre. **Held**: the drained grade, a soft vignette, the dial (hand sweeping once, seconds
     below). **Shatter**, started 0.55 s before the stop runs out: tension (pull, vignette), a procedural spider web of
     cracks spreading from the party's view centre over 0.25-0.51 s of `time_stop_end`, then the break with a white
     flash; the picture's shards fly out, tumble, glint and fall over 1.3 s while the colour returns in a ring from
     the centre. Sync constants: `TimeStopCastImpactSeconds` 1.10, `TimeStopEndShatterSeconds` 0.55,
     `TimeStopEndCracksFromSeconds` / `ToSeconds` 0.25 / 0.51 (`TimeStopScreenEffect.h`). A stop first seen more than
     0.5 s in (a loaded save) skips the creation. Co-op guests run the same presentation from the replicated stop (no
     record changed). Captures, previews, art and scripts: `level_generation/ui/arcane_school_20261207/time_stop_vfx/`
     (README). Frame cost (1600x900 window, oute3 at noon, per-second GPU medians): default settings 1.60-1.62 ms
     before, 1.56-1.67 ms during the stop (no change measurable); every post effect off 1.62 ms before, 2.57 ms during
     (the forced world target and its pass, about +1 ms). The sigil's first decode (about 40 ms, once a session) runs
     on the cast's frame. Tests: `--test-case='*Time Stop screen*'` (5 cases).
   - **Left**: (the cage, root and mark holds are bound since phase 7, lane E) the held looks need the world to follow
     their state and are not bound: `arcane_cage` (the bars while a cage holds), `arcane_time_stop_hold` (the ring round the party), `arcane_time_frozen` (a frozen monster) and
     `arcane_mark_hold`; `EffectDefinitionLoaderTests` lists them as held. The area looks of a co-op guest's cast are
     seen by the host and that guest, not by the other guests (the cage break, driven by the actor records, is seen
     by all). `arcane_missiles_charge` (47006) is unused.
5. **Guilds and teachers** (house type, house rows, maps installed with EnterHouse, interiors, teacher NPCs and topics,
   MM9 trainers). Status: done 2026-12-08, the five town maps included (doors enter houses 1608-1612: `house:` in
   `level_generation/projects/arcane_guilds/maps/placements.yml`, rebuilt, baked and installed with that project's
   `install.py`, receipt `review/installation.json`; door scenarios pass on the installed assets_dev; 0 stale bakes).
   Installed by `build/tmp_arcane/p5/install_phase5.py` (exact row additions, temp file + rename, each table's line
   endings kept):
   - **Free Haven building** (2026-12-08): `outc2` rebuilt with the `mm6_guild` variant `freehaven` (fieldstone hall,
     shingle hip roof with a violet slate cap, stone platform, obelisks; textures `arc6fhdr`, `arc6fhwin`) in the town's
     own style; New Sorpigal keeps the brick hall; reinstalled, 0 stale bakes, door scenario passes on assets_dev.
   - **Guild houses** (`house_data.txt`, type `Arcane Guild`, proprietor title Guildmaster, open 6-18; rule 9 = spells
     1-7, rule 10 = spells 1-11): 1608 Initiate Guild of the Arcane, New Sorpigal (map 151, rule 9, Severin, portrait
     0079, price 1.5, MM6 restock 2); 1609 Adept Guild of the Arcane, Free Haven (144, rule 10, Merrick, 0079, 3);
     1610 Initiate Guild of the Arcane, Harmondale (63, rule 9, Ormund, 0762, 2, restock 14); 1611 Master Guild of
     the Arcane, Bracada Desert (67, rule 10, Caedmon, 0762, 4, skill price 2, restock 28); 1612 The Arcane Guild,
     Ravenshore (2, rule 10, Cassius, 2175, 3, skill price 1.5, restock 14). The MM6 and MM7 guilds share one portrait
     each, as the originals' guild ranks do. `house_animations.txt` 1608-1612 (video, portrait, type; no sounds) and
     `house_movies.txt` 488 `arc6int`, 489 `arc7int`, 490 `arc8int`. The interiors are copied (0644) to
     `assets_dev/worlds/mm6|mm7|mm8/videos/Houses/arc6int|arc7int|arc8int.ogv`. Sound base 0: the proprietors are
     silent (the guild voices of the originals name their own guilds). MAW: `content/house_data_patch.txt`
     `1608..1612 Open 5`.
   - **Teachers** (`npc.txt` 1225-1235, Arcane priced as Light and Dark: 2000 / 5000 / 8000 gold at rank 4 / 7 / 10;
     `teacher_topics.txt` skill 49):
     - MM6: Mirela Hastwind 1225 (portrait 0320, house 1228 New Sorpigal) and Oswin Marrowby 1226 (0087, house 1241)
       teach Expert (topic 1795) and name the Master (hint 1798); Ezra Hallowmere 1227 (0090) teaches Master (1796)
       and Grand Master (1797). No autonotes, as MM6. Ezra lives in Silver Cove (the user, 2026-12-08: Paradise
       Valley is too dangerous for the way there): new house 1613 (rich room 443 `roomrch1`), behind the door of
       `outd1` bmodel 64 "1 rich houseS_1" face 5 at (10476, -10920), which had neither the clickable flag nor an
       event. The overlays `worlds/mm6/maps/outd1_arcane.scene.yml` (attributes 0x2000200 as the house's copies, event
       700) and `worlds/mm6/events/maps/outd1_arcane.lua` (event 700 enters 1613) wire it; the face change is in
       outd1's layout identity, so a save's Silver Cove state resets once. `tools/trainer_places.py` now reads overlay
       scripts and the world's overlay scenes. `tests/scenarios/arcane/mm6_arcane_teachers.yml` uses the door from the
       street (hover "House", use).
     - MM7: Rowena Starwright 1228 (0797, Bowes Residence 1105, Harmondale) and Corvin Spellwick 1229 (0753, Benson
       Residence 1119, Bracada Desert) teach Expert (1799) and name the Master (hint 1802); Maelis Veilmont 1230
       (0840, Eversmyle Residence 932, Erathia) teaches Master (1800) and names the Grand Master (hint 1803); Alaric
       Thornquill 1231 (0763) teaches Grand Master (1801) as an immobile friendly actor in the School of Sorcery's
       entrance hall, `assets_dev/worlds/mm7/maps/7d14_arcane.scene.yml` (actor 4, sector 13, group 0). The overlay
       changes 7d14's layout identity: a save's 7d14 state resets once.
     - MM8 (greeting 49): Thalric Runebinder 1232 (1436, Hostel 900, Ravenshore) and Bazil Sigilmark 1233 (1101,
       Aislen's House 879, Dagger Wound) teach Expert (1804); Velka Hexwright 1234 (1235, House of Benefice 594,
       Shadowspire) Master (1805); Ithilar Starweave 1235 (2118, Greydawn Residence 533, Alvar) Grand Master (1806).
       Each names the other two (hints 1807 Thalric, 1808 Velka, 1809 Ithilar).
   - **Topics and texts**: `npc_topic.txt` 1795-1809 (the hints with the `teacher hint` column, so they write the
     autonotes), replacing the empty placeholder line 1795; `npc_topic_text.txt` 2715-2729, after the 2714
     placeholder. **Autonotes** (`english/autonote.txt`, category teacher): Antagarich 697 Rowena, 698 Corvin, 699
     Maelis, 700 Alaric; Jadame 701 Thalric, 702 Bazil, 703 Velka, 704 Ithilar, written by
     `teacher_autonotes.txt` for each lesson and hint topic.
   - **Trainer directory**: `tools/trainer_places.py` (`SKILL_COUNT = 50`, write by rename) adds the houses 533, 594,
     879, 900, 932, 1105, 1241 and 1386 to `trainer_places.txt` (`--check` passes). Alaric (house 0, an actor) is not
     listed, as no MM6-MM8 actor teacher is; his autonote still names him.
   - **MM9 decision**: MM9's Elemental school takes OpenYAMM's Arcane school beside Fire, Air, Water and Earth.
     Trainers: `generate_mm9_skill_trainers.py` `ADDED_SKILLS["Elemental"] = "ArcaneMagic"`, so the Elemental
     trainers (Peterk Olin 170 and Bryan Hrutssen 273, Expert and Master; Gudlaug Eitrissen 404, Grandmaster) teach
     Arcane Magic too. The generator's `mm9_rude_id` pattern now accepts the quoted key of the current scene files
     (with it the installed table was reproduced exactly before the change). Books: `mm9_spellbooks.py` makes MM9
     books for spells 133-143 at ids 10889-10899 (`World:mm9`, the mastery icons, copies of the engine's MM8 and MM6
     Arcane books; no random weights, so they are sold, not found). Vendors (`generate_mm9_vendors.py`, stock
     generation 8, so saved MM9 stock is regenerated once): the Elemental shops (Fre's Rain 138, Hanndl's Anger 344)
     and the every-school shops (12, 50, 99, 285, 500) sell them and teach Arcane Magic in Learn Skills; Rober's
     Magic (285) stocks every Expert and Master Arcane book, Hallvard's Tomes (500) every Master and Grandmaster one.
     School counts: All 10, Elemental 5. Installed by rename: MM9 `items.txt`, `vendors.txt`, `vendor_stock.txt`,
     `state/vendor_stock_audit.yml`, `skill_trainers.txt`, `import/skill_trainer_audit.yml` (its schedule
     destinations read "unresolved_missing_raw_object_inventory": `assets_dev` maps have no `raw_objects.yml`, an
     older drift). `tools/mm9_site/build_site.py` names the Arcane books' school. Tests updated:
     `test_import_mm9_items.py`, `test_generate_mm9_vendors.py`, `test_generate_mm9_skill_trainers.py`,
     `tests/Mm9RudeDialogueTests.cpp` (6342 stock rows, generation 8).
   - **Scenarios** (all pass): `tests/scenarios/arcane/mm6_arcane_teachers.yml` (Expert, hint, Master, Grand Master;
     gold), `mm6_arcane_guild_shop.yml` (house 1608 opened by `evt.EnterHouse`, buys an Arcane book for 1500),
     `mm7_arcane_teachers.yml` (Rowena, autonotes 697 and 699, Alaric in 7d14 for Grand Master, house 1611's stock),
     `mm8_arcane_teachers.yml` (Thalric, autonotes 701, 703, 704, house 1612's stock),
     `mm9_arcane_trainer_and_books.yml` (Peterk Olin's Expert Arcane Magic; Hallvard's 40 books; Learn Arcane Magic).
   - **Left**: proprietor voices; Alaric in the trainer directory (needs actor teachers there); the 2714 and 1795
     placeholders are no longer the last rows of their tables.
6. **Checks** (unit tests, scenarios per spell, Standard and MAW, solo, turn-based, co-op two-game scenario).
   Status: done 2026-12-08 with the last code (phase 2B's runs): unit suite 3485/3485; `tests/scenarios/arcane/` and
   `turn_based/` 50/50; `tests/scenarios/coop/run.sh` 104/104 with and without `COOP_LINE`; spell-tagged and MAW
   ruleset scenarios 89/91 (`maw_dragon_release` and `maw_solo_multishot_carnage_no_flinch` fail without casting a
   spell: another session's MAW event edits and a spawn offset). The five guild door scenarios pass on the installed
   assets_dev. Localization: `tools/l10n.py extract` + `update` run 2026-12-08 after all phases, then the school's
   texts (and every other missing engine and MM6–MM9 text) drafted in all eight languages: the gap fill of 2026-12-08
   in `docs/LOCALIZATION.md`. `check` lists only the older font-coverage and joined-Lua items.
   - **Left overall**: new book pictures (the Dark books' for now); proprietor voices;
     Alaric in the trainer directory; the held Time Stop looks; a co-op guest's area visuals and volleys across saves
     (CO-229); sound 47006 (missiles charge) unused; no EVT skill variable for Arcane.
7. **Play feedback fixes, lane E** (2026-12-08; items 1-7 and round 2's 9, 10, 12 and 13 of
   `arcane_implementation/FEEDBACK_20261208.md`). Captures (engine-native, HUD off but the spellbook's):
   `level_generation/ui/arcane_school_20261207/fixes_20261208/` (tours in its `tours/`).
   - **1 ClickSkill**: the legacy click (and ClickMovingSelector, StartMainChoice02/03, each in its 6/7 copies) is IMA
     ADPCM with less data than one 512-byte block, which SDL decodes to nothing; re-encoded from the legacy original as
     16-bit PCM by `build/tmp_arcane/laneE/fix_clickskill.py`. `AudioSystem` now warns once and stays silent for a clip
     that decodes to zero bytes instead of handing SDL a null buffer.
   - **2 Force Wave silent**: the cast sound was queued and played; the v1 clip itself was 99 % below 150 Hz (lane S's
     v2 fixes it). Indoors a spell's impact sound (sound id + 1) never played: the indoor impact now picks it as
     outdoors does (every indoor spell impact). `tests/scenarios/arcane/standard_cast_sounds.yml` and
     `maw_cast_sounds_solo_indoor.yml` cast each Arcane spell through the UI and assert its sound.
   - **3 Ground selector**: Arcane Cage and Warding Rune aim with the floor marker Starburst and Meteor Shower use, in
     arcane violet (`GameplaySpellTargetingOverlayRenderer::resolveAreaMarkerVisualPolicy`: cage 3/4 m by mastery,
     rune 3 m); the rune lands where clicked. Console `projectile aim <spell> [skill] [mastery]` readies one.
     Scenario `standard_ground_target.yml`; captures 01-04, 11, 12, 13.
   - **4 and 10 Held looks**: `spell_auras.yml` `creature_hold` (`ArcaneSpell::HoldLooks`, `WorldFxSystem::
     setActorHoldFx`): 141 `arcane_cage_hold` (bars on every caged monster), 139 `arcane_rooted`; a cage ending plays
     `arcane_cage_break` (reworked: shards, rune flare) and 47013. A settled trap (Warding Rune, Fire Spike) now shows
     its bound `settled` look (`arcane_rune_armed`, `fire_spike_mine`) from placement until it goes off
     (`WorldFxSystem::syncTrapSettledEffects`; before, only flying projectiles had it). The area `arcane_cage` effect
     is unused. Captures 05-10, 11_rune_armed_outdoor, 14, 15.
   - **5 Magic Arrow**: `spells.txt` 133 sound 47020 (`arcane_arrow_cast`), its impact 47021 (id + 1).
   - **6 Silence**: a silenced monster whose attacks are magical missiles had nothing it could use and stood still;
     while silenced such a missile becomes a physical blow of the same dice
     (`GameplayActorAiSystem.cpp` `silencedMagicalShotsBecomeBlows`), so the caster closes in and strikes. Scenario
     `standard_silenced_caster_fights.yml`.
   - **7 Mana Storm**: 7 m (Grandmaster 9 m), angle unchanged (`ArcaneSpellRules.h`); Standard 15 + 2-6 a point (Inferno
     12 + 2), MAW 10 + 1-11 (Inferno 10 + 1-5). Study rows updated. Unit test `*harder than inferno*`, scenarios
     `standard_mana_storm.yml`, `maw_mana_storm.yml`.
   - **9 Spell Reaver** targets a monster as Implosion does (`PartySpellSystem` rule Actor + AreaEffect; quick cast
     takes the monster in view, `GameplaySpellService::isQuickCastable`); the burst centres on it at its height.
     Scenarios `standard_spell_reaver.yml`, `maw_spell_reaver.yml`, `standard_indoor.yml` cast it at a monster.
   - **12 Arcane Mark**: `spell_auras.yml` 136 `creature_hold: arcane_mark_hold` (`ArcaneSpell::HoldMark`): the sigil
     hovers over the marked monster's head while the mark lasts (raised to clear a 3D creature's head), follows it and
     moves with a Grandmaster mark's jump. `SpellAuraEffectBindings::findOwn` (no default) keeps a held spell from
     playing the default debuff look. Captures 17, 18.
   - **13 Spell cooldowns**: one data-driven place, `spells.txt` column **Cooldown Seconds** (index 34; MAW patches
     keep it): Arcane Cage 15 s, Time Stop 30 s (2026-12-08), every other spell 0. `game/party/SpellCooldowns.{h,cpp}`: a character's
     `spellCooldowns` (spell id, seconds left), started by a cast paid from the caster's spell points (scrolls,
     hirelings and debug casts have none), checked before such a cast, which is refused at no cost with "{spell} is
     ready again in {seconds} s" (`Engine::tr`). Real seconds, run by `Party::advanceTimedStates` (game seconds / 30):
     while the world runs, through rests, and in turn-based play by each completed turn (213 ticks, 1.66 s; 15 s are
     ten turns). Cage recovery stays at 120 ticks (2 s; the user's 3 s would be 180). Saved: **SaveVersion 212**
     (`SaveVersionSpellCooldowns`; older saves start with none); the save-cut tests (`RulesetTests`
     `eraseArcaneTimeStop`, both `MawSync37601b87*` 207 tests) cut the empty list. Co-op (**ProtocolVersion 27**): the
     host's character keeps it (`mergeMember` takes the host's list), the seconds travel in the vitals
     (`CharacterVitals::spellCooldownSeconds`), a guest's copy refuses too. Shown darkened from the top with the
     seconds left (`GameplayObsidianPainter::spellCooldown`) on the spellbook's spells (both page kinds), the Battle
     Orders quick keys and orders, and the solo action bar's spells (as talents' cooldowns); the spell inspect
     popup (right click) names the cooldown under the damage line, "Cooldown: 30 s (ready again in 26 s)" while it
     runs, read each frame (`GameplayPartyOverlayRenderer`). Scenario step
     `cast_spell: {keep_cooldown: true}` (the step clears cooldowns otherwise). Tests: unit `*cooldown*`, `co-op net: a
     spell's cooldown*`; scenarios `standard_cage_cooldown.yml`, `maw_cage_cooldown.yml`,
     `standard_cage_cooldown_turn_based.yml`, `coop/net_guest_arcane_cage_cooldown.yml`. Capture 16.
   - **Runs** (2026-12-08, after all of it): unit suite 3494/3494; `arcane/` and `turn_based/` 57/57; spell-tagged
     and MAW ruleset scenarios 87/91 (`maw_dragon_release` and `maw_solo_multishot_carnage_no_flinch` as before;
     `maw_solo_chaining_arrows` and `maw_solo_talent_targets_indoor` failed under four parallel runs and pass alone);
     `tests/scenarios/coop/run.sh` 105/105 with and without `COOP_LINE="40 10 0"`.
8. **School enchantment** (2026-12-11; brief `summoner_implementation/FOLLOWUP_SCHOOL_ENCHANTS.md`, the full entry in
   SUMMONER_IMPLEMENTATION.md "School enchantments"). Rings and amulets "of Arcane Magic": Standard's special 74 (half
   the trained Arcane Magic, `SpecialItemEnchantKind::ArcaneMagic`), MAW's 81 (item power / 4 + 5, at most the trained
   skill; inspect line "Arcane Magic Skill +N"), rolled as "of Fire Magic" is in both rulesets. Every Arcane spell
   already reads the skill with its item bonus (`resolveSpellSkill`): Arcane Mark's length, the damage and the other
   numbers rise with the ring. Tests: `SchoolEnchantTests` (Magic Arrow's damage), `arcane/standard_school_enchant`
   and `maw_school_enchant` (Arcane Mark 600 s, 900 s with the Standard ring, 1200 s with MAW's at power 20).
