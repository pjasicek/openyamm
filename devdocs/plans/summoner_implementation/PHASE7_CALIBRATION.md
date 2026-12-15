# Summoner phase 7: calibration (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(every Progress entry; the numbers live in `assets_dev/engine/layers/summoner/pets.yml`, the layer's spell rows
`spells.append.txt` and its ruleset patches, `game/rules/SummoningSpellRules.*`, `game/gameplay/SummonerPetRules.*`,
the Command talents in `talents.yml`), [CLASSES.md](../../hotn/CLASSES.md) "Calibration" and "How to measure and
calibrate", and the MAW simulations: `devdocs/maw/solo_sim/README.md`, `RESULTS.md`, `CURVE_RESULTS.md`, `harness/`,
`scripts/`, `validation/`. Never run git commands; never revert changes you did not make (a flying-pets task and
phase 6 presentation run at the same time: stay out of the pet runtime code and effects; you own the numbers).

## Goal

The Summoner lands inside the spread of today's classes, never above the strongest (MAW's Dragon and Seraph), in:

1. **MAW solo**: add the Summoner to the solo simulation with its pets modelled from the real rules (`pets.yml`
   scaling, MAW reservation of 20 % SP, the GM pair at 0.75 each, Swarm and Champion as timed pets, Mend/Ward/Empower/
   Spirit Link as the spells a player would keep up; the Command path's talents in the solo run as a solo player would
   take them): clear time and survival at levels 10/50/200/500 on all eight difficulties, against the same monster
   groups the other classes face. The pet is an extra attacker and an extra target (monsters split their attention as
   the game's target policy does: read it, do not guess).
2. **MAW party**: the party-of-five run with one member swapped for a Summoner: clear time and damage taken within
   about ±10 % of the member replaced (try replacing a Sorcerer and a Cleric); two and three Summoners as a stress
   case (report, the bound is only for one).
3. **Standard**: Standard has no balance model; build a damage-per-second and effective-HP table from the same
   harness at levels 10/30/60 against Knight, Sorcerer, Archer and Cleric (Standard formulas), and back it with a few
   headless fights (`./build/game/openyamm --headless-run-scenario`, e.g. a Summoner party vs a Sorcerer party
   clearing the same spawned group; measure time and damage taken).
4. **Tune** only the Summoner's numbers (pet shares, Intellect/Personality factors, spell numbers and costs, Command
   talent values, the GM pair share) in their data files; never change other classes or MAW's tables. Every change
   rerun in the simulation. Validate the simulation against a few real headless runs as `validation/` does (pet damage
   and pet deaths in game vs simulated).

## Deliverables

- The simulation extensions (in `devdocs/maw/solo_sim/` beside the others, documented in its README), results in a
  `SUMMONER_RESULTS.md` there (tables and a short reading), the tuned numbers, unit tests updated for changed numbers,
  CLASSES.md's numbers updated, a Progress entry (phase 7) in `SUMMONER_IMPLEMENTATION.md`.
- A results page published as an Artifact (claude-artifacts `publish_files`; read the guide's pages topic first):
  charts of the Summoner against the other classes, solo and party, before and after tuning.
- Regression after tuning: unit suite, `tests/scenarios/summoner/`, `rulesets/` (known failure before this work:
  `maw_solo_multishot_carnage_no_flinch`; load-sensitive: `maw_endless_arena_level`, `pets_standard_party`). Scenario
  suites from a private copy of the binary (other sessions relink).
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`; game runs `tools/heavy.sh 6`; heavy simulation runs
  through `tools/heavy.sh` with a sensible cap.

## Report (under 350 words)

Where the Summoner landed before and after, what changed, the Artifact link, open points.
