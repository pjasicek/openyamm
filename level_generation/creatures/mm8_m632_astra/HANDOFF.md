# Dark dwarf for MM8: hand-off, Claude round

**Final candidate, 27 December 2026.** In `ready/`: body with LOD1 to LOD3 and four shadow meshes, crossbow with three levels, `actors_rows.patch`, `sha256.txt`, `INSTALL.md`. Nothing is installed or committed. All 18 points of `review/final/merged_1.md` were worked on (`CLAUDE_FIXES.md`, F47 to F62); LOD0, clips and paint were accepted by the lead on 27 December and stay as they are; the holes in the far levels are closed (F62); no further review is planned (`opus_wave/lead_messages/leade_shorter_20261227.md`).

Order of the chain (builds into `work/ready_b3/`): `scripts/export.py`; `scripts/paint/{compose,pack0,levels}.py`; `scripts/rows.py` (patch and checksums); then copy to `ready/`. After a change of the mesh first `scripts/paint/addparts.py` (new pieces beside the frozen UVs). `scripts/paint/{project,merge}.py` only after new pictures. The old `scripts/{pack,levels,far}.py` and `final.sh` are Astra's and must not be run.
Levels: `levels.py` drops what is never seen in 26 frames, collapses the rest with meshoptimizer on LOD0's own textures and steps the corners of LOD2 and LOD3 out by 4 and 13 mm; budgets in `GOAL` and `OWN`. Then the lining: `LINING=0 levels.py` into a scratch folder with the output kept as `work/tmp/see/<tag>_keys.txt`, `lane_e.sh server 12 bash scripts/claude/see.sh <glb> <tag> LOD1 LOD2 LOD3`, `scripts/claude/lining.py <tag> <glb> LOD1:112 LOD2:84 LOD3:43`, and `pack0.py`, `levels.py` again. After any change of the mesh the lining is chosen anew: `levels.py` prints BARE when the list no longer fits.
Solved hands: `scripts/claude/fist.py` (closed fist), `scripts/claude/support.py` (under the stock); results in `work/claude/*.json`.
Boards: `boards_b3.py jobs`, `film.py jobs`, `close.sh work/tmp/{b3,b3old,film}.json`, `film.py join`, `boards_b3.py join`, `levelboard.py`, `scripts/game.sh cook group dungeon far1 far2 far3` -> `review/claude/final/`.
Gates: `scripts/claude/{measure.sh keep,floor,gravity,lengths,widths,wrist,stretch,folded,winding,daylight,beltmail,legmail,cover,stockbeard,forearm_turn,turns,handsize,beardhand}`; logs in `review/claude/gates/`.

## Remaining flaws

Seen or measured on the final candidate, none stops the install:

- Apron folded over itself at the raised thigh: up to 9 % in Running, 11 % in Sprint (one frame over 10 %). Small bits of the lining still come through the mail at the hip in Sprint (up to 1,600 mm2, as in the reviewed candidate).
- The raise in Attack turns the left forearm by 18.9 degrees in one key at 0.47 s; the gaits are at 8.2 and 11.1. The same gate gives 21.7 degrees for the calf in Sprint (Running 15.3).
- Wrists bend a lot: right hand 63 to 74 degrees at rest, up to 80 in Attack. The price of a hand that no longer turns on the stock.
- For one frame (0.45 s) the stock grazes a beard strand by 4 mm.
- At the crest of the recoil (1.08 s), seen from his right and below, the raised sleeve is an open hoop behind the arm.
- When he leans, mail still lies before the edge of the belt: worst frame 16,300 mm2 in Running, 16,800 in Sprint, 12,200 in Attack (reviewed candidate 27,600 / 27,300 / 19,300).
- Dead: the tip of one shoulder spike is 7 mm in the floor.
- Measures left as they are: left ankle 70 px (sprite 60), legs above the cuffs 78/75 (84/80), right toes 124 (132).
- Up to 670 mm2 of the inside of the skin under the jaw can be seen steeply from below in profile.
- Texture stretch, 90th percentile 2.22 on the body (before 1.25). Not only the dark linings: by stretched area skirt mail 22 %, shoulder plates 19 %, shoulder cloth 17 %, yoke 12 % (`stretch.py`). Most of it lies hidden: weighted by drawn pixels the value is 1.38, and 2.5 % of the drawn pixels are over 2.
- Outline against LOD0: LOD1 2 to 3 %, LOD2 8 to 11 %, LOD3 9 to 11 %. On LOD3 the outermost shoulder spike ends blunt, the fingers are one block, the boot cuffs are scraps and the white hem has a notch; a small violet patch lies on the back of the skirt on LOD2.
- Rays through the far levels: 191, 180 and 437 of about 4 million; LOD0 has 585 and is frozen. On the corpse LOD3 is up to 15 mm in the floor.
- The first shadow mesh has 17 loose fragments of 1 to 3 triangles.
- Not checked: a moving film of the level switches, shade with the new bracers, shadows on the ground close up, a normal game fight with this build.

## Keep

- Clip lengths, release at 1.05 s, strides, look limits, names of `B_Spine`, `B_Neck`, `B_Head`, `DarkDwarf`, `Crossbow` and all clips.
- The game draws front faces only (no `doubleSided` in the GLB, `cullState()` in `ModelRenderer.cpp`): a wrongly wound piece or an open tube is a hole. An earlier note here said the opposite. Run `winding.py` after every mesh change and `opus_wave/see_through.py` after every change of the levels.
- `pose.py` gives `pose()` with hair and skirt swing (slow, solved per clip) and `raw()` without. Working axes: millimetres, x his left, y forward, z up, left-handed.
- Hair limits in `sway.py`: `CAP`, `hang()`, `ground()`. After a change run `gravity.py` and look at Hit, Death and the corpse.
- Rim of the shoulder plates follows the upper arm by 25 and 10 % (`gear.py`, `give`).
- `sprite_attack_timing.yml` needs no change. The regression case does (Attack 1.90, Fidget 2.50), see `ready/INSTALL.md`.

Astra's older hand-off notes are in the frozen reports STOP_A.md, STOP_A2.md, STOP_B.md and in README.md.
