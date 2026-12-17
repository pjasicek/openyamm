# Animation time audit, 12 December

Read-only scan of 94 `assets_source/engine/models/rob_*.glb` files, 675 animations and
9,717 distinct sampler inputs within clips. Eleven inputs had repeated timestamps.
They predate this round of repaints. `claude_shared/gates/run_gates.py` rejects these
at pose evaluation. Unchanged-clip comparisons can pass because the source already
has the duplicates. No fixes to these four clips were included in the paint work.

| Model at audit | Clip | Repeated times |
|---|---|---|
| Fallen Angel b461d4ebf1 | Death | Both thighs, calves and feet have 65 duplicates each. Each toe has one at 2.3 s. |
| Ghoul 0678d8a13e | Rise | One shared STEP sampler input repeats 0 s across 111 channels. |
| Plague Zombie 9da4e6645a | Rise | Same input pattern across 99 channels. |
| Zombie 51450853ff | Rise | Same input pattern across 114 channels. |

Possible follow-up under the respective family leases

- In `rob_fallen_angel_claude/scripts/legs_together.py`, cast the combined clip and 30 Hz
  grid to float32 before taking unique times. Quaternions at repeated times differ by at
  most 3.51e-7 in norm after allowing for the equivalent opposite sign.
- In `rise_of_baa/scripts/reverse_clip.py`, a STEP key at the end of the source has
  zero span when reversed. Drop the zero-length interval before caching the output
  times and values. At duplicate times retain the later output value for the nonzero
  span. Largest value differences were 5.44e-7 in scale and 3.18e-7 m in translation.
- Check strict monotonicity on the serialized keys. Compare evaluated poses at the
  endpoints, interior keys and midpoints, then rerun the gates, viewer and installation
  checks. Record the intentional change to each animation before resuming byte comparisons.

Soldier's separate 60 Hz alignment tool now merges keys in float32. The 48 duplicate
times on its trial clip were caught before installation.
