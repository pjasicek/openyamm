# Lane RT: the campaign route's final rest (2026-11-27)

Brief: the full route failed at step 2113/2122 (`member_points.spell_points` of Miranda 3, wanted 20+) after the camp
on Gate Mesa; the map-2 route the same at 1361/1370. Lane HF read the party as Dead/Unconscious/Paralyzed: that was
`std::bitset::to_string()` read from the wrong end (bit 0 is the rightmost character).

## Cause

- Probe (`output/hesper_hive/RT/save_probe2.yml`, `conditions()`): at `vo_before_d14` (after the Queen) every run since
  2026-11-26 has three or four members Insane, with Weak, Fear, Poison/Disease Medium and Severe. At `vo_before_d13`
  none is insane. Only the Hive Queen carries Insane (`world/source/monsters.yml`, `bonus: Insane`; the Queen's well
  is never drunk on the route). Immortal mode stops damage only (`Party::applyDamageToMember`), never conditions.
- `Party::restAndHealAll` leaves an insane member 0 spell points (MM's rule); the camp asserts member 0 (Miranda).
- The two passing runs (V-Q full 1795708866, map2 1795706933) were the two of seven where Miranda stayed sane: in the
  other two 26 Nov runs (which stopped earlier at a click) she was insane too. Not a regression from MG, ES, HF, KI3 or
  MU: a latent coin flip in the route. The relics (H-102) played no part (the 15:44 map-2 failure had them).

## Fix (route only; no engine, data or Lua change, nothing to install)

- `tools/gen_campaign.py` `home()`: before the camp, the High Priest (Elana, member 2) casts Cure Insanity (spell 64,
  skill 10, Grandmaster) on each member, then a `play_lua` errors if any member is still insane. The rest and its
  spell-point assert stay as they were.
- Regenerated `tests/campaign_route.yml` (2128 steps) and `tests/campaign_route.map2.yml` (1376); only those 28 lines
  differ (`vq_kreegfall_refill.yml` unchanged). `tests/campaign_route.md` lists the change.
- Tail check: HF's `route_tail_probe.yml` with the cure (`RT/tail_cure.yml`) from today's failing `vo_before_d14`
  passes on the shared root (insanity cleared on all four; the rest clears Weak and Fear).

## For lane HR

Nothing in the root or `assets_dev` changed. Rerun both campaign routes after the mount as planned; they now cure the
Queen's madness before the camp.

## Runs

All on the shared root with `build-hesper/game/openyamm` of 17:02 (lane HR's build). HR repointed the root to
`assets_dev` at 17:07:13, in the middle of the first runs:
- Full route `V-Q/campaign/full.1795795325`: failed at step 158 when D01 could not load at the remount. Rerun on the
  mounted root, `full.1795795857`: **passed 2128/2128** (the camp's assert: Miranda 151 SP).
- Map-2 route `V-Q/campaign/map2.1795795347` (from the 16:50 checkpoint; it started before the remount):
  **passed 1376/1376**.
- Hesper suite (`lanes/HF/hesper_suite.sh`, `HF_SUITE=../RT/suite`): 67/70. The three failures (es_shield_no_flinch,
  k10_black_pool, k10_dungeon_clicks) started at 17:07:12-14 and could not load a map during the remount. Rerun on the
  mounted root (`RT/suite_rerun`): 3/3. **70/70.**
