# Lane PF: big monsters' collision against the dungeons' doorways (2026-11-28)

The user: "crown pit fiend - too big collision body i think, cant get through some doors, gets stuck".

## Cause

The game moves an indoor walker as two spheres of its radius, the upper one ending at its height
(`IndoorMovementController`), so a body taller than a doorway stops at the lintel. Hesper's doorways are 256-320 high
and 256-320 wide; the Pit Lord tiers were 305/80, 324/85, 343/90 (height/radius, both families) and the Brood Mother
tiers 330/70. Engine check: a Crown Pit Fiend spawned in D14's Slope stood under the 320-high `open:shard_slope1`
lintel for 30 s (`output/hesper_hive/PF/runs/probe_before.*`).

## Fix (world data only)

`world/source/monsters.yml`: pitlords and pitlords2 A/B/C 232/60, 240/64, 248/64; brood D and brood2 D 248/64. The
models keep their scale (actors.yml 160/170/180, 236): MM's big monsters have collision smaller than their art.
`monster_descriptors.txt` installed 09:35:38. Maps placing the rows (frozen cylinders): D05, D07, D11, D12, D13
(FN's builds), Kreegfall (PG), Vharakesh (EN), D14 (PF: rebuilt, re-baked, installed).

## Tools and tests

- `tests/body_fit.py`: a grid over each built dungeon's floors, the points where a body fits, joined by step and
  drop; each placed or spawned monster must reach the party start (`--table-sizes`, `--explain`). It agreed with the
  engine on the D14 lintel and on the D12 dais flight (radius 64 and 72 walkers stop at its 32-deep treads).
- `tests/pf_pit_fiend_doors.yml`: the Fiend walks through D14's doorway to the party.
- `tests/actor_sizes.py`: the Cinderlings' flight assertion follows H-107 (they fly).

## Left for the map owners (found, not changed)

- D12 Mraal's pit: 2 Crown Cerberus and 4 Crown Hellmaws cannot leave the pit (its two flights are 128 wide with
  32-deep treads; bodies over about radius 50 stop on such treads). A ramp or wider, deeper flights would free them.
- D12 court dais: the three lords (62-72 radius) cannot come down the 6-step flight (32-deep treads), same cause.
- D12 Lady Ssekh's bower: 3 Noble Duellists and spawn 2's Nobles are held by fire bowl `banquet_2` at (-2800, 3780)
  right in front of the Bower Stair door (and `guard_3` at (2750, 3780) before the Observatory Stair): a bowl moved
  beside each door, e.g. (-3060, 3790) and (3060, 3790), lets radius-64 bodies through.
- Bosses kept to their arenas by their size: Grafted Custodian (D03), Crucible Mother (D01), The Brood Mother (D05),
  the Bulwarks (D08, D13: 200/384, they cannot leave their halls). D09's Hellwyrm Drakes (170/380) and Elder
  Hellwyrms (220/500) are wider than every doorway of the Roost; the whelps (120/260) are taller than its 256 ones.
