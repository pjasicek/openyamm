# Summoner follow-up C: co-op audit and fixes (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md` (co-op rules: check and update
[open items](../MULTIPLAYER_OPEN_ITEMS.md) before and after; reproduce as two-game scenarios; `tests/scenarios/coop/run.sh`
passes with and without `COOP_LINE="40 10 0"`), [architecture](../MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md),
[co-op scenarios](../../../tests/scenarios/README.md), [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md) (all
Progress entries; phase 2 "Co-op: the host runs every pet; guest commands via ReplicaWorldCalls::petOrder", phase 3
"guests see buff auras and spell visuals only where the host's world shows them", phase 4 "a guest's pets get no
Command bonuses", flying "a co-op guest swapping with a flier is put on the ground"), the existing
`tests/scenarios/coop/net_summoner_pets.yml` and `net_summoner_spells.yml`. Never run git commands; never revert
changes you did not make.

Running beside you: a verification agent (pet targeting fixes), a targeting audit (world runtimes' target choice,
`SummonerPetRules`), and a retune (`pets.yml` numbers, solo_sim). You own `game/coop/`, `engine/net/` if needed, the
pet replication and the replica-side HUD data; stay out of target choice and numbers. If you must edit a shared file
(`SummonerPetRuntime.cpp`, `Party`), re-read it right before and keep the edit small. Do not bump ProtocolVersion
(29) or the save version without asking me first (another session holds 218/219).

## What to verify and fix (a two-game scenario for each, `tests/scenarios/coop/net_summoner_*.yml`)

1. A guest's pet HUD is live: badge HP, mode, dead pet cooldown, Recall cooldown, Swarm/Champion timers, the
   compartment's lit mode, match the host's truth during a fight (within a replication tick).
2. Every Summoning spell cast by a guest (145-154) works with the guest as owner, including Swap (move the guest's
   own party) and Sacrifice; fix "a guest swapping with a flier is put on the ground".
3. Visuals and sounds of a guest's spells and of pets (summon circle, Ward on the body, Empower, Spirit Link, Bulwark,
   Sacrifice burst, catch-up) show on every game, host and guests: replicate what is missing (phase 3 open point).
4. Two Summoners in two players' parties (host and guest, then two guests if the scenarios support it): each player's
   orders affect only their own pets; monsters split between both players and all pets by the targeting rule; a pet
   never attacks another player's party or pets.
5. A guest's pets on map change (the guest travels; the host stays, and both travel), on the guest leaving (pets
   removed cleanly, reserved MAW SP returned), on the guest rejoining (pets come back or not: decide by what the save
   holds for the guest), and on the host saving and loading with guests' pets alive.
6. Command bonuses for a guest who plays solo talents, if co-op allows solo talents at all (check; if it does, apply
   the guest's talents to its pets on the host; if not, record that it cannot happen).
7. Turn-based in co-op: a guest's pet takes its turn after its owner.
8. Latency (`COOP_LINE="40 10 0"`): orders and casts from a guest still land once, never twice.

Fix what fails (host-authoritative; no client prediction unless a guest-visible lag is clearly bad: record). Rerun
`tests/scenarios/coop/run.sh` with and without the line, `tests/scenarios/summoner/`, the unit suite. Scenario suites
from a private copy of the binary (other sessions relink). Builds only via `tools/heavy.sh 24 flock -x
level_generation/projects/mm9r_common/locks/cmake_build.lock cmake --build build --target openyamm openyamm_unit_tests
-j16` (a SIGSEGV in a destructor after a build means stale objects: touch the struct's header and rebuild); game runs
through `tools/heavy.sh 6`. Update MULTIPLAYER_OPEN_ITEMS.md (rows for anything left open), and add a Progress entry
("Co-op audit") to SUMMONER_IMPLEMENTATION.md.

## Report (under 300 words)

Each item: verified / fixed (cause) / open; test counts with and without the line.
