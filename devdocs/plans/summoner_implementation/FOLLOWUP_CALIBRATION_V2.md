# Summoner follow-up A: corrected simulation, two rule changes, retune (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md) (all
Progress entries, phase 7 above all), [PHASE7_CALIBRATION.md](PHASE7_CALIBRATION.md),
`devdocs/maw/solo_sim/README.md` and `SUMMONER_RESULTS.md`, `devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md`
("Also from the review"). Never run git commands; never revert changes you did not make.

Running beside you: a verification agent finishing edits in `devdocs/maw/solo_sim/harness/SoloHarness.cpp`
(removing `activateLayers()`) and `devdocs/maw/solo_sim/validation/` (+ their two generator scripts), and fixing
pet targeting (`pets_wall`, `maw_solo_talent_targets`). Do not edit those files until its "Verification 2026-12-11"
Progress entry appears in SUMMONER_IMPLEMENTATION.md (or `activateLayers` is gone from SoloHarness.cpp); start with
the reading and the code changes below. Two more agents run audits (monster targeting with pets; co-op): they own the
world runtimes' targeting and `game/coop/`; you own `devdocs/maw/solo_sim/`, `pets.yml` numbers,
`SummonerPets.*` number code and `SummoningSpellRules` numbers.

## Work

1. **realfight.py unit bug** (found by the advanced classes review): since the MAW sync of 2026-12-06 (`630c7712a7`)
   `mawPowerReport` reports damage per 100 ticks, but `realfight.py` still scales by ticks / 60, so bows and spells
   read 1.67x too strong in every December run. Fix it by deriving the scale through the resolver (the harness's
   report says its unit; no bare 0.6 constant), add a check that fails if the unit and the scale disagree, and note
   the fix in the README. November's RESULTS/CURVE_RESULTS are unaffected; SUMMONER_RESULTS is affected.
2. **Pet resistances by Summoning mastery** (user, 2026-12-11): a bonus on top of the pet row's resistances (every
   resistance the row has), by mastery (e.g. Expert +10, Master +20, Grandmaster +30 in the game's resistance units;
   check what a resistance point means in Standard and in MAW (`/ 2^(res/100)`) and pick values that matter but do
   not make a pet immune; never above the immunity value), in `pets.yml` (`mastery_resistance` or similar, per
   ruleset if the two need different values), applied where the pet's body gets its numbers, shown in the pet's
   inspect info if that exists. Unit tests.
3. **Monsters' hit roll on a pet uses the Summoner's level in Standard too** (user, 2026-12-11; MAW already does):
   the pet body's level for the armour roll is the summoner's level in both rulesets. Find where `bodyNumbers` /
   `monsterAttackHitsArmorClass` take the pet's level (phase 7 notes) and make it one rule. Unit tests; check the
   Standard pet scenarios still pass and re-check Standard's table (Standard's numbers were "inside the spread"
   because pets were hard to hit; this may make Standard pets weaker: retune Standard's pet numbers if they fall out
   of the spread).
4. **Rerun everything with the fix**: the whole class spread (solo, every class: the reference is affected too),
   the Summoner solo builds, the party variants, plus a new party variant: a Grandmaster Summoner with a Beast + a
   Fiend (the mixed pair) in the Sorcerer's place. Standard's table at 10/30/60.
5. **Retune and decide** (the user asked us to decide): targets
   - MAW solo: inside the class spread at every stage and difficulty, never above the Dragon or Seraph;
   - MAW party, one Summoner: clear time within about ±10 % of the member replaced, OR a clear role trade (a Beast
     Summoner slower but the party taking clearly less damage is acceptable; a Fiend Summoner must not be both faster
     and safer);
   - two and three Summoners: not more than about 15 % faster than the reference while also safer. If they are, add a
     stacking rule rather than weakening every Summoner: each Summoner beyond the first in the party has its pets at a
     reduced share (a `pets.yml` key, e.g. `extra_summoner_share`), applied in the pet numbers; unit-tested and
     scenario-tested;
   - Standard: inside its class spread at 10/30/60.
   Change only Summoner numbers; rerun after each change.
6. Update `SUMMONER_RESULTS.md` (before → after, with the unit fix called out), the README, CLASSES.md's numbers, the
   results Artifact (republish https://claude.ai/artifact/SJysKXQxU7R77dgn33Ex3P via claude-artifacts; read the
   guide's pages topic first), unit tests for changed numbers, the Summoner scenarios whose bounds depend on numbers,
   and a Progress entry ("Calibration v2") in SUMMONER_IMPLEMENTATION.md.

## Checks

Unit suite, `tests/scenarios/summoner/`, `rulesets/`. Scenario suites from a private copy of the binary (other
sessions relink). Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock
cmake --build build --target openyamm openyamm_unit_tests -j16` (a SIGSEGV in a destructor after a build means stale
objects: touch the struct's header and rebuild); simulation runs and game runs through `tools/heavy.sh`.

## Report (under 350 words)

The unit fix and how much it moved the spread, the two rule changes with their numbers, where the Summoner landed
(solo, each party variant, stacking, Standard), what you decided and why, the Artifact link. Also send the advanced
classes session nothing yourself: I relay it.
