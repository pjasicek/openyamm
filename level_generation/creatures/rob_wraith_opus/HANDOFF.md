# Hand-off, rob_wraith_opus

Everything runs from `scripts/`, results in `work/claude/`. Order after a change:

| Change | Run |
|---|---|
| shape of collars, breast, crown, V | `parts.py`, `prep.py`, `uv_extra.py` (Blender, packs anew), `wmesh.py`, `uvfar.sh`, then all below |
| near paint (numbers in `tune.json`) | `wcompose.py body`, `extra`, `head` |
| far maps | `wfarmap.py 1 2 3` |
| file | `wexport.py`, `cand.sh` (cook, rows, private game copy) |
| gates | `onelook.py` (one GLB per wraith for gates that know no variants), `contacts.py`, probes in `../mm7_m430_astra/work/claude/probes/` |
| game | `LOCAL=1 ../opus_wave/leadf_heavy.sh rob_wraith 6 python3 -B game.py <run> [--heads\|--fight\|--corpse [--one --id=]\|--level=N\|--old]` |
| all game runs and holes, then boards | `final_runs.sh [nogates]`, `boards.py` |

Monster ids: 14113, 14114, 14115 (`mmerge:rise_of_baa`). Do not run `uvfar.sh` or `uv_extra.py` for a paint change: they pack the atlases anew.

Two traps: material `Hidden` must stay BLEND (see `CLAUDE_FIXES.md` 1), and the glow mask must be an RGB picture (a grey one glows red).

The private game copy was removed after the STOP; `cand.sh` builds it again (`private_game.sh`).
