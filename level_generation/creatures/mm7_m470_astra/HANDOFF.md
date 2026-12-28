# Hand-off of mm7_m470_astra

1. Read `README.md` (state) and the last section of `../opus_wave/lead_messages/mm7_m470.md`.
2. Is a round running? `ps -o pid,ppid,cmd -p <number in the newest astra_s<n>.pid>`. If yes, wait for it. If no, read `astra_last_message_s<n>.md`.
3. The lead reviews at STOP A and STOP B, writes the fault list into the lead message file and a brief `lead_briefs/S<n>.md`, and resumes the same session with `leadf_run.sh`.

## Claude round • STOP E • 27 December 2026

Finished: LOD1 to LOD3, four shadow meshes, whole package in `ready/`. The user asked for a faster end: no more review, only the lead's gates. Not installed.

Next:

1. The lead's gates, then the install by `ready/INSTALL.md`.
2. Nothing else is planned. What is left is in `README.md`, "Known".

- LOD0 must stay `work/stopD_frozen/` bit for bit. `work/claude/pk.sh` proves it at every build. The backup of `ready/` from before is `work/before_reduce/`.
- `scripts/reduce.py`, `far.py`, `far_check.py`, `levels.py`, `proof.py` and `reduce/` are Astra's old tools for another shape: do not use them. The new ones start with `far_`.
- Never run `near.sh pack` or `d4.sh` now: `work/claude/lod/` exists, so they would write the far levels into `near.glb` without the colour ramps of the lighter levels.

## Claude round • STOP D • 27 December 2026

The points of `review/final/merged_3.md` are worked in: `CLAUDE_FIXES.md` F82 to F88. Commands: section "STOP D" of `README.md`; the whole chain is `work/claude/d6.sh` (about 15 minutes). Pictures and gate results: `review/claude/stopD/`.
Reviewed version: `work/before_final3/` (never write there); its scripts and clips: `work/claude/scripts_c3/`, `work/claude/c3_state/`.

Next:

1. The lead's answer to STOP D. No LOD reduction before it. There is no fourth review.
2. Then far levels and shadows by `../opus_wave/REDUCTION_BATCH4.md`, and the install, as in the C2 section below.

- After any change of the elbow weights run both `scripts/elbow_gate.py` and `scripts/sleeve_gate.py`, and look at both elbows from four sides (`work/claude/close4.py`, `close5.py`): the first gate alone passed a wrong solution.
- After any change of the hair run `scripts/mane_gate.py` and look at the mane from behind (`d_boards.py mane_back`).
- After a change of Death run `work/claude/clear_all.py` (hands against legs) besides `scripts/floor_gate.py`.
- Left as it is: the lower edge of the eyes from below (needs new points, the UVs are frozen).

## Claude round • STOP C3 • 27 December 2026

`ready/` holds the candidate, `review/claude/stopC3/` its pictures and gate results. The 13 points of `review/final/merged_2.md` are worked in: `CLAUDE_FIXES.md` F71 to F81. Commands: first part of `README.md`.
Topology and UVs are those of the painted model of C2.

Next:

1. The same three reviewers look for the last time, then their points.
2. Far levels, shadows and the install as in the C2 section below.

- After a change of the arm keys in `claws.py`, run `after_hit.py` and the clips again.
- Judge the skin only with all four game runs (`day`, `back`, `dungeon`, `dungeon_back`) and `scripts/skin_measure.py`.
- `work/before_final2/` is the version of the second review: never write there. Scripts `work/claude/ed61.py` to `ed81.py` are applied: do not run them again.

## Claude round • STOP C2 • 26 December 2026

The new shape is painted; `ready/` holds the candidate, `review/claude/stopC2/` its pictures. Lead F accepted it and asked for one texture round (`review/final/lead_answer_C2.md`), which is done. A Claude subagent works on it, not Astra.
Read `CLAUDE_FIXES.md` (F57 to F70 are this stop) and the first part of `README.md` (commands).

Next:

1. The same three reviewers, then their points.
2. Far levels and shadows last (`REDUCTION_BATCH4.md`). `collar.py`, `far.py` and `reduce.py` still use the part name 'Bib', which no longer exists (the top is one
   piece with the suit). `reduce.py` and `views.py` must take the skin count from `NSKIN` instead of `len(v)+len(split)`. Keep rings, claws and teeth as own
   coarse shapes. `pack.py` writes the far levels as soon as `work/claude/lod/lod1.npz` exists.
3. After the install: delete `work/claude/private_game` by its full path.

After any change in `head_warp()` run `work/claude/warpcheck.py`: it must show 0 below y 1360.

The green channel of the normal map is right (F46); do not flip it. Do not run the `work/claude/ed*.py` scripts again: they are applied.

Keep `work/before_claude/`, `work/scripts_astra/`, `references_repaint_claude/` and in `work/claude/`: `frozen.npz`, `paint_verts.npy`, `geo_*.npz`,
`detail_surface.npz`, `*_normal.png`, `*_ao.png`, `paint_*.npz`, `maps/`, `repaint/`, `claws.json`, `keys.json`, `near.glb`, `clay.glb`.
`work/before_final1/` holds the reviewed version. The private game copy hard-links files of `assets_dev`: never write into it.

## STOP B3 • 26 December 2026

Replaced by the Claude round above. Meshy spend is
0 credits. This candidate is in work/before_claude/ and the reviewed copy is in
review/stopB3/ready. The private game copy was removed after verification.

```text
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/REPORT.md
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/contract.txt
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/colours.tsv
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/game_day.png
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/game_dungeon.png
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/mm7_m470.glb
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/actors_rows.patch
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/sha256.txt
```

All twelve suit patches pass. Cuffs average 45.9 / 28.6 / 21.4 and are
very dark in the dungeon. grade.py takes the approved B2 GLB from
work/before_b3. Keep it and the matching rows intact. Use the README
commands for this grade. B3 changes only the four base-colour textures
and their gutters. The other 19 images, 676 accessors, animations, rig,
materials, variants and actor patch match B2. Retain the previous reports
and original captures for comparison.

## Accepted through B2

The 634 LOD0, skin and animation accessors match B byte for byte. Preserve
the geometry, UVs, rig, nine clips and ±35° / ±15° head turns. The wider
installed angles give 23 contacts among 1,424 poses. The approved attack
hits once at 0.63333 seconds with a second rake at 0.8 seconds. Keep the
1.55, 2.21 and 3.919 strides and descriptors 454–456.

Body triangles 11,970 / 3,450 / 1,480 / 898. Shadows 1,200 / 1,000 / 600 / 350.
No held mesh. Four influences, 60 joints. Ear span 331.058 mm throughout.
All three passes used. Every reduced mesh has 0 crossing pairs, 0 background
leaks and passing gait checks. Depth flags remain on the last two shadows
(97 / 146). See shadow_sprint.png. Watch the fine lacing and hair at LOD1,
the angular hands and teeth in forced close views, and the density spread.

Keep work/before_b2, work/keys.json, both UV blends, reference paintings
and prompts, the frozen charts, work/maps, work/lod and the reusable film
folder. Body and thumbs have new projection sources. README.md has the
commands and donor rationale. The private game copy is temporary. Recreate
it with scripts/game.sh copy for an authorized retest. Use the private
mount only. Preserve the baseline shots in review/ingame and review/stopB.
