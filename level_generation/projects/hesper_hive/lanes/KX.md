# Lane KX: bosses (`boss` modifier, skull, DR) and `detonate`; tier sizes

Owner: a Claude agent of the Hesper program, orchestrated by the main session (2026-11-26). The user's request
(verbatim in the orchestrator's brief): a boss "property" with the MAW skull under Standard too, MAW's diminishing
returns on hard crowd control for bosses, an "exploding" charge-up ability (visible, new sound, ~3 s, heavy area damage,
only when the party is in melee range, cooldown ~20 s), and distinct model sizes for A/B/C tiers.

Work files: `output/hesper_hive/KX/` (`patches/apply_data.py` the Hesper data edits, `patches/run_build_world.py` and
`patches/stage_root.py` the private-root build, `proj/` the private world copy, `proot/` the private root, `bin/` the
binary snapshot, `scenarios/` the scenarios before they go into `tests/`, `run.sh`, `runs/`, `logs/`).

## State (resume point)

2026-11-26 ~14:30: done. Engine in build-hesper (build 7: this lane's code, KI2's implant sound patch, the party audio
scope); Hesper data installed in the shared root at 13:04 (build.py); Kreegfall rebuilt; D01-D14 rebuilds belong to
V-DL, Vharakesh to a later lane (table below). Open: the decider's ruling on the detonate users and the open questions.

## Results

- Unit tests (build 7): full suite 3256/3256 (`output/hesper_hive/KX/logs/unit_full7.log`); `tests/BossDetonateTests.cpp`
  (parsing, real-time and turn-based timing, cancel, guest mirror, Standard DR on spells and blows, MAW's history,
  the skull), the catalogue count, the implant sound scope. Runtime tests: charge/frenzy/blink/true aim 8/8, co-op net
  (`CoopNetTests.cpp`) 36/36.
- Scenarios (`tests/kx_detonate.yml`, `kx_boss_dr.yml`, `kx_detonate_tb.yml`; private root first, then the shared root
  with build 7): pass. kx_detonate: the boss charges by itself in reach and both members take the blast; no second
  charge within 20 s, then it charges again; a party that steps out takes nothing; a paralysis cancels the charge.
  kx_boss_dr: an Ember Imp keeps Standard's 1,800 s Paralyze; Vharg is held 2.07, 2.07, 1.03, 0.52 s by four casts.
  kx_detonate_tb: charge and blast on the boss's turns. Also passing on the shared root: vw_bosses, ki_implants,
  ki2_effects, ki2_evolution, a headless Kreegfall load; windowed Vharakesh loads (13:0x, build 7): 0 "load failed".
- Release scenarios (`output/hesper_hive/KX/release.sh`, assets_dev, as CI): 16/16. Parity (`KX/parity.sh`, KI's
  MM7/Xeen tours): 24 captures identical to KI's BEFORE; the three `inn_xeen2` captures differ because the Xeen map
  `xeen_x1.odm` changed since KI's save (the game logs "changed since the save; its state was reset"), so the tour
  starts at the map's start point: data drift from another lane, not this build.
- Captures (`output/hesper_hive/KX/captures/detonate2`, `detonate3`): the skull beside the Crucible Mother's bar under
  Standard; the charge's growing fire and rising glow; the blast.
- Implant sounds: windowed trace with build 7 (`KX/logs/implant_sounds2.log`): fit 60308, take 60309 and evolve 60302
  now resolve to `audio/hesper/hh_implant_*.wav` and play (`result=queued`).
- `tests/actor_sizes.py` fails before reaching the maps on its MetalHollow set (map 2's machines 10190-10349 were
  added by other lanes since); not this lane's change, left for its owner.
- Stale bakes: hh_kreegfall's (and hh_cinder's) bake was already stale on decorations and textures from other lanes;
  the rebuild added the scene. Not re-baked here.

## What was built

Engine (shared code, opt-in from a world's modifiers.yml; nothing changes for a monster without the modifiers):

- `boss` and `detonate` in the modifier catalogue: `game/tables/MonsterModifiers.h` (`DetonateModifier`,
  `MonsterModifierSet::boss`, `hasDetonate`, `hasBoss`), `MonsterModifiers.cpp` (catalogue, parsing, errors).
- The detonation: `game/gameplay/GameplayActorModifiers.{h,cpp}` (`updateDetonations`, `applyDetonationHolds`,
  `startDetonation`, presentation, `applyReplicaDetonation` / `tickReplicaDetonations`, the glow in
  `emissionMultiplier`, the `detonate` clip in `scriptedClip`, no flinch in `allowsStagger`, no overlap with charge and
  frenzy). Worlds: `updateActorDetonations` / `handleDetonateEvent` in `OutdoorWorldRuntime.cpp` and
  `IndoorWorldRuntime.cpp`, before the AI. The blast: `monsterDetonationFor` (`MonsterDeathExplosion.cpp`), a
  death-blast record with its own radius and damage, detonated by the existing death-blast code.
- The growing charge effect: `EventRuntimeState::ActorEffectRequest::endScale`, `WorldFxSystem::ScriptedActorEffect`.
- Co-op: `ReplicaActorPose::DetonateCharging` / `DetonateBlasted` (flags bits 5 and 6; the byte existed).
- The skull: `healthBarBadges` (`game/rules/MonsterRules.{h,cpp}`), used by `EnemyHealthBarRenderer`.
- DR: `CrowdControlDiminishingReturns`, `bossCrowdControlSeconds`, `bossBlowCrowdControlSeconds`
  (`game/rules/CrowdControlDiminishing.{h,cpp}`, MAW's history moved there; `MawRules::diminishedCrowdControlSeconds`
  uses it); `CrowdControlCast::pBossHistory` (`SpellRules`), `partyCrowdControlSeconds(..., pBossHistory)`;
  `GameplayActorModifiers::bossCrowdControl`, `applyBossBlowCrowdControl` (both runtimes' melee effects).
- Scenarios: `detonate_actor` step, `charges` assert keys `detonations`, `blasts`, `cancels` (+ `min_`); console
  `actor detonate <index|last>`.
- Doc: devdocs/MONSTER_MODIFIERS.md (catalogue rows, "Detonate.", "Boss.", checks).

Data (Hesper): `world/tools/build_world.py` gives every boss row `boss` and applies a row's `size` (collision height
and radius, and its binding's model scale); `world/source/monsters.yml`: detonate on two bosses, tier sizes.
Sounds: `level_generation/sounds/hh_kx/` (hh_detonate_charge 60310, hh_detonate_blast 60311; 189 credits).

## Explosion damage

Default: the blast hits every member in reach with 1.5 x the monster's melee roll (its Attack1, or Attack2 when Attack1
is a missile and Attack2 is not), of its attack's type. KB's damage curve puts bosses at L125-145 at 210-250 a hit, so
the blast is 315-375 a member there (2.2-2.7 x a Titan's 141; L160 420 = 3 x). KB's rule is about 2 x a Titan per hit;
the blast is over it on purpose: it is the one attack the party sees coming for 3 s and can walk out of, it comes at
most every 20 s, and the monster neither moves nor attacks while it charges (it gives up 1.5-2 melee blows). Against
KB's L100 test party (2,783 HP, four members of about 700) a standing party loses about half its health at L125. The
Crucible Mother (L90, 12D8+31) blasts for about 128 a member, the Swollen (L80, 10D8+26) about 106.

## Proposed detonate users (for the decider)

| Monster | Why |
| --- | --- |
| The Swollen (10119, D07) | A bile-bloated giant: bursting is its nature (the Bloats already have a burst death). Interim user, radius 896 (it is huge and drifts over tar). |
| Crucible Mother (10039, D01) | A living crucible of molten slag; she shoots fire, so the blast punishes a party that hugs her. Interim user. |
| The High Pyre (10049, D05) | A fire priest of the pyre; fits, though he already has the missile blast (two area attacks). |
| The Gullet Maw (10129, D06) | Anchored maw: a belch of bile at a party that stands in its reach; its fight is the ganglia, so it adds a reason to keep distance. |
| The Forgemaster (10169, D08) | A forge-heat vent; he already charges, so the two together would make him the hardest melee boss of map 2. |
| Elite: Plague Bloat (10112, Bloats C) | A volatile family; with `melee_multiplier` 1 and `cooldown_seconds` 30 so a pack does not chain blasts. |

Not proposed: the Cinder Matriarch (flies; the trigger is melee reach), the Hive Queen (the finale has its own phases).

## Tier sizes

`size` per tier in monsters.yml (A 0.94, B 1.0, C 1.08 baseline; table below). The audit (all families, MM6 too) is in
the final report of 2026-11-26 (scratch); its findings:

| Family | Before | Now |
| --- | --- | --- |
| kreegan | Drudge and Trooper one body, one size | Drudge size 0.94 (H186 R52, scale 98.6); the Overseer is its own larger body |
| cinderlings | A = B = C (s100, 115/19) | 0.94 / 1.0 / 1.08 (108/18, 115/19, 124/21) |
| pyregogs | A = B = C (s100, 175/36) | 0.94 / 1.0 / 1.08 (164/34, 175/36, 189/39) |
| brood | models 100/108/115, collision flat 140/28 | collision B 151/30, C 161/32 |
| ashkites | C height 297 against a 1.6x model | C height 247 (radius kept) |
| nobles | 128/131/136 (2-4 % steps) | A 0.95, C 1.03 (scale 121.6/131/140.1, H218/236/251) |
| hounds2 | B 150/58 against a 140 model | B 154/59 |
| cinderlings2, pyregogs2 | A = B = C | 1.0 / 1.08 / 1.16 (map 2's tiers are L100-118) |

MM6 (shipped; report only, not changed): `assets_dev/worlds/mm6/models/actors.yml` gives A, B and C the same raw
`scale` in 56 of 57 families; after `scale_reference` 37 of 57 families still draw all three tiers at one size
(Barbarian, Ogre, BTitan, Werewolf, Guard, Cleric, BThief, all eight peasant families...), and collision rarely
follows where the model does grow (Demon 104.9/112.4/119.8 at height 179 x3; BGoblin, BSpider likewise).

### Maps to rebuild for the sizes

Placed actors keep their build-time cylinder. `output/hesper_hive/KX/patches/size_report.py <root>` (the check of
`tests/actor_sizes.py` over every installed map, listing every mismatch). Before (shared root, old tables): 0 off on
all 17 maps. After (new tables, maps not rebuilt):

| Map | Off | Rows |
| --- | --: | --- |
| hh_kreegfall | 53 | 10010 x18, 10040 x25, 10062 x3, 10081 x4, 10082 x3 (rebuilt by this lane, below) |
| hh_cinder | 4 | 10010 x4 (not rebuilt: outside this lane's maps; for the orchestrator) |
| hh_d05 | 5 | 10010 x2, 10042, 10082 x2 (V-DL) |
| hh_d08 | 4 | 10281 x2, 10282 x2 (V-DL) |
| hh_d09 | 2 | 10282 x2 (V-DL) |
| hh_d11 | 8 | 10261 x5, 10281 x3 (V-DL) |
| hh_d12 | 10 | 10180 x2, 10182 x4, 10261 x4 (V-DL) |
| hh_d13 | 7 | 10180, 10182 x3, 10282 x3 (V-DL) |
| hh_vharakesh | 47 | 10180 x8, 10182 x6, 10261 x9, 10281 x24 (the later Vharakesh lane) |
| D01-D04, D06, D07, D10, D14 | 0 | |

Until a map is rebuilt its placed actors keep the old size (spawned ones take the new one); nothing fails to load.
`tests/actor_sizes.py` (default maps d01, d02, d03, d05, cinder) fails on d05 and cinder until they are rebuilt.

## Folded in: the implant sounds (orchestrator, 2026-11-26)

- KI2's sound patch (`lanes/KI2/sound_patch/`: `ImplantDefinition::fitSoundId/removeSoundId`, `loadImplantRows`,
  `Party::fitImplant/takeImplant`, `tests/ImplantTests.cpp`) applied and built in build-hesper (build 6); its data
  (`fit_sound`, `remove_sound` columns; `build_world.py.patch`) installed with this lane's data at 13:04.
- Found on the windowed trace run (KI2's implant tour, `OPENYAMM_AUDIO_TRACE=1`): every fit (60308), take (60309) and
  evolve (60302) request logged `result=unresolved`, so none of them ever played: `Party::requestSound` queued an
  engine sound id and `consumePendingPartyAudioRequests` played it through the engine table, while the ids are
  Hesper's world sounds. Fixed (orchestrator's ruling): `Party::PendingAudioRequest::scope` (`SoundScope`),
  `Party::requestWorldSound`, implant fit/remove/evolve request world scope (the engine's Chimes stays engine),
  `GameplayScreenRuntime::consumePendingPartyAudioRequests` plays a world request through
  `GameAudioSystem::playSound(worldSound(id))` (the mounted worlds' table). No other caller queues a world id
  (`requestSound` with a non-constant id is only the implants'; Lua and the world's own sounds use the event
  runtime's scoped sounds). **Co-op: the `PartyAudio` message carries the scope (one byte after the sound id); co-op
  protocol 20 -> 21.** Unit tests: the fit/take case checks the world scope; new case "implants: party sound requests
  name their table...".

## Open questions (options taken; cheapest to undo)

1. **Skull under MAW for a `boss` monster.** MAW shows its skull only for its own random bosses (`bossAffix`). Taken:
   the skull shows for a `boss`-modifier monster under every ruleset when the rules give no badge, so the data says it
   once; MAW's own bosses keep their skull and affix badge. MAW's other boss logic (affixes, loot, `cast.boss`) is not
   touched: the modifier does not make a MAW boss. Undo: `healthBarBadges` only under Standard.
2. **Standard DR scope.** Taken: Stun, MAW's group 2 and 3 spells and a blow's stun/paralysis; MAW's durations without
   Ascension (Standard has none); Standard's immunity (resistance 200) kept; slow and shrinking ray keep Standard's.
   A Master mace's stun on a boss becomes MAW's 2 s paralysis (no stagger), a Grandmaster mace's paralysis MAW's 4 s.
   Not covered: a blow's fear and berserk (item effects) and the EMP grenade's 2 s machine stun.
3. **Hits during the charge.** Frenzy's rule is "a stun, paralysis or hit reaction in the roar cancels it". Taken: a
   stun, paralysis or death cancels the charge, but hits do not flinch it while it charges (otherwise any melee party
   would cancel every charge, and the counterplay would be to stand and hit). Undo: drop the `allowsStagger` line.
4. **Explosion default** 1.5 x melee (section above); KB's per-hit cap would give 1.0.
5. **Turn-based cooldown** runs on actor time, as every modifier's (TURN_BASED_COMBAT_AUDIT "Not changed"): 20 s of
   actor time is many turns. Alternative: a cooldown in turns.
6. **Co-op protocol** not bumped: the two new pose flags use free bits of the existing flags byte (no layout change;
   both games are the same build anyway). Bump to 21 if the decider wants every meaning change versioned.
7. **The II families' bodies.** `creatures/hh_standins_map2/make_binding.py:40-58` binds each II tier to the map-1 tier
   of the same letter, while monsters.yml says `as kreegan B, C, C` (and likewise for cinderlings2, pyregogs2, brood2,
   crawlers2, bloats2, gloamers2): the drawn model is one tier lower than the collision. Not changed (V-W's stand-in
   generator; a body change, not a size): for the orchestrator.
8. **Nobles** were sized while V-C2b works on their bindings: `size` multiplies whatever scale their binding has.
