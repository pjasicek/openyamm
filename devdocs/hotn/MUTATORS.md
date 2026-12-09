# Mutators: difficulty, density and bosses (from Doomfall)

Status (2026-12-08): design. Part of [the HotN project](README.md), phases H1 and H2.

Three sliders chosen at party creation, applied on top of whichever ruleset the game uses (Standard or MAW), saved
with the game and fixed after the start. They need no art and work in every world.

## What Doomfall does (source behaviour)

Read from Doomfall 5.4's Lua (`Scripts/General/zzzzHOTN-DifficultySettings.lua`, `zzzHOTN-PseudoSpawnMonster.lua`,
`zzzHOTN-PseudoSpawnBoss.lua`, `zzzHOTN-BOSS.lua`, `Scripts/HOTN_Boss/*.lua`; local copy in `reference/hotn_mods/`).

| Slider | Levels | Effect |
|---|---|---|
| Difficulty | 12: Piece of Cake, Very Easy, Easy, Vanilla, Hard, Hell, Doom, Nightmare, Cataclysm, Extinction, Annihilation, Doomfall | Monster HP x0.25 to x4 (bosses x0.5 to x7). From Hard up, damage gets a flat bonus of +3 to +245 chosen by the **map's average monster level**, and speed x1.03 to x1.3. No change to AC, resistances, spells, experience or gold. Applied after load by a tick scanner, so it stacks with MMMerge's Bolster (which Doomfall turns off by default) |
| Density | 9: Vanilla, Light, Plenty, Abundant, Horde, Legion, Swarm, Overrun, Flood | Clones live monsters in pairs within 96 units of an anchor (tier odds 50/35/15 %) up to a share of the 1500-monster limit: Light adds 75, Flood up to about 1200; small maps get a quarter to half. A hand-written allow-list per map (about 150 maps) names which families may be cloned. Once per map, rolled again when the map refills. Experience x1.0 to x0.1 and gold x1.0 to x0.3 on every monster of the map (a toggle, on by default) |
| Bosses | 0-8 | Per map, by population, capped at 50. A boss is the C tier of a common family; 85 % get one of 51 weighted affixes, 15 % an elite combo of 2-4 affixes with HP x1.25 or x1.5. Name "<Affix> <Monster>", drawn x1.25 (a memory hook), gold dice x3, no extra experience or loot, not synced in co-op |

Also in its menu: auto-repair (a party member with the Repair skill fixes one broken item every 2 game minutes) and
friendly-fire protection (party damage to non-hostile monsters is 0).

Known weaknesses we do not copy:

- Cloning at load puts monsters in doors, water and walls. MAW's design rejected it for that reason
  (`devdocs/maw/MM9_BALANCE_DESIGN.md`, around line 140).
- Damage by the map's average level makes a rat on a high-level map hit like its neighbours.
- Seven affixes are stubs or switched off, one is missing, several have bugs (double-counted Bleeder damage, a 90°
  knockback, two affixes sharing one state).
- Bosses are not synced in co-op; difficulty refills a monster's HP when it re-applies.

## Our design

### The options

A `GameMutators` record inside `RulesetSelection` (`game/content/RulesetOptions.h`; saved at `SaveGame.cpp:5686`, save
version bump), shown in its own section of the Rules panel (`NewGameScreen::drawRulesPanel`, layout
`gameplay/ruleset_rules`) for every ruleset, Standard included, read-only in the in-game settings, on the Load screen
badge (`describeRulesetSelection`) and in co-op admission. Default: everything off, so an unchanged game is exactly as
today.

| Field | Values | Default |
|---|---|---|
| `difficulty` | Very Easy, Easy, Normal, Hard, Brutal, Nightmare, Doom (7) | Normal |
| `density` | Normal, Light, Plenty, Horde, Legion (5; more after the performance pass) | Normal |
| `bosses` | Off, Rare, Some, Many, Swarm (5) | Off |
| `density_rewards` | scale experience and gold with density | on |

Names go through `Engine::tr()`. Fewer, clearer levels than Doomfall's twelve; the numbers live in one data file,
`assets_dev/engine/data_tables/mutators.yml`, so balance is tuned without code.

### Difficulty

Applied in the non-virtual wrapper `MonsterRules::resolveMonster` (`game/rules/MonsterRules.cpp:12`), after the
ruleset's own resolve and the co-op health factor already there, so it holds under every ruleset and every spawn path
(placed, encounter, summoned, refilled).

| Level | HP | Damage (dice and bonus) | Speed | Spell skill |
|---|---|---|---|---|
| Very Easy | x0.5 | x0.6 | x1.0 | x0.75 |
| Easy | x0.75 | x0.8 | x1.0 | x0.9 |
| Normal | x1.0 | x1.0 | x1.0 | x1.0 |
| Hard | x1.5 | x1.25 | x1.05 | x1.1 |
| Brutal | x2.0 | x1.5 | x1.1 | x1.2 |
| Nightmare | x3.0 | x1.8 | x1.15 | x1.3 |
| Doom | x4.0 | x2.2 | x1.2 | x1.4 |

- Multipliers, not a flat bonus by map level: every monster keeps its own place in the curve.
- Experience and gold are not touched by difficulty (as in Doomfall); keep the HP factor out of
  `gameplayBolsterRewardMultiplier`, or Standard's experience would grow with it.
- Under MAW the slider is offered too and multiplies MAW's result; MAW's own difficulty stays the main control. The
  Rules panel says so.
- A starting table of numbers; H1 ends with a balance pass on a fresh party through New Sorpigal, the Goblinwatch, and
  one mid-game dungeon of each world.

### Density

Two sources, both safe by construction:

1. **Spawn points** (cheap, every MM6-8 map): a count factor on the map's `encounter1-3` minimum and maximum
   (`game/tables/MapStats.h:31-94`) next to `adjustMapEncounters` (Outdoor `OutdoorWorldRuntime.cpp:5203`, Indoor
   `IndoorWorldRuntime.cpp:4137, 4294`). Spawn points were placed by the original designers, so more monsters there is
   always valid ground.
2. **Placed-monster reserves** (H2): offline-generated copies of placed monsters, checked by the same rules as
   `tools/maw/mm9_pack_reserve.py` (no doors, plates, water or walls; floor reachable). Today reserves exist only for
   MM9 and Xeen dungeons, indoors, and load only in MAW games (`<stem>_zz_maw.scene.yml`, `pack_reserve`, parsed at
   `IndoorSceneYml.cpp:2634`, applied in `IndoorWorldRuntime::materializeInitialMonsterSpawns`, `:27493`). H2 moves
   them to engine scope, generates them for MM6-8, adds outdoor support in `OutdoorWorldRuntime`, and lets
   `packDensityFactor` combine MAW's factor with the mutator's.

| Level | Spawn-point factor | Reserve factor |
|---|---|---|
| Normal | x1 | 1.0 |
| Light | x1.5 | 1.25 |
| Plenty | x2 | 1.5 |
| Horde | x3 | 2.0 |
| Legion | x4 | 2.5 |

- **Rewards**: with `density_rewards` on, experience and gold per kill are divided by the level's monster factor
  (x1, 0.75, 0.55, 0.4, 0.3), at `Party::grantMonsterKillExperience` (`Party.cpp:4041`) and the two corpse-gold sites
  (`OutdoorWorldRuntime.cpp:23013`, `IndoorWorldRuntime.cpp:23889`).
- **Saves**: reserve copies are part of the map's initial state, so a map's layout identity follows the density level
  (`devdocs/SAVED_MAP_STATE_IDENTITY.md`); changing it is impossible after the start anyway.
- **Performance gate before more levels**: about 7-18 µs per active monster per AI step and 157 µs for 200 actors
  (`devdocs/mm9_rework/monster_ai/OPENYAMM_AI_CURRENT.md:306`); New Sorpigal already holds about 230 monsters; co-op
  sends about 30 kB/s for 100 moving monsters. Measure New Sorpigal, 6d01 and one MM8 outdoor map at x3 and x4 (FPS,
  AI time, memory, co-op bandwidth) before adding Doomfall's "Swarm" and "Flood".

### Bosses

**One affix catalogue for MAW and the mutator.** MAW's 14 affixes live inside its combat and monster rules today
(`game/rules/maw/MawMonsterRules.h:47-55`, data in `devdocs/maw/data/bosses.yml`). Lift them into a shared
`BossAffixes` system with the affix id saved on the actor, and describe affixes as data
(`assets_dev/engine/data_tables/boss_affixes.yml`): a small set of parameterised kinds and named presets.

| Kind | Doomfall presets | MAW presets | Engine support today |
|---|---|---|---|
| On-hit condition | Enfeebler (Weak), Morpheus (Asleep), Terror (Afraid), Brewmaster (Drunk), Horror (Insane), Paralyse, Petrify, Voodoo (Zombie), Venomous, Plagueborn, Punisher (Eradicated under 30 %) | Venomous, Plagueborn, Fixator (Weak) | conditions exist; `spell_conditions` modifier is the pattern |
| On-hit damage | Bleeder (+10 % of max HP), Smasher (33 % x3), Lifedrinker, ManaVampire, Souldrinker (ages) | Exploding | new kind |
| Defence | Elusive (33 % parry), Diamondskin, Stormshell (only melee hurts), Thorn, Reflecting, Adamantite | Thorn, Reflecting, Adamantite | MAW code |
| Aura (timer, radius) | Immolator, Stinky, Leecher, ManaLeecher, Mudguard (slows), Demoralizer, Shadow, Watcher | Leecher, Shadow | MAW code (`updateMonsters`) |
| Movement | Blinker, VoidStalker, Swapper, Puller, Ironram, Skyshaker, Swift | Swapper, Puller, Swift | `blink`, `charge` modifiers; MAW code |
| Summons | Summoner, Clayey (adds at 80/60/40/20 % and on death), Broodlord | Summoner, Broodlord, Broodling | `summon` in actor scripting |
| Healing | Healer, Regenerating, Survivor (one full heal) | Regenerating | MAW code |
| Ally auras | Chieftain, WrathAnimator, Veilmaster, Woundweaver, PainDiffuser, ShellGuardian (off in Doomfall) | — | later; `ward` heals in actor scripting are close |

- **Who and how many**: per map at first entry and at each refill, ceil((hostile monsters - 30) / N) bosses with N from
  the slider (Rare 200, Some 120, Many 60, Swarm 30), capped at 20. Candidates: hostile, unnamed, not AI "Wimp", not a
  quest monster; the boss takes the C tier of its family.
- **Elite**: 15 % of bosses take two or three compatible affixes from a combo list; HP a further x1.25.
- **Stats**: HP x2.5-4, damage x1.2-1.4 (MAW's curve), after the difficulty slider.
- **Saved per actor**: a new `ActorMutatorFacts` (affix ids, elite flag, seed), separate from `ActorRulesetFacts`, so
  "empty under Standard" keeps its meaning. Travels to co-op replicas with the actor record.
- **Presentation**: name "<Affix> <Monster>" through `tr()` with placeholders; the boss skull and an affix badge on the
  health bar (`healthBarBadges`); drawn x1.3; a colour overlay per affix kind (the actor material overlay of
  [MODELS_3D.md](MODELS_3D.md), shared with Rise of Baa's infected); aura affixes show a ground effect from the effect
  library. Non-virtual wrappers combine ruleset and mutator for name, badges and scale.
- **Rewards**: gold x3, one guaranteed item one level above the map's (MAW's rule), experience x2. Doomfall gives no
  extra experience, which makes bosses a pure cost; ours should pay.
- **MAW**: mutator bosses are off under MAW until decided otherwise (README, D3).

### Quality-of-life options

Not part of the first build. If wanted later: auto-repair as an option on the existing Repair skill, and friendly-fire
protection through `CombatRules::harmsFriendlyActors()`.

## Work items

| # | Item | Size | Where |
|---|---|---|---|
| M1 | `GameMutators` in `RulesetSelection`, save version, Load badge, admission | S-M | `RulesetOptions.h`, `SaveGame.cpp:5686`, co-op admission |
| M2 | Rules panel section for every ruleset; locked after the start | M | `NewGameScreen.cpp:2206`, `MainMenuScreen.cpp:905` |
| M3 | `mutators.yml` and its loader | S | `GameDataLoader` |
| M4 | Difficulty in `resolveMonster`, kept out of the reward multiplier; boss HP cap | S-M | `MonsterRules.cpp:12` |
| M5 | Spawn-point density factor | S | `adjustMapEncounters` call sites |
| M6 | Experience and gold scaling | S | `Party.cpp:4041`, corpse gold sites |
| M7 | `ActorMutatorFacts`, saved and sent to replicas | M | actor save record |
| M8 | Shared `BossAffixes`: MAW's 14 lifted, kinds and presets as data, MAW scenarios still pass | L | `game/rules/maw/`, new `game/gameplay/BossAffixes.*` |
| M9 | Mutator boss placement, elites, rewards | M | beside `placeMapMonsters` |
| M10 | Boss presentation wrappers; actor colour overlay | S-M | `MonsterRules.h:361`, `ModelRenderer` |
| M11 | Co-op: admission, replica presentation, a two-game scenario | S | `tests/scenarios/coop/` |
| M12 | Performance pass at x3/x4 | M | `tools/PERF_PROFILING.md` |
| M13 | (H2) reserves at engine scope, MM6-8 generator, outdoor reserves | L | `tools/maw/mm9_pack_reserve.py`, `IndoorSceneYml.cpp:2634`, `OutdoorWorldRuntime` |

## Tests

- Unit (doctest): factor maths per level, reward scaling, affix preset parsing and errors, elite combos.
- Scenarios, each under Standard and MAW (patterns: `tests/scenarios/rulesets/maw_bosses.yml`,
  `maw_map_boss_count.yml`, `maw_difficulty_change.yml`, `tests/scenarios/mm9/maw_density.yml`): a new game with each
  slider (`new_game_flow`), `assert actor_count` on New Sorpigal and a dungeon, save/load keeps bosses and affixes,
  a refill rolls new bosses, one scenario per affix kind (`spawn_actor ... boss_affix`).
- Co-op: `tests/scenarios/coop/run.sh` with and without `COOP_LINE`; a guest sees boss names, badges and scale.
- MM6/MM7/MM8 regression with every slider at its default: identical actor counts and stats to today.
