# Summoner follow-up B: monster targeting with pets (audit and fixes, brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md` (shared gameplay rule: fix the shared path or the world hook,
not divergent indoor/outdoor logic), [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md) (all Progress
entries), [CLASSES.md](../../hotn/CLASSES.md) "How the pet behaves" (threat rule, spots, taunt, Bulwark, leash,
"Pulling one monster out of a group", flying), [Energy shields and relations](../../ENERGY_SHIELDS_AND_RELATIONS.md)
(`relations.yml`), and the code: `game/gameplay/SummonerPetRules.*`, `SummonerPetRuntime.*`, the actor AI facts and
target choice in `game/indoor/IndoorWorldRuntime.cpp` (`collectIndoorActorAiFacts`) and `game/outdoor/OutdoorWorldRuntime.cpp`
(hostility, `hostileToParty`, targeting), `GameplayActorService`, `GameplayActorAiTypes.h`, the turn-based runtime.
Never run git commands; never revert changes you did not make.

Running beside you: a verification agent fixing `summoner/pets_wall` (a Queen Cobra behind a wall targets the Fiend
and the Fiend shoots it) and `rulesets/maw_solo_talent_targets` step 23 (Cleave hits 4 of 5; suspected pet hostility
changes in OutdoorWorldRuntime.cpp). Do not touch those two problems until its "Verification 2026-12-11" Progress
entry appears in SUMMONER_IMPLEMENTATION.md; then build on its fix. Another agent audits co-op (`game/coop/`, pet
replication): stay out of co-op files; a third retunes numbers (`pets.yml` numbers, solo_sim): stay out of those.
If you must edit a shared file (`SummonerPetRuntime.cpp`), re-read it right before and keep the edit small.

## The rules to verify (the design; fix the code where it differs, or tell me if the design is wrong)

- A hostile monster picks the nearest target it can see and reach among the party (members) and pets; a pet is
  noticed only within the monster's usual party-notice range or once it hits the monster; no targeting through walls
  (line of sight as for the party).
- A Beast within taunt reach (512) draws hostile monsters off other targets; Bulwark forces those within 768 for its
  time (bosses half); a Fiend never taunts but can be attacked when it is a monster's nearest visible target.
- When a pet dies, despawns, is recalled or swapped away, monsters fighting it pick a new target at once (the party
  or another pet), with no stuck "attacking nothing" state.
- Monsters that are not hostile (peasants, guards, neutral factions, relations.yml allies) are never pet targets in
  Defend; Attack on a non-hostile is refused; a pet's hit never turns a town hostile unless the party's own hit would
  (check how the party's hit on a guard works and match it; refuse Attack on peasants/guards if that is safer: decide
  and record).
- Monsters hostile to each other (relations) and pets: a pet is on the party's side for relations.
- Party AoE and pets: friendly fire on pets follows the ruleset's friendly-fire setting (MAW option), never otherwise.
- A pet's kill credits experience and loot as the phase 2 rules say; corpses lootable.
- Turn-based: monsters target pets by the same rule on their turns; a pet's turn follows its owner's.
- Indoors and outdoors behave the same.

## Work

Write a scenario for each rule (indoor and outdoor where world code differs) in `tests/scenarios/summoner/aggro_*.yml`,
run them, fix what fails (shared code first), and add unit tests for pure target-choice logic you touch. Rerun
`tests/scenarios/summoner/`, `rulesets/`, `turn_based/`, the unit suite. Scenario suites from a private copy of the
binary (other sessions relink). Builds only via `tools/heavy.sh 24 flock -x
level_generation/projects/mm9r_common/locks/cmake_build.lock cmake --build build --target openyamm openyamm_unit_tests
-j16` (a SIGSEGV in a destructor after a build means stale objects: touch the struct's header and rebuild); game runs
through `tools/heavy.sh 6`. Update CLASSES.md "How the pet behaves" with any rule you settle, and add a Progress entry
("Targeting audit") to SUMMONER_IMPLEMENTATION.md.

## Report (under 300 words)

Each rule: verified / fixed (cause) / design question; test counts; open points.
