# D-245 decider 2: XD-11 map design fix (2026-12-02)

**DECISION:** Add a second gate lever on the core side of gates 1 and 2. Keep every existing object, id, text and variable as it is.

- **Objects** (`level_generation/projects/xeen/xd11/dress.py`, `switches()`):
  - `switch:gate1_inner` in `room:core1`, on the core's south wall at about [864, -896].
  - `switch:gate2_inner` in `room:core2`, on the north wall at about [864, -256].
  - Both use the same form as the landing levers: `kind: lever`, height 140, size [12, 48], reach 40. Each sits beside its grille (x 528..752), on the straight part of the wall clear of the chamfer (96), and at least 192 from the cages.
  - Gate 3 needs no inner lever. `core3` can only be reached through gate 3 or by riding lift c up, and lift c only runs once gate 3 is open, so you can never be shut in there.
- **Events** (`dress.py`, the gate loop):
  - `evt:gate{n}_inner_lever` uses `preset: switch` with the same condition `{not: {map_var: gate{n}_open}}`, `opens: [door:gate{n}]` and `sets: {map_var: gate{n}_open}`, so it reuses `gate1_open` and `gate2_open`.
  - Text: "The bolt shoots back and the brass gate slides aside onto the landing."
  - Else text: the existing "The lever is down and the gate stands open."
  - The bolted text "The lever beside it on the wall works the bolt." stays, and is now true from both sides.
- **Ids:** `ids.lock.yml` only gains entries: events 41 and 42, door-namespace switches 24 and 25, and any new `once.*` variables after 8. Nothing is renumbered.
- **NOTES.md** ("The lift core") gets one added sentence: "each gate also has a lever on the shaft side, so a cage ridden down past a bolted gate never shuts the party in."
- **Playtest:** add one step to `playtest_exit.yml`, which already starts with `set_pose`:
  1. Pose in the quarters with gate 1 still bolted.
  2. Pull gate 2's lever, walk onto lift b and click it (it is at its upper stop, so this works today).
  3. Ride down to `core1` and click gate 1: assert the "bolted" text.
  4. Pull the inner lever: assert `door_state(8) == "open"`, then walk out to `landing1`.

**WHY:**
- In MM6–MM8 a bolted door always has its bolt on the side where you can be. A room whose only exit is worked from the other side, with a message pointing at a lever you can't see, is a trap the game doesn't explain. That breaks "no riddles the game does not answer" and "simple but fun".
- Nothing is skipped. Going up, the party must pass `landing1` (east stair, then still, frost door, west stair) and the quarters (the Librarian's door). So the inner lever only opens a gate they have already walked past. The "each opened gate is a shortcut" intent still holds.
- The engine fix (clicking a cage at its lower stop) brings back the ride up, but it leaves a dead end with a misleading message. So "do nothing on the map" is not enough.
- The alternatives are weaker:
  - Making the grille clickable from inside: the door event can't tell which side it was clicked from, so it would also open from the landing without the lever.
  - Unbolting on arrival by cage: invisible magic that also starts lift a without the player doing anything.
  - Moving the call buttons: only helps with the cage problem, not the dead end.
  - New text alone: still leaves the dead end.
- The call buttons stay where they are. Once you can always walk out, a button sending the empty cage away is an annoyance, not a lock.

**WHO ACTS:** A8, the XD-11 lane: `dress.py`, regenerate, rebuild, playtest step, NOTES. Separately, A1 lands the engine picking fix.

**REVERSIBLE:** Yes. Two switches and two events are added and the ids are append-only. Removing them leaves only unused lock entries behind.

**COST:** A full AGENT_GUIDE §5.1 pass under `xeen_xd11.lock`:
- Regenerate (diff the L4 against `.oymap/last` first), rebuild, private-root install.
- `oymap audit --reach --solve`, plus `check_exits`, `check_drops`, `check_open_sky` and `check_identity`.
- All playtests: 4 of 4 plus hostility.
- Install, then the indoor bake under the bake lock; it is about one bake because the levers change the meshes.
- §5.1 step 9: `key_npcs.py --write`, `check_actor_heights.py`, `stale_bakes.py --check` (0), `xeen_pack_reserve.py xeen_xd11` and `xeen_balance.py --check`.
- No monsters or chests change, so no `balance.py`.
- Saved XD-11 state resets on rebuild (the playtest runner prints STALE lines for it).

**SUMMARY ROW:** `| D-118 | 2026-12-02 | XD-11: riding lift b (or c) down past a bolted gate shuts the party in core1/core2 (Discord) | Add an inner lever beside gates 1 and 2 on the shaft side (switch:gate{n}_inner, evt:gate{n}_inner_lever, same gate{n}_open var, new ids appended, gate 3 needs none); bolted text unchanged; call buttons unchanged; playtest_exit step rides b down with gate 1 bolted and leaves by the inner lever; the engine fix for clicking a cage at its lower stop goes ahead separately. 85 % | A8 (map), A1 (engine pick fix) |`

The ruling I'm least sure of is leaving the call buttons where they are, rather than moving them where you can press them while standing on the cage.
