# mm7_7m452 · Claude last round · FINAL CANDIDATE in `ready/` (27 December 2026)

Everything ordered for the last round is done. `ready/` holds the goblin and the billhook with all levels, `actors_rows.patch`, `sha256.txt` and [INSTALL.md](ready/INSTALL.md). Nothing installed, nothing committed, nothing running. Next: the lead's gates and the install, when the user says so.

| File | sha256 |
|---|---|
| `ready/mm7_7m452.glb` (= `next/`) | `5c0ea84fc501cbe51b9b0b47cf94c441773316b7fa39d3201bce7352cb17bacc` |
| `ready/mm7_7m452_billhook_astra.glb` (= `next/`) | `e4df4c6f9938c4afaa81a9122fd5f3d4091d374f804f701fc38ae2a7d908f728` |
| `ready/actors_rows.patch` | `5c64809c09489f3cb7a7af2ae9e2c75e8fcda3ac1a7ddfb5dae75b344ff12591` |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| Goblin | 11,368 | 3,494 | 1,446 | 823 |
| Billhook | 562 | 281 | 139 | 66 |
| Together (budget) | 11,930 (12,000) | 3,775 (4,000) | 1,585 (1,600) | 889 (900) |
| Shadow | 1,189 | 990 | 590 | 345 |

## merged_1.md

High 1 to 3 and Medium 4 to 10 repaired (F46 to F55), corpse (12, Low) lowered (F56). Low 11, 13 and 14 not repaired, see below.

## Gates (`work/claude/gates/`)

| Check | Result |
|---|---|
| Gate scripts (`all.txt`, `gait.txt`) | passed, no FAIL. Measured on the grey export; faces and all eight clips of `ready/` are identical to it |
| Contact of billhook and arms with the body (`clash.txt`) | 0 mm in all clips |
| Spikes (`spike.txt`), reversed faces (`backs.txt`) | 0 mm; at most 1.0 cm2 |
| Head turn 30/15 (`turns.txt`, `turns_death.txt`) | Attack: 14 mm in the wool at .60, 2 mm in the arm; Death +30/+15: topknot 16 mm, head 7 mm in the skin; all other clips 0 |
| `forearm_turn.py` (`forearm.txt`) | at most 16.8 degrees (Attack) |
| `see_through.py`, LOD0 to LOD3 (`see_LOD*.txt`) | 34, 34, 77, 146 rays of 3.4 M (targets 300, 400, 800 for the far levels) |
| `far_gate.py`, all frames of all clips (`far.txt`) | passed |
| Standing height | 1.761, 1.762, 1.766, 1.767 m |
| `texture_quality.py` (`work/tex/texture_quality.txt`) | body 73 % of 2048, head 69 % of 1024, billhook 53 % of 1024 |
| Game | day (7out01) and dungeon (6t5), private copy, LOD0 forced; the far levels were not looked at in the game |

Boards in `review/claude/final/`: `five_views`, `walk_front` (beside 7m452wb0), `belly_at_5m`, `recovery_before_now`, `attack_frames`, `attack.mp4`, `levels`, `nine_looks`, `game_day_dungeon`.

## Remaining flaws

- Left forearm up to 55 display px just below the elbow, limit of the order 54.
- Toes slide back 4 to 5 cm before lift-off in Walking and Jog (Low 11).
- Tone borders at shoulders and nape, darker patch at the crown, some ear colour on the temple (Low 13).
- Loose hair triangle below the root of the topknot, Attack .70 (Low 14).
- Right thigh and forefoot from the front, topknot stands off the skull, socket clips the topknot at Attack .37 (review, not ordered).
- Head turn: the values above 10 mm in the table.
- LOD3: head flatter behind, small jagged rim at the boot tops; both below what 64 px show.
- By day skin, boots and wool are lighter than the sprite, in the dungeon most tones darker (as at STOP B).

## Building again

- Shape, attack, cloth, grey export, gates: `last.sh`. Body bake, spikes, tones, export to `next/`: `last_paint.sh`. Far levels: `far/far.sh [nomesh] [nobake] [nogate]`. Boards: `tex/final.py`, `far/far_board.py`. Each through `lane_e.sh local 10 bash ...`, in this order; after a change of the shape or of `tune.json` the far levels must be built again.
- Do not run `all.sh`, `full.sh` or `finish.sh`: they build from before this round. `last_shape.py` always starts from `work/before_last/claude/`.
- `tex/export.py`: `NEAR=1` leaves the far levels out, `NOLINE=1` the turned copies, `OUT=` writes elsewhere.

# Older: state at STOP B

## State (27 December 2026)

- Shape: 11,930 triangles with the billhook, gates passed (`work/claude/gates/`). Vertices and all eight clips of `ready/` are identical to the gated build in `export/`.
- Paint: 62 new pictures in `references_repaint/`, nothing of the old paint. Boards in `review/claude/stop_b/` (`tex/stop_b.py <board>` builds them).
- Atlas: body 2048, 73 % used, median 989 px/m (999 without the wool, wool 779); head 1024, 69 %; billhook 1024, 53 %. Output of `texture_quality.py`: `work/tex/texture_quality.txt`.
- `ready/actors_rows.patch`: 18 rows with head turn 30/15.
- Change a tone: edit `scripts/claude/tex/tune.json`, then `lane_e.sh local 10 bash scripts/claude/tex/grade.sh`. Change a picture: `tex/paint.sh <set>`, then `tex/body.sh`. Game pictures: `tex/game.sh`, tones: `tex/tones.py`.
- After a new build of the shape: `tex/spikes.py shape`; after `merge.py Body` or `bake.py Body`: `tex/spikes.py paint` (`body.sh` does the second). State of STOP B: `work/stop_b_state/`.
- If the shape changes: `tex/freeze.py again`, then UVs, bake, projection again. `work/tex/frozen/geo_*.npz` are the locked layouts.

## What is valid now

- Mesh, weights and clips come from `scripts/claude/` alone. Astra's `scripts/*` and `work/{rig,bill,clips}.npz` stay untouched as the "before" of the comparisons. `export/` holds my grey GLBs, `ready/` the textured candidate.
- The model faces Blender -Y, his left is +X, metres. The billhook lies along local +X in Sword space.

| Script | Does |
|---|---|
| `all.sh [step]` | build: 0 base, 1 hand (`HAND=1`), 2 man, 3 wear, 4 wear_b, 5 low, 6 remap (all clips except the attack) |
| `finish.sh` | attack `ax1` from `attack.json`, cloth, export, gates into `work/claude/gates/` |
| `full.sh [step]` | both, then see-through and contact checks. 5 to 15 minutes, mostly waiting for the lane |
| `pictures.sh` | donors, films, before/after pairs, grey sheets. Never beside a running `full.sh` |
| `heights.py`, `runs.py`, `overlay.py` | native bitmap and model at equal height: joints, limb widths, outline |
| `blow_numbers.py`, `turns.py`, `clash.py`, `holds.py`, `holes.sh` | speeds of the blow, game's head turn, contact, grip, open rays |

Bone lengths are in `skel.py` (`UP`, `LO`). A change there needs the grip solved again (`HAND=1 all.sh 0`).
Dense meshes for the bake: `work/claude/high.npz` (body), `work/claude/bill_high.npz` (billhook), game mesh `rig.npz`, `bill.npz`, clips `clips.npz`, all in `work/claude/`.
Donor clip names are only in `work/`.

## Open at STOP B

- By day skin, boots and wool are lighter than the original sprite, about as on the installed model; in the dungeon most tones are 10 to 40 % darker than the sprite.
- Death with the head turned +30/+15: topknot 16 mm in the skin at frame 26, head 7 mm at frame 36; the other corners are clean.
- Mean density of the body 989 px/m instead of 1,000; density spread 1.39 (aim 1.3) because the wool is scaled down on purpose. Billhook atlas 53 % (aim 65 %), long thin parts.
- Soft remains of a tone border on the shoulder beside the fleece, seen at 1 m.
- In the wind-up 64 % of his face is visible at 0.70 s (accepted by the lead).

## Next

Wait for the merged list of the one review pass, then High and Medium repairs together with LOD1 to LOD3 and shadows (`../opus_wave/REDUCTION_BATCH4.md`), gates once, `INSTALL.md` into `ready/`.

## Unchanged from the Codex rounds

- Binding: scale 107.79, head turn 30°/15° (approved), strides 1.49 and 2.10, Attack 1.60 s with impact 0.80 s, 18 rows (439-447 and Rise of Baa 14245-14253), skins `7m452_a1` to `7m452_c3` = palettes 453, 454, 455, 393, 493, 494, 495, 497, 498. `rows.py` checks them.
- Private game runs: `scripts/private_game.sh` replaces only directory entries of the private copy, because the assets are hard links. The live fight needs Normal in place of Wimp for row 446, only in the private copy.
