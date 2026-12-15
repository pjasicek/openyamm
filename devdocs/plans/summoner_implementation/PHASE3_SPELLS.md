# Summoner phase 3: the other Summoning spells (brief, 2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, then [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(decisions; the phase 1 and 2 progress entries: the pet record, `SummonerPetRules`, `SummonerPetRuntime`, `pets.yml`,
the global orders), [CLASSES.md](../../hotn/CLASSES.md) "The Summoner" (the school table and "How the pet behaves"),
and [ARCANE_IMPLEMENTATION.md](../ARCANE_IMPLEMENTATION.md) phase 2 (how Arcane's spells were built: numbers in a rules
header, cast routing in `PartySpellSystem`, per-actor state, saves, co-op, turn-based, scenarios). Never run git
commands. Another agent builds the pet HUD at the same time (phase 5: `game/ui/`, layouts, art); stay out of the HUD
files, and never revert changes you did not make.

## The spells (ids, mastery, effect; Standard and MAW numbers are yours to propose, in one constants block and the
layer's spell rows, calibrated later in phase 7)

| Id | Mastery | Spell | Effect |
|---|---|---|---|
| 145 | N | Ward Ally | a damage shield on each of the caster's pets: absorbs an amount from skill and Personality, for 30 s |
| 146 | N | Mend Ally | heals the caster's pets (all of them; amount from skill and Personality) |
| 148 | E | Empower Ally | timed: the caster's pets deal more damage and attack faster |
| 149 | E | Swap | the caster and one pet (the nearest, or the one under the crosshair) trade places; solo: the hero; party: the whole party moves to the pet's place and the pet to the party's (check indoor floors and walls as Blink/teleport do) |
| 150 | M | Spirit Link | timed: a share of the damage the caster takes goes to a living pet instead (party: the caster only) |
| 151 | M | Bulwark | the Beast taunts: hostiles within 768 attack it for a few seconds (bosses half); a Fiend cannot (refused if the caster has no Beast) |
| 152 | M | Sacrifice Ally | a pet bursts for a share of its remaining HP as area damage around it; the pet dies; its kind's summon cooldown resets |
| 153 | M | Conjure Swarm | three lesser minions for 20 s (the Novice tier of the last pet kind called), following the same global orders; not counted against the pet cap |
| 154 | G | Greater Summoning | a champion for 30 s (the Beast's: an elemental lord, the earth elemental's top tier at 1.5x scale; the Fiend's: the Devil's top tier at 1.5x), once per rest; follows the global orders |

## Work

- Rules and numbers: `game/gameplay/SummonerPetRules.*` or a new `SummoningSpellRules.h` (constants block, pure
  functions, unit-tested), the layer's spell rows (Standard and MAW) with costs, recovery, cooldowns.
- Cast routing for 145-154 in `PartySpellSystem` (remove the phase-1 refusal for each spell as it lands); timed pet
  buffs on the pet record (saved; next SaveVersion) and applied to the body; Swarm and Champion as timed pets in the
  pet runtime (expire, not saved past a load or saved with their remaining time: choose and record).
- Co-op: the host carries out guest casts (as phase 2's summon); replicate what the body shows.
- Turn-based: each spell works as one action; timed effects count down per turn as the Arcane ones do.
- Effects and sounds: bind existing effects and sounds that fit (the effect library, `spell_auras.yml`, `sounds.txt`);
  list in the progress entry which ones phase 6 should replace.
- MAW: its spell rows and any MAW-specific cost or reservation rules (Swarm/Champion are timed casts, not reserved).

## Tests

- Unit tests for every number and rule (`tests/SummonerSpellTests.cpp`).
- Scenarios `tests/scenarios/summoner/spells_*.yml`: each spell in Standard and MAW (party and solo where they
  differ), indoor and outdoor for Swap, turn-based for one buff and one summon, a co-op guest casting one spell.
- Regression: unit suite, `tests/scenarios/summoner/`, `arcane/`, `turn_based/`, `rulesets/`, `coop/` (with and
  without `COOP_LINE="40 10 0"`). Known failures before your work: arcane power draw (2), books (2), `standard_indoor`,
  rulesets `maw_solo_multishot_carnage_no_flinch`; `maw_endless_arena_level` is flaky under load.
- The user's `settings.ini` has `unlimited_mana=true` under [debug]: not yours; set mana explicitly in scenarios.
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`.

## Report (under 400 words)

What works, numbers chosen, tests with counts, open points. Update `SUMMONER_IMPLEMENTATION.md` "Progress" (phase 3).
