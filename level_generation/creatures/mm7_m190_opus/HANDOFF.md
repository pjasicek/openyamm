# Hand-off, mm7_m190 (newest first)

**2026-12-23 18:27: lighter levels, shadows and axe INSTALLED** (two GLBs only, `actors.yml` untouched; approved by the lead). A rebuild without `scripts/reduce/make_m190.sh` brings the heavier mesh back: README, "Reduced levels".
Backup: `work/reduce/before/`, back with `../mm7_m170_opus/scripts/reduce/install_two.sh mm7_m190 mm7_m190_axe back`. Do not run `scripts/install.sh`, `bind.py` or `rows.py` any more: they write `actors.yml`, which holds newer changes of others.

**2026-12-23, later: head movement (`../opus_wave/HEAD_BOB.md`). Walk2, Running and Sprint are repaired and INSTALLED at 10:24 after the lead's word (model only, `actors.yml` untouched); waits for the user's verdict.** No job is running.
- Installed: `export/mm7_m190.glb` from `work/clips.npz`; the cooked file equals the candidate's cook, `cooked_check.py` 0 stale of 3,402. Against the install of 07:32 only these three clips differ; mesh, UVs, textures and rows are the same.
- `work/installed/` holds the PREVIOUS install (07:32: GLB, cooked GLB, rows, clips, `clips.py`, `clips_set.py`). To go back, install its `mm7_m190.glb` with `tools/install_model.py`, and copy clips and scripts back.
- Numbers and curves: `review/headbob/bob.txt` (`scripts/headbob.py`); strips old / installed (= 07:32) / candidate (= now installed): `scripts/bob_strips.sh`; gates: `review/headbob/*.txt`.
- Next model-only install: copy the installed GLB to `work/installed/` first, then `scripts/install_model_only.sh`. `install.sh` writes the rows too.
- Result: Walk2 up 3.5, side 3.3; Running 3.5, 3.7; Sprint 3.3, 3.7; tilt at most 4 degrees. `check_glb.py`, gait gate and look pass; Sprint stride measured 1.935 (feet 1.994) against 1.973 bound.
- Left, accepted by the lead: in Sprint frame 5 the top of the left thigh stands 28 mm in the mail under the belt (installed 9), covered in the close-up `review/headbob/sprint_hip2.png`; the right skirt side still swings up in both runs; the axe touches the rags for three frames in both runs (10 and 12 mm).

**2026-12-23, first install. Installed at 07:32 after the lead's word (`../opus_wave/lead_messages/mm7_m190.md`); waits for the user's verdict.** 0 of 60 Meshy credits. No job is running.
- Installed: `export/mm7_m190.glb` through `tools/install_model.py`, rows Dwarf A, B, C of `worlds/mm7/models/actors.yml`. Unchanged, byte for byte: `mm7_m190_axe.glb`, the Rise of Baa rows. Backup with manifest: `work/before_install/` (`scripts/backup.py check`).
- `../opus_wave/cooked_check.py` clean after the install (0 stale of 3,401); run it before and after new pictures of the installed state. If `mm7_m190` is listed as STALE, a full cook put the old model back: install again.
- Back to the old state: copy the backed-up source GLB to a scratch file, install that with `tools/install_model.py`, and put `work/before_install/rows.yml` back into the three rows (temporary file and rename, through `../opus_wave/shared.sh`).
- Checks on the installed model: `check_glb.py` no FAIL, gait gate PASSED, look 30/15 clean, see-through LOD0 .073 %, LOD1 .084, LOD2 .148, LOD3 .182. Triangles 11,986 / 6,995 / 2,999 / 1,813.
- Known and accepted by the lead: ankle notch in the runs, sleeve hem and dark notch with the arm raised, skirt side in the Sprint, jagged boot rims on LOD3, weak texels of soles and linings, single see-through rays of LOD2 and LOD3.
- Still visible: a soft shadow at the far edge of the nose when the head is turned (`review/nose_line.png`, enlarged 12 times); the back edge of the beard lies up to 29 mm in the plate during Death and 12 mm in Dead, hidden; LOD3's mail shows no rings and its skirt has a brightness step in the middle; tiny collar bits on the plates' upper edge.
- For the lead: regression case in README. `donor.py` reads the old model from the backup now. Never run `low.py`, `rig_mesh.py`, `uv.py`; patches in `work/tmp/` are applied.
- `shoot.sh`: six runs at once can fill the graphics card ("Failed to create surface") or cut the fight tour short: repeat that view alone. If all three dwarves are missing in the picture, read `game.log`: the model was refused.

Older: **2026-12-23 05:05.** STOP A is passed (`../opus_wave/lead_messages/mm7_m190.md`, last entry and its correction). Points 1 to 3 are done, UVs are frozen (`work/frozen/`). Now baking and
painting; the order of steps is in `README.md`, "After the freeze". Next stop is STOP B in the game. Not done: the skirt side that swings up in the Sprint (it would let the thigh through the mail).
Steps `work/tmp/fz*.py`, `ed*.py`, `mk*.py`, `docs*.py` are applied; do not run them again.

What follows is the state at the freeze picture.

# mm7_m190 dwarven soldier: handoff, 2026-12-23 04:10 (freeze picture ready, waits for the lead's word)

Task: rebuild the MM7 Dwarven Soldier (ids 229, 230, 231 = Dwarf A, B, C, skins m190_a green, m190_b blue, m190_c red) under `../opus_wave/BRIEF.md`; `../opus_wave/ASTRA_TIPS.md` is
binding and wins where it differs. Prompt: `../astra_prompts/mm7/B07_mm7_m190.md`. Facts, donors and chains: `README.md`.

## State
- STOP A was reported and answered (last entry of `../opus_wave/lead_messages/mm7_m190.md`): rig, clips, grip, proportions, steel cuirass, horns and the DWARFKING chop are accepted; ten points to fix, ONE picture, then freeze at the lead's word.
- **All ten points are worked on; the picture is `review/freeze_check.png`** (04:05). Mesh, rig, clips and pictures belong together.
- **UVs are not frozen. Do not freeze before the lead's word.** Not started: bake cage, region list, tier ramps, paint prompts, LOD budgets (allowed now), then paint, tiers, LODs, candidate, STOP B, install.
- Nothing in `assets_source`, `assets_dev` or `actors.yml` was changed. No job is running. Nothing needed lies in /tmp.
- Older states: `work/tmp/pre_stopa/`, `work/tmp/pre_freeze/` (as reported at STOP A), `work/tmp/pre_holes/` (before the last mesh step).

## Files (all in this folder)
| What | Source of truth | Made by |
|---|---|---|
| body, fist on the haft | `work/body.blend`, `work/body_joints.json`, `work/grip.json` | `scripts/body.py` |
| plates, belt, boots, bracers | `work/parts.blend` | `scripts/parts.py` |
| mail, skirt, rags / head, beard, hair, collar | `work/mail.blend` / `work/head.blend` | `scripts/mail.py` / `scripts/head.py` |
| detailed model for the bake | `work/high.blend` | `scripts/high.py` |
| eyes and lids of both meshes | | `scripts/eyelid.py` (loaded by head.py and low.py) |
| game mesh, 11,990 triangles (limit 12,000) | `work/low.blend` | `scripts/low.py` |
| rig, 75 joints, 4 influences | `work/rig.npz` (`work/rigged.blend` keeps the first mail shares) | `scripts/rig_mesh.py`, then always `scripts/mail_weights.py` (shares of the mail solved on the clips of the last round; needs scipy) |
| clips | `work/clips.npz` (donors `work/donor_*.npz`) | `scripts/clips.py`, `scripts/clips_set.py` |
| grey export for the tests | `work/clay.glb`, `work/clay_parts.npy` | `scripts/export_clay.py` |

Scripts and outputs match. Edit steps `work/tmp/e17..39.py`, `ed1..13.py`, `fz1..19.py`, `mk.py` are already applied, do not run again.

## How to run (from this folder; Blender 5.2 as /snap/bin/blender; `scripts/env.sh` sets TMPDIR and the MPFB path)
1. `bash scripts/round.sh nobody`: the whole round without body and parts, 5-8 min. `round.sh rig`: only rig, clips, tests, pictures, 5 min. For body or parts too: `bash scripts/run.sh c_all.sh`.
   It runs on the server and falls back to this PC (`run.sh`). Logs: `work/logs/{body,full,stretch,see,stopa,skirtview,look}.log`. Boards: `review/`.
   `bash scripts/c_last.sh`: `round.sh rig` plus steps 2 and 3, armpits, corpse, collar against the face; it names every picture that was **not** drawn anew.
   Card full (`VK_ERROR_INITIALIZATION_FAILED`, pictures stay old, the exit code is still 0): `bash scripts/c_softall.sh` and `c_soft2.sh` draw everything on the CPU, 2-3 min.
   Only a part: `c_mail.sh`, `c_shape.sh`, `c_weights.sh`, `c_gate.sh`, `c_try.sh` (weights and gate on the old clips).
   **Freeze round (newest, use these):** `c_mesh.sh [all]`: game mesh (all = parts, mail, head, high too), rig, mail shares, gate, stretch, clay GLB, see-through, clips as they are; 3-7 min. `c_fzr3.sh`: only rig, shares, gate and look.
   `c_fzrig.sh`: also solves all clips (6-10 min); `c_only.sh Clip,Clip`: only those clips. Then `../opus_wave/heavy3.sh 5 bash scripts/c_fzend.sh`: checks, clip and look pictures, the board (4 min, CPU).
   Logs `work/logs/{fz,fzm,see,look,fzend}.log`: grep `rror` in `fz.log`, a failed `low.py` leaves the old mesh and the chain still says exit 0.
2. `python3 ../opus_wave/check_glb.py work/clay.glb`
3. `python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m190.glb --candidate work/clay.glb --set sprint=Sprint --set run=Running --set walking=Walk2` (about 2 min)

## The lead's ten points
1. Moustache: broad and flat, laid on lip and beard, ends sunk in and moving with the beard. 2. Lids lowered, brow down, frown fold, cheeks and nose wings as shape. 3. Five beard locks with points; plaits swell per segment.
4. Collar: calm edge, two folds; nape hair lies on it and tapers. 5. Shoulder plate: one dome, one rim, closed from below; the mail runs on under the collar (teeth seen with the arm up are gone).
6. Boots: narrow ankle, shin ridge, three lames, one sole. 7. Rivets of boots and bracers only in the bake (`*_rivets`). Cuirass: chest, three belly rows, shoulder blades.
8. Runs: belt visible in every frame, skirt on the lifted thigh. 9. Corpse: back plate 9 mm above the floor (was 55). 10. Beard: nothing in the plate on the side one sees; the hidden back edge beside the throat is still in it, see below.

The points of the first review (grip, attack, mail at the shoulder, weight) stay done: 0 of 332 hand vertices in the shaft, wrist -21 to 21 degrees, mail at most x2.2, pelvis 131 mm forward, blow at 0.64 s.

## Astra tips (numbers as in ASTRA_TIPS.md)
- Done: 4 grip, 8 ratio 1.28, 9 blow where the cut crosses the target (axe head peak 12.9 m/s, frame 19, 1.03 m in front, 1.19 m high), 10 leg support, 13 `check_glb.py` no FAIL.
- Done since: 1 for the lids (14-point loops, thickness, crease; the lips are not loops yet, the moustache covers most of the mouth), 5 (stretch), 11 (corpse part by part, below).
- Partly: 2 (five wide beard locks, points at the end; plaits swell per segment, strands only in the normal bake), 6 (`review/silhouette_small.png`, 200 and 96 px front, from the round of 2026-12-22, outline unchanged; three-quarter not made),
  7 (11,990 triangles, 10 free instead of about 200), 14 (2,823 holes of 3,378,437 rays, 0.08 %; it was 0.03 % at STOP A: Beard 818, Mail 673, Collar 525, Skin 143, soles 247; beard and mail are grazing edges, not looked at close up).
- Open: 3 (cloth folds of collar and skirt not checked against it), 15-19, 21 (belong to paint and STOP B). 20: see Binding and README.

## Numbers of the last round
- Beard in the breastplate, measured along the plate (`beard_in_plate.py`): seen side 0 mm in every clip. Hidden back edge: Death 34, Sprint 30, Running 29, Attack 26, Fidget 16, Walk2 13, Hit 7, Standing 3. `gate.py` says up to 41: it takes the nearest surface, rims included.
- Look (`look_check.py`, pictures `work/tmp/look.png`): yaw 30 and pitch 15 up and down are clean from the front since beard and plaits hang from `B_Neck` (they take half the turn). A small green corner of the collar shows beside the beard at pitch -15.
  `lookgate.py` still counts 17-68 mm at 15 down, all behind the beard's front.
- Belt hidden by the breastplate: Running 11-34 mm, Sprint 10-34 (was 48-89). Skirt in legs: Sprint 9 mm (frame 5), Attack 6, Death 5. Axe end in the rags: Sprint 21 mm (frame 0), Running 10 (frame 15).
- Stretch over 2: Beard x2.4 and Collar x2.3 (Attack 22-23), Skin x2.3, Mail x2.2, Mailskirt x2.0 (Sprint), Death Beard x2.2. Death frames 23-26: rags 7 mm under the floor.
- Gait gate PASSED, strides 0.9596 / 1.5226 / 1.9730. `check_glb.py`: no FAIL.
- Seen in the pictures: a small spike on the left moustache, long shading streak on the cheeks, collar tips as flat points from the front, lowest belly row faceted, sleeve hem crumples at the plate's rim with the arm high, one side of the skirt up to the belt in Sprint.

## Next steps
1. Wait for the lead's word to freeze. Meanwhile: bake cage, region list, tier ramps, paint prompts, LOD budgets; the goblin's scripts in `../mm7_m246_opus/scripts/` (read only) are the pattern.
2. After the word: UVs with `claude_shared/uv_atlas.py` (head 1K, body 2K), bake, paint, three tiers by region mask, LOD0-3 (read "From the wave" in ASTRA_TIPS.md first), candidate in the game, STOP B. Mail must read as rings, steel as worn steel with bright edges, skin alive (waxy-skin check).

## Traps
- `server busy` is normal: `run.sh` then runs here. After an edit wait 20 s before a server run (its file cache once gave an old script). At most 4 renders in one 4 GB call. No scipy in Blender's Python.
- Mail under the arm (old shape without armpit), tried and dropped: weights by x only (tongue of mail hangs back when the arm lifts); hem fully on the arm (x11.9, wing of cloth); a yielding edge under the plates (.15: the mail
  comes through the plate rims). More cloth solved it, not other weights. In `mail_weights.py` a full tie of the sleeve to the lame (weight 12, all round) made the bracer cut the sleeve by 40 mm: only the outer side, weight 3.
- There is no `Lame` any more; new names: `Boot.*_foot`, `Boot.*_sole`, `Boot.*_rim`. `rows()` in `low.py` picks rows of the detailed grid by number: a lining that is the last row must be in the list.
- Beard1, BraidL1, BraidR1 have `B_Neck` as parent in the rig, but `clips.py` solves them from `B_Head`. The beard's back edges use the collar's older shares (`collar_w` with arguments), else they stretch x3.4.
- Skirt in the runs: more pelvis tilt pushes the hip through; a more upright chest (`tilt`, `upright` in `clips_set.py`) and a loose time coupling fixed it.
- The shoulder plate is an open sheet: a signed distance calls everything below it inside. `elbowroom()` therefore measures plain distance.
- Pauldron share `.22 + .26` or `.15 + .33` in `clips.py` did not free the bracer; the lame is thin, so the depth in mm jumps between rounds. Compare frames and pictures, not only the number.
- `rags ... 0 mm in Breeches` in the gate is only a touch. The exit code 1 of the last round came from a `grep` without a match at the end of `c_all.sh` (fixed since, not run again).
- `c_tmp.sh`, `c_tmp0.sh`, `c_aud.sh` are leftovers. User's old complaints: knees must not bend backward, hip skin must not show through the mail, no six-finger hands.
- The `mm7_m190_axe.glb` haft is 19.8 mm at the grip, not 16. Never write in `../mm8_m412_opus/`.

## Binding, credits, sheets
- Proposed values: `work/binding_proposed.yml`. Text for the regression case: README, "For the lead: regression case".
- Meshy: 0 credits used of 60. Codex sheets: none made in this project; HD masters are in `references_hd/`.

## Pictures
New: `review/freeze_check.png`, `review/armpits.png`. In `work/tmp/`: `look.png`, `r_run.png`, `r_oth.png`. The others in `review/` show the STOP A state: stopa_turnaround.png, stopa_head.png, head_high.png (detailed head for the bake), stopa_hands.png, grip_body.png, stopa_attack.png, stopa_trajectory.png, stopa_attack_hand_r.png,
stopa_attack_hand_l.png, stopa_gaits.png, stopa_rest.png, skirt_check.png, holes.png (back faces culled, pink shows through), silhouette.png, silhouette_small.png, armpits.png (raised arms, front faces only).
