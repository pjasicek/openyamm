# Summoner phase 2: pets (brief, 2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, then [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(the decisions table is binding; read its phase-1 progress entry first: the layer, class, skill 50 and spells
144-154 exist), [CLASSES.md](../../hotn/CLASSES.md) "The Summoner" ("What the pet scales from", "The two pets: two
spells", "How the pet behaves"), [Turn-based combat audit](../../TURN_BASED_COMBAT_AUDIT.md), the co-op
[architecture](../MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md) and [open items](../MULTIPLAYER_OPEN_ITEMS.md), and
`tests/scenarios/README.md` (co-op scenarios). Never run git commands. Other sessions edit this tree too: never revert
changes you did not make.

## Goal

A Summoner casts Summon Beast (144) and Summon Fiend (147) and Recall (145); the pet is an allied monster that walks
with the party, fights by its stance, scales from its summoner by `pets.yml`, survives map changes, saves and loads,
takes its turn in turn-based combat, earns kill experience as the party, and works in co-op. Grandmaster keeps two.
The keyboard actions `pet_stance`, `pet_attack` and `pet_recall` work (no HUD yet beyond a status line on each change:
phase 5 builds the HUD).

## What exists (survey 2026-12-10; verify before editing)

- Summon Wisp: `PartySpellSystem.cpp:3441-3468` → `IGameplayWorldRuntime::summonFriendlyMonsterById`
  (`GameplayRuntimeInterfaces.h:1697`); outdoor `OutdoorWorldRuntime.cpp:24249` (Enslaved, `controlRemainingSeconds`,
  `summonerMemberIndex`, `hostileToParty=false`, stats via `buildSpawnedMapActorState` with `playerCount=1`), indoor
  `IndoorWorldRuntime.cpp:19134` (`group=999`, `ally=999`, HP straight from the row: check whether it skips the rules'
  resolution). Count `summonedMonsterCount` (:265), expiry `hideExpiredSummons` (outdoor :14439, indoor :14234).
- Ally predicates: `gameplayActorFightsForParty` (`GameplayRuntimeInterfaces.h:357`), `outdoorActorFightsForParty`
  (`OutdoorWorldRuntime.cpp:3629`). Targets: `GameplayActorService::resolveFactionTargetPolicy` (~:1240), strike-back
  and relations :1180-1235. **No following**: `GameplayActorAiSystem.cpp:9393` falls through to `AI_StandOrBored`
  (:9415). Leash code for posts: `tacticMoveLeavesLeash` (:4449), `attachPostLeash` (:9669).
- Aggro spread: `aggroNearbyMapActorFaction` (outdoor :20394, indoor :16302), from the damage path (outdoor :21429).
- Save: `summonerMemberIndex` (`SaveGame.cpp` SaveVersionActorSummoner 120). Summons stay on their map today.
- Closest party-side model: `Mm9PartyHireling` (`game/party/Party.h:474`), saved with the party, MAW scales it
  (`MawClassRules::scaleHirelings`), acts in turn-based (`Mm9HirelingCombat.h`).
- Co-op: host runs AI; actors replicate via `CoopSession::hostSendActorRecords` (`game/coop/CoopSession.cpp:3358`) with
  `replicaActorSignature`/`encodeReplicaActor`; guest casts are dry runs carried out by the host. No PlayerId on
  summons today.
- Turn-based: `TurnBasedCombatRuntime::rebuildInitialQueue` (:852) queues members and hirelings, then monsters that
  pass `actorCanEnterTurnQueue` (:50, needs `hostileToParty`): allies are never queued.
- Kill credit: `byPartyAlly` / `mindControlled` on `MonsterKillReward` (`game/rules/ExperienceRules.h:16`); Standard
  `ExperienceRules::grantKillExperience` gives an ally's kill 0; MAW splits among conscious members
  (`MawExperienceRules.cpp` ~95-125).
- Stats: `MonsterRules::resolveMonster` (`MonsterRules.h:176,187`), MAW `MawMonsterRules.cpp:574`;
  `MawBalanceModel` (`game/rules/maw/MawBalanceModel.h:61`: `power`, `vitality`); `spawnMonsters` adjusts
  `rulesetFacts` after spawn (outdoor ~:24400).
- Models: `actors.yml` by the monster's internal name; any installed monster row brings its model.

## Work

1. **Pet record** on the party (`Party`): owner member index, owner `PlayerId` (co-op; 0 for the host's own party),
   kind (Beast, Fiend; Swarm and Champion are phase 3 but leave room), pool tier monster id, current HP, stance
   (Assist, Hold, Passive), focus target (actor id, not saved), summon cooldown per kind, the actor id of its current
   body (not saved). Saved (`SaveVersionSummonerPets`, the next number after phase 1's). A Summoner keeps one pet below
   Grandmaster (casting the other kind dismisses the current pet) and two at Grandmaster.
2. **Pet numbers** from `assets_dev/engine/layers/summoner/pets.yml` (pools by mastery with monster ids; shares; the
   mastery step; per-point bonus; stat factors; follow distance 200; leash 1536; costs and cooldowns per ruleset). One
   pure function computes a pet's HP, damage and armour from (ruleset, summoner level, skill, mastery, Intellect,
   Personality, kind): MAW anchors on `MawBalanceModel` power/vitality at the summoner's level; Standard on the median
   monster of that level (computed once from the monster table, cached). Unit-test it against hand numbers.
3. **Body in the world.** A shared spawn path for both worlds (extend `summonFriendlyMonsterById` or add
   `spawnPetActor`): an allied actor (fights for the party, not hostile, not counted as a summon for Wisp's cap),
   marked as a pet with its record index, stats overridden from (2), the pool row's model. Spawned beside the owner on
   a cast and for every living pet on map load (both worlds; after a load, after a map change, after a teleport/town
   portal: placed near the party on walkable floor). HP written back to the record as it changes; death removes the
   body and starts the kind's cooldown (no corpse loot; a corpse may show and fade).
4. **Behaviour** in `GameplayActorAiSystem` (shared by both worlds): a pet never starts a fight; Assist attacks the
   owner's or party's current target and whatever attacks the party or the pet, and drops a target more than 1536 from
   the owner to come back; Hold stays where it stands and fights what reaches it; Passive follows and never fights.
   Following: path to a point about 200 behind and to the side of the party (indoor and outdoor; teleport to the
   party if stuck far away for a few seconds or on another floor level that cannot be reached). Taunt: hostile
   monsters prefer a Beast within their reach over the party; never a Fiend. A pet's hits spread aggro as a party blow
   does, no wider.
5. **Spells.** 144 Summon Beast (N), 147 Summon Fiend (E): summon or re-summon (refused during the cooldown with the
   remaining time), cost per ruleset (Standard one-time SP; MAW reserves SP while the pet lives, as MAW auras reserve:
   find MAW's reservation code). 145 Recall: every pet of the caster comes back and drops its targets; Recall on a
   Summoner with no pet says so. Grandmaster: two pets in any mix.
6. **Actions.** `KeyboardAction` (`game/app/KeyboardBindings.h:26`, table `KeyboardBindings.cpp:21`, settings list
   `assets_dev/engine/ui/menu/settings_catalog.yml` bindings ~968): `pet_stance` (cycles the selected member's pets
   Assist → Hold → Passive; in solo the hero's), `pet_attack` (the pets attack the current target), `pet_recall`.
   Default keys: pick free ones and note them. A status line on each change, through `tr()`.
7. **Turn-based.** A living pet enters the queue right after its owner and acts by its stance (attack its target or
   move); `actorCanEnterTurnQueue` and `rebuildInitialQueue`. Scenario.
8. **Experience.** A pet's kill gives Standard the full party experience (as a member's kill); MAW keeps its own
   ally split. `MonsterKillReward` gets a `byPet` flag or the pet counts as the party.
9. **Rest** heals pets to full; a rest interrupted by monsters leaves them as they are.
10. **Co-op.** The host runs pets; a guest's Summon is carried out by the host with the guest's `PlayerId` as owner;
    the pet record of a guest's member lives in the guest's party and is merged as other character state is
    (`CoopCharacter`); the body's actor record replicates as actors do (add the pet marker and owner to the record and
    `replicaActorSignature`). Raise `ProtocolVersion`. Scenario with two games (`tests/scenarios/coop/`), run
    `tests/scenarios/coop/run.sh` with and without `COOP_LINE` after the change.

## Tests

- Unit (`tests/SummonerPetTests.cpp`): numbers (both rulesets, levels 1/20/50/100/200, masteries, stats), caps and
  dismissal, stance rules (pure parts), save round trip of the pet record, kill experience in both rulesets.
- Scenarios (`tests/scenarios/summoner/`): Standard and MAW, party and solo: summon a Beast outdoors, it follows across
  50 m, attacks a hostile on Assist, holds on Hold, never attacks on Passive, is recalled; a Fiend at Expert replaces
  the Beast; Grandmaster keeps two; the pet survives a map change (outdoor → indoor and back) and a save/load; dies and
  its cooldown refuses a re-summon; turn-based turns; rest heals it; co-op two-game scenario.
- Regression: whole unit suite, `tests/scenarios/arcane/`, `turn_based/`, `rulesets/`, `coop/` (with and without
  `COOP_LINE`). Report every failure with its output, and separate failures you caused from others.
- Build only through `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`.

## Report (under 400 words)

What works, file list, test results with counts, open points, decisions beyond the table. Update
`SUMMONER_IMPLEMENTATION.md` "Progress" with a phase-2 entry.
