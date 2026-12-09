# Phase 2A: eight Arcane spells (brief)

Read first: [plan](../ARCANE_IMPLEMENTATION.md) (phase 1 status: ids, tables and the damage type already exist),
[code map](CODE_MAP.md), study [section 4](../SPELLBOOK_EXPANSION_STUDY.md) (every rule and number: "Spells
(Standard)", "MAW numbers", "Looks and sounds per spell"), devdocs/solo_action/README.md, devdocs/maw/HANDOFF.md,
devdocs/TURN_BASED_COMBAT_AUDIT.md, AGENTS.md (heavy jobs through tools/heavy.sh; no git add/commit/stash/reset;
simple shell commands; scripts for multi-step work; C++ style; shared gameplay code, both world runtimes). Other
sessions have uncommitted work in the tree: exact in-place edits only.

Implement, for Standard and MAW, in shared gameplay code with the world hooks in BOTH the outdoor and the indoor
runtime:

| Id | Spell | Mechanic (study section 4 is the authority) |
|---|---|---|
| 133 | Magic Arrow | single projectile that always hits (no to-hit roll, like other spell missiles), Arcane damage; MAW numbers differ |
| 134 | Force Wave | no projectile: monsters in a 90 degree cone within 4 m (512 units per m? use the engine's unit: 1 m = the study's metres as the engine converts them elsewhere; state the conversion) are pushed 2/3/4/5 m by mastery (`pushActor`) and stagger 0.5 s; 1 damage per skill point; spawn the effect along the caster's yaw |
| 135 | Silence | one monster cannot cast spells or fire magical missiles for 1/1.5/1.5/1.5 game minutes per skill point; arrows, bolts, thrown and melee still work (the existing `silenceRemainingSeconds` blocks every ranged ability: add a spell-only silence, keep the talent's behaviour); Master breaks a cast in progress; GM also every monster within 5 m of the target; diminishing returns: control group |
| 136 | Arcane Mark | the target takes +10/15/20/25 % damage from spells of every school for 1 game minute per skill point; one mark per monster; GM: on death the mark jumps to the nearest monster with its remaining time. Needs a per-actor spell-damage-taken multiplier applied in the damage pipeline (Standard and MAW: in MAW at the "additive multipliers after resistance" stage) |
| 137 | Spell Reaver | a burst at the target point, radius 3/4/5 m (E/M/GM): 2 + 1-2 per point Arcane damage, every monster hit has its nine magic resistances halved for 1 game minute per point (per-actor state read where the resistance column is chosen); Master: also strips monster buffs (as Dispel Magic does on monsters); energy shields (Hesper shields.yml) take triple damage from it |
| 140 | Power Draw | single target, 10 + 1-6 per point every cast; the first time it hits a given spellcasting monster (has Spell1/Spell2), half the damage dealt also returns as spell points shared among the party's casters below full (at most 30; MAW at most twice the cost); later casts on that monster only damage. The "already drained" flag is per actor and saved |
| 141 | Arcane Cage | at a target point, radius 3 m (M) / 4 m (GM): every monster inside is held (no moving, attacking or casting; can be hurt) for 2 s + 0.1 s per point (M) or 0.15 (GM), at most 6 s; diminishing returns: paralysis group; bosses hold half |
| 142 | Mana Storm | a cone in front of the caster, 60 degrees and 15 m (GM 90 degrees and 20 m): 10 + 1-5 per point Arcane damage to every monster in it; fixed cost (nothing scales with the mana pool) |

Rules that apply to all:
- Numbers come from the tables phase 1 wrote (Standard `spells.txt`, MAW patches); code reads them through the rules
  objects. Where a number has no table column (radius, cone, durations, percentages), put it in one place
  (a small `ArcaneSpellRules`-style constants block or a data file if a similar one exists), not scattered.
- Durations in game minutes convert as the engine converts other spell durations; diminishing returns through
  `CrowdControlDiminishingReturns` / `partyCrowdControlSeconds` like existing crowd-control spells.
- New per-actor state (spell silence, mark, reaver, power-draw drained, cage hold) is saved with the actor (bump
  `SaveVersion` with a migration that defaults them), replicated to co-op guests through the actor record and
  `replicaActorSignature` wherever an existing effect bit is (cage and silence at least, so guests see held and
  silenced monsters), and counted down by the existing effect timers (turn-based: as other effects do).
- Targeting: actor-targeted spells use the existing actor target flow (quick cast too), point spells the ground-point
  flow, cones use the caster's view direction (reuse `isActorPointInsideSpellView`-style tests with the cone angle).
- Visuals and sounds: phase 4 binds the authored effects; here use the arcane effects that already exist
  (`arcane_bolt`, `arcane_burst`, the Arcane effects in `engine/effects/authored/projectile_library.yml` named in study
  section 8: use them if binding is a one-line data entry) so a cast is visible in a capture.
- Co-op: casts are host-authoritative already; make sure each new effect works on the host and shows on a guest.
- Turn-based: each cast is one action; effects tick per turn like existing ones.

## Checks

- Build (`tools/heavy.sh 24 cmake --build build --target openyamm openyamm_unit_tests -j16`), unit tests for the rules
  (cone membership, mark multiplier, reaver halving, drain-once, cage and silence durations with diminishing returns),
  and a headless scenario per spell in `tests/scenarios/arcane/` (cast at a monster, assert the effect: damage
  applied, monster pushed, silenced monster does not cast, etc.), Standard and MAW. See tests/scenarios/README.md for
  the steps that exist (cast, press_action, expectations). Run the existing spell and MAW scenario suites once to
  catch regressions (`tests/scenarios/` README says how to run shards).
- Update the plan's phase 2 section: done, files, constants, save version, scenarios, open items. Do not commit.
