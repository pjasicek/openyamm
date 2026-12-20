# D-208: solid wall fixtures that snag walking monsters (decider, 2026-11-27)

Question: since the 2026-11-25 cylinder fix (commit 4a5dcfd26b) DD-26's Water Elemental wedged 45 s between the north
wall and a `scon100` sconce; DD-26 raised its 20 sconces to 240. Raise fixtures map by map with a check (a), take body
collision off wall-mounted fixtures in the Xeen rows (b), or something better? Inputs: the DD-26 sections of
[PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md) and `briefs/dd26/L4/NOTES.md`; D-185, D-192.

## What was measured

Read-only, everything under `output/xeen_fb/p7_d208/`.

- **The fixtures.** `measure.py` (it reuses `check_monster_fit.py`'s bodies, leashes, openings and floors) lists every
  decoration with a collider (row radius and height set, no `MoveThrough`/`DontDraw`, as `shouldSkipDecorationCollision`
  decides) hung on a wall 24 or more over its floor, and the walking, mobile hostile bodies that reach it (its room
  among those their way allows, inside the leash plus radius plus 64) and stand taller than its foot. Flyers are left
  out: they can rise over a fixture. Xeen: 1,519 solid wall fixtures. **765 of them on 23 maps** are reached by a walker
  whose body reaches them (DD-03, -04, -05, -06, -10a, -10b, -12, -13, -19, -26, XD-02, -05, -06, -09, -10, -12, -13,
  -14, -15, -16, -19, -21, -27). 297 of those have radius 16 or more (sconces, DD-26's counter cages `7dec05`, `dec56`)
  on 9 maps. The rest are torches with radius 7–8. The tallest walker that reaches a fixture is 215 (golems). XD-07,
  FD-02 and FD-04 have none once flyers and leashes are counted (the rough L4 count had them under 450–500).
  Data: `fixtures.json`.
- **MM6–MM8 do the same.** `measure_mm.py` over the 161 shipped BLVs: 4,273 / 2,953 / 138 solid wall fixtures. All
  engine rows (`6torch01`, `TrchB00`, `torch01`–`07`, `scon100`/`scon200`, `dec56`) have collision (flags 0). The
  fixtures hang a median 128 over the floor (MM6), 160–256 (MM7) and 128 (MM8). 92 % of MM6's and 45–56 % of MM7's and
  MM8's are under 200, so inside nearly every walker's body. Xeen uses those engine rows (its own table,
  `worlds/xeen/models/decoration_data.txt`, holds no wall fixture). The original collides with them too: OpenEnroth's
  `CollideIndoorWithDecorations` runs for actors and the party, and the only exception is `CanMoveThrough`. But an
  actor there that hits a decoration has its velocity turned **away from the decoration** (`Collisions.cpp`, the
  decoration branch of the BLV and ODM actor collision; a behaviour reference only). It does not slide along it.
- **The hold, reproduced on live maps** (`build-xeen` binary, assets_dev, `tools/heavy.sh 6`; scenarios in `sc/`,
  logs in `runs/`, `ana.py` counts the time spent walking in place). A ranged walker (it orbits the party,
  `PursueActionMode::RangedOrbit`) spawned 228 off a fixture's wall, with the party down the same wall:

  | Probe | Fixture | Body | Held, walking in place |
  | --- | --- | --- | --- |
  | `o_dd12_a`, `o_dd12_b` | DD-12 `gallery_w` scon100 (r 30) at 128 | Water Elemental 202 | 40 s, 41 s at 90.0 from its axis, 60 off the wall |
  | `o_xd12_a`, `o_xd12_b` | XD-12 `wall_torch_037` torch02 (r 7) at 128 | Water Elemental | 31 s, 20 s at 67.0 |
  | `o_xd09_a`, `o_xd09_b` | XD-09 `torch_48` torch01 (r 8) at 128 | Water Elemental | 11 s, 10 s at 68–78 |
  | `o_6d06_b` (MM6 world) | shipped **MM6** 6d06 `6torch01` (r 8) at 128 | Cleric of the Sun 160 | 38 s at 68.0 |
  | controls `o_dd12_c/d`, `o_6d06_a`, `o_6d10_a` | runs that never touch a fixture | | no walking in place |

  The 11-23 binary (`build-mx`) also holds `o_6d06_b` (31 s, inside the torch's cylinder) and `o_dd12_a` (18 s), so the
  hold is older than F63. F63 changed where the body stops; it did not create the hold. The snag is the movement
  response at a corner made by a wall and a round collider. It holds a body whenever the body's move points into that
  corner. Thin torches do it too, and so do the shipped MM6 maps.

## DECISION

**Fix the movement response in the engine (A1). Change no Xeen data and no decoration rows.**

1. **Engine, test first (A1).** In the shared indoor movement (`game/indoor/IndoorMovementController.cpp`, the swept
   response where the nearest hit is `SweptCollisionHitType::Decoration` or `SpriteObject`), an **actor** whose step is
   stopped by a static round collider, and whose ordinary slide along it gets no further (it also touches a wall face,
   the corner case), takes the rest of that step horizontally away from the collider's axis. That is MM6–MM8's
   reaction to an actor hitting a decoration. A fixture's axis always lies nearer the wall than the body's centre, so
   "away" always leads out of the corner. If the AI steers it straight back in and the probes still hold, the rest of
   the step instead follows the collider's tangent that leads away from the touched wall. Actors that slide past today
   are unchanged, and the party keeps its slide (it is steered by the player). Outdoors: A1 checks whether
   `OutdoorWorldRuntime`'s actor movement has the same corner (a decoration against a BModel wall) and applies the
   same rule there if it does.
   - Doctest (`tests/IndoorMovementRecoveryTests.cpp`, beside F63's): a body of radius 60 touching a wall, with a
     cylinder of radius 30 whose axis is 12 off that wall, moving into the corner, moves at least 32 within 10 steps.
     Fails before the change, passes after.
   - Scenarios from the probes, with assertions: `tests/scenarios/xeen/fixture_corner_dd12_sconce.yml` (`o_dd12_a`) and
     `tests/scenarios/xeen/fixture_corner_xd12_torch.yml` (`o_xd12_a`). At 10, 20 and 30 s after the spawn the actor
     stands more than combined radius + 16 from the fixture's axis (106 and 83) or has passed it. Also
     `tests/scenarios/mm6_fixture_corner_6d06_torch.yml` (`o_6d06_b`, MM6 world, 84). All three fail on today's binary.
   - Keep green: F63's cylinder-slide doctests and XD-14's kennel pit werewolf, DD-26's six playtests,
     `tools/xeen/regressions.sh`, the MM6/MM7/MM8 scenario shards. Name any MM6–MM9 behaviour change at the merge
     point, as usual. The only intended change is that actors no longer walk in place against a wall fixture.
2. **Maps: nothing.** Fixtures keep the lamp rule's heights (MM6–MM8's 80–256, `formats/LIGHTS.md`). No lane raises
   torches or sconces. DD-26's 20 sconces stay at 240 (DD-08's height): they look right on the dark band, are already
   baked, and do no harm. Do not revert them.
3. **The check that keeps it fixed** is the doctest plus the three scenarios (they join `regressions.sh`'s scenario
   list and A1's merge-point run). It is not a map check: the maps are not at fault.
4. **Fallback** (only if A1 finds at its merge point that the response cannot change without an MM6–MM8 regression):
   option (a) for Xeen only. `check_monster_fit.py` gains `fit.fixture` (error): a solid wall fixture within reach of a
   walker, as `measure.py` decides, whose foot is lower than that walker's body height + 16. It is fixed by raising the
   fixture's foot to the next multiple of 16 at or above that (240 clears every walker on today's maps), if fixture +
   model height fits 16 under the ceiling. Otherwise move the fixture to a wall walkers do not reach, or keep the
   walker's leash off it. It joins `regressions.sh` at 0. The 23 maps above are rebuilt and baked through their own
   generators. A1 then reports MM6–MM8's exposure as an open item instead.

## WHY

- **The fault is in the engine, not in the data.** The same layout (a torch at 128 on a wall, a body taller than 128)
  is in 92 % of MM6's 4,273 wall fixtures. The probe holds a Cleric of the Sun against a shipped MM6 torch for 38 s,
  just as it holds the Water Elemental against Xeen's torches and sconces. Raising Xeen's fixtures would hide an
  engine response gap in one world and leave MM6–MM8 broken. That is the masking the user's rule and AGENTS.md
  forbid ("fix at the source, then every site of its kind, with a check"). D-192 went data first because there the map
  data was wrong (hull tops over the land). Here the data matches the originals.
- **Rejected (a), raising map by map:** 765 sites on 23 maps to rebuild and bake. It does not fit everywhere: DD-10b's
  215-high golems in 352-high rooms with a torch 130 tall leave no height that clears them under the ceiling. The
  torches drift up from MM6's 128 look, a check would gate installs on an engine fault, and MM6–MM8 stay exposed. It
  stays only as the fallback.
- **Rejected (b), no collision for wall fixtures:** on the engine rows it changes MM6–MM8 data away from the originals,
  where torches collide and the party bumps them. On Xeen-only rows it means copying about 15 engine rows with sprites
  and bindings into 4001–4999 and renaming about 1,500 placed entities on about 45 maps (ids are stored in built maps;
  rebuild and bake). Either way the party's camera passes through the brackets. It also does nothing for other round
  colliders near walls (barrels, cages, bone piles) or for MM6–MM8.
- **What the player sees with the decision:** nothing new. Torches and sconces stay where MM6–MM8 put them, and the
  party still bumps them. Monsters stop grinding against them. The change applies only where an actor is held today,
  so actors that slide around round obstacles (F63's case) move as before. The MM6–MM9 risk is a narrow movement
  change, covered by the MM6 probe and the shards.
- Precedents: D-185 (`check_monster_fit.py` is the fit gate; it is not extended here because nothing in the maps
  needs fixing), D-192 (test-first engine change with a closing scenario, no general workaround), D-7.2 (shipped maps
  stay as they are).

## WHO ACTS

- **A1:** the engine change (one branch in the swept response, plus an outdoor check), one doctest, three scenarios,
  and the merge-point run. Medium: about a day with the tests. The probe scenarios to start from are in
  `output/xeen_fb/p7_d208/sc/` (`o_dd12_a.yml`, `o_xd12_a.yml`, `o_6d06_b.yml`), with `ana.py` beside them.
- **Orchestrator:** the three scenarios join `regressions.sh`'s list after A1's merge point, and the DECISIONS.md row.
- **A7, A8, A5, A6:** nothing. Only if A1 invokes the fallback: A7 adds `fit.fixture` to `check_monster_fit.py` (from
  `measure.py`), and A7/A8 raise per map (23 maps), rebuild and bake.

## REVERSIBLE

Yes. The engine branch only acts where an actor is held today, no data changes, and DD-26's raise stays either way.
Confidence 75 %. The doubt is whether bouncing away from the fixture alone frees an orbiting actor, or whether the
tangent step is needed too; the scenarios decide.

## SUMMARY ROW

| D-208 | 2026-11-27 | Solid wall fixtures that snag walking monsters (decider) | Engine, not data: the hold is the movement response at a wall + round-collider corner (probes hold a Water Elemental 40 s at DD-12's sconce, 31 s at XD-12's torch, an MM6 Cleric 38 s at a shipped MM6 torch; 765 Xeen sites on 23 maps, 92 % of MM6's wall fixtures under 200). A1 test-first: an actor held by a decoration or sprite object at a wall takes the rest of its step away from the collider's axis (MM6–MM8's reaction; tangent away from the wall if needed), party unchanged; doctest + scenarios fixture_corner_dd12_sconce / _xd12_torch / mm6_6d06_torch join regressions. No map changes, rows keep collision, DD-26's 240 stays. Fallback if MM6–MM8 regress: check_monster_fit `fit.fixture` + per-map raises. 75 % Detail: reviews/D208_DECISION.md | A1; orchestrator (regressions) |
