# Summoner: pets while the party flies (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(phases 2-4: the pet record, `SummonerPetRules`, `SummonerPetRuntime`, spots, leash, threat rule, Swap, Attack),
[CLASSES.md](../../hotn/CLASSES.md) "How the pet behaves". Never run git commands; never revert changes you did not
make (phases 6 and 7 run at the same time: presentation in effects/sounds/l10n, calibration in the simulation and
`pets.yml` numbers; stay out of those, and keep `pets.yml` edits to new keys only).

## The question (user, 2026-12-11)

"What happens when the party or character is flying, what does the summon do?" Today nothing handles it: a ground pet
under a flying party tries to keep a spot in the air, and the leash, the threat radius and Attack are measured in 3D.

## The rules (decided; record them in CLASSES.md "How the pet behaves", a "Flying and water" subsection)

- **Flying pets** (their monster row can fly: check `monsters.txt`/the monster table's flying flag for every pet,
  Swarm and Champion row in `pets.yml`; add an explicit `flies: true|false` per row in `pets.yml` if the data is
  unreliable) follow the party into the air and keep their spots at the party's height (never below the floor).
- **Ground pets** keep their spots on the floor under the party (the spot projected down to the floor/terrain). They
  fight what comes to the ground near that point; a melee pet ignores a threat it cannot reach (too high above it);
  ranged pets shoot up as usual.
- **Distances are horizontal while the party flies** (leash, guard and engage radii, the "near party" checks), so
  flying high never breaks the leash by itself.
- **Catch-up** (also on foot): a pet beyond the leash for 4 s, or with no path to its spot for 4 s (cliffs, deep
  water, the party flew over a lake or a wall), reappears beside the party with the summon effect (in the air for a
  flyer, on the floor below for a ground pet); free, no cooldown, not while it is fighting a threat in range. Recall
  stays the instant version.
- **Water walking** counts as flying for ground pets (they wait on the shore and catch up).
- **Attack** on a target a ground melee pet cannot reach (a flyer out of its reach height) is refused: "Your Beast
  cannot reach it"; flying and ranged pets take it.
- **Swap while flying**: the party moves to the pet's place (landing if the pet is on the ground); the pet takes the
  party's place: a flyer stays in the air, a ground pet drops to the floor below (no fall damage).
- **Landing**: nothing special; ground pets are already under the party.
- **Indoors**: the same rules (Fly in a tall hall); the floor under the party is the BLV floor.
- **Co-op and turn-based**: the host applies the same rules; turn-based movement uses the same spots.

## Work and tests

- Code in `SummonerPetRules` (pure: spot projection, horizontal distances when flying, reach checks, catch-up timer)
  and `SummonerPetRuntime`; both worlds' floor queries through the existing world hooks (no divergent indoor/outdoor
  logic beyond the floor lookup).
- Unit tests for the pure rules; scenarios `tests/scenarios/summoner/flying_*.yml`: outdoors the party casts Fly
  and climbs, a ground Beast stays below and keeps up, a flying pet follows in the air; the party flies over deep
  water and lands across, the ground pet catches up; Attack on a flying monster refused for a ground melee pet and
  taken by a flyer; Swap while flying; indoors in a tall room. Also make `pets_standard_party`'s 12 s Defend window
  robust under load (wait for the condition up to a longer limit rather than a fixed 12 s).
- Native capture: a flying party with a ground pet below and a flying pet beside it (read it yourself).
- Regression: unit suite, `tests/scenarios/summoner/`, `coop/` (with and without `COOP_LINE="40 10 0"`); run
  scenario suites from a private copy of the binary (other sessions relink).
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`; game runs `tools/heavy.sh 6`.

## Report (under 300 words)

What works, tests with counts, capture paths, open points. Add a Progress entry ("Flying and water") to
`SUMMONER_IMPLEMENTATION.md`.
