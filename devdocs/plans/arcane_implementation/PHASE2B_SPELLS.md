# Phase 2B: Arcane Missiles, Warding Rune, Time Stop and the solo rules (brief)

Read first: [plan](../ARCANE_IMPLEMENTATION.md) (phases 1 and 2A status), [code map](CODE_MAP.md), study
[section 4](../SPELLBOOK_EXPANSION_STUDY.md) ("Arcane Missiles: the volley", "Time Stop: rules", the spell table,
"MAW numbers") and section 8 (Time Stop presentation), devdocs/solo_action/README.md, devdocs/TURN_BASED_COMBAT_AUDIT.md,
devdocs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md and MULTIPLAYER_OPEN_ITEMS.md, devdocs/HUD_RENDERING.md,
AGENTS.md (heavy jobs through tools/heavy.sh; no git add/commit/stash/reset; simple shell commands; scripts for
multi-step work; C++ style; shared gameplay code, both world runtimes). Other sessions have uncommitted work in the
tree: exact in-place edits only.

## Arcane Missiles (138)

- **Party play: the volley.** One cast fires 3/5/7 missiles (table projectile counts), one every 0.4/0.35/0.3 s
  (Expert/Master/Grandmaster), each 2 + 1-4 per point Arcane damage, homing on the target and retargeting to the
  nearest visible monster when its target dies (homing exists for MAW/weapons: enable it for these missiles in both
  rulesets, and add retargeting). The whole cost (5 per missile Standard, 7 MAW) is paid at the cast; recovery =
  the volley's duration + 60 ticks; nobody is rooted. The volley ends early only if the caster is disabled or no
  target is left (unfired missiles are not refunded). The interval scales with whatever speeds up casting recovery.
  A world-side scheduler (both runtimes, like `ArmageddonState`) keeps the caster, the co-op `PlayerId` (so damage
  and kills are credited to the right player), the target and the remaining shots; it is saved if a save can happen
  mid-volley, or the volley completes or is dropped cleanly on save/load (pick one and document).
- **Solo play: the channel** (decision in the plan): the missiles leave one per interval while the hero holds still;
  each missile is paid when it fires; moving, attacking or casting anything else ends the channel and the unfired
  missiles cost nothing; recovery after the channel is 30 ticks. The deferred cast presentation (the view-model hand)
  plays a held channel pose if one exists, else the cast clip.
- **MAW:** per-missile damage with Int and crit per missile; the weapon enchant add once per volley, not per missile.
- **Turn-based:** one action fires every missile at once (or the scheduler's pending shots count in
  `turnBasedPendingWorldActionCount` so the queue waits; choose the simpler correct one).

## Warding Rune (139)

- A floor rune at the target point; a monster within 2 m sets it off: a 3 m blast of 1-6 per point Arcane damage and a
  2/3/4 s root (Expert/Master/Grandmaster; root = cannot move, can still act; diminishing returns: control group).
  Up to 1/2/3 runes (oldest replaced), until the party leaves the map. Generalise the Fire Spike trap machinery
  (`FireSpikeTrapState`, limits, trigger, settled visual, save) instead of copying it.

## Time Stop (143)

- Every monster on the map freezes: movement, animation, AI, casting and its missiles in flight (party missiles keep
  flying). The party acts normally; recovery keeps running; damage lands at once; a monster killed during the stop
  dies when the stop ends (or at once if simpler and it reads well: document). Bosses freeze for half the time
  (MAW: Unstoppable bosses also half, not zero). Another cast during a stop is refused.
- Duration 3 s + 0.2 s per point, at most 10 s. Casts a day 1 + 1 per 10 points, at most 3, per caster, reset at dawn,
  saved. Fix Armageddon's counter at the same time: save it and reset it indoors too (both share the daily reset).
- **Recovery (superseded 2026-12-08: 30 ticks and a 30 s cooldown in party and solo play alike, see
  ARCANE_IMPLEMENTATION.md):** party play 500 ticks (table); **solo play 20 ticks** (a rules hook both rulesets use, e.g. in
  `SpellRules::recoveryTicks` with the solo flag; MAW's Onslaught scaling may apply on top). The view-model cast clip
  must be fitted to the real recovery, not the table's (`prepareViewModelCast`).
- **Turn-based:** the party gets 1 + 1 per 15 points free rounds (at most 3): the monsters' queue entries are skipped.
- **Co-op:** one stop for everyone, run by the host; guests must see frozen monsters (no pose drift, no local
  prediction): per-actor freeze state in the actor record and signature, or a new message with a `ProtocolVersion`
  bump. Add the co-op behaviour to MULTIPLAYER_OPEN_ITEMS.md if anything stays open.
- **Presentation** (study section 8): cast pulse (white-violet screen pulse), held cold-violet desaturated tint with
  darkened edges (a sustained mode in `GameplayFxService`), the dial `hud_time_stop_dial.png` / `hud_time_stop_hand.png`
  top centre with the hand sweeping once over the stop and the seconds counting down (a HUD draw per HUD_RENDERING.md),
  sounds `time_stop_cast`, `time_stop_loop` under it, `time_stop_tick` each second, `time_stop_tick_final` for the
  last three, `time_stop_end` with a pulse. Assets: the dial art is in `level_generation/ui/arcane_school_20261207/`
  (find it); the sounds in `level_generation/sounds/arcane_school_20261207/out/<name>/` (the `picked` file of each job
  in `picks.yml`). Install the sounds the way engine sounds are installed (`assets_dev/engine/audio/`, `sounds.txt`
  rows) if phase 4 has not yet: check the plan.

## Solo-play documentation

devdocs/solo_action/README.md says solo is presentation, not rules: add a short section naming the two deliberate
exceptions (Time Stop's solo recovery, the Missiles channel) and why.

## Checks

- Build, unit tests (scheduler timing and retarget, per-missile payment in the channel, rune limits and trigger, Time
  Stop durations, casts a day and the dawn reset indoors and outdoors, solo vs party recovery), headless scenarios in
  `tests/scenarios/arcane/` (volley damage and recovery; solo channel cancelled by moving; rune triggered by a walking
  monster; Time Stop freezes a monster's position for the duration and refuses a second cast; Standard and MAW; one
  turn-based scenario; one co-op two-game scenario per tests/scenarios/README.md if the harness supports spells, and
  `tests/scenarios/coop/run.sh` passing), plus the existing turn-based, co-op and spell suites once.
- Update the plan's phase 2 section. Do not commit.
