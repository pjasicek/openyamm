# Handoff: mm7_m442, goblin woman with a sickle (2026-12-23, second agent)

Read first: `../opus_wave/BRIEF.md` (contract), `../opus_wave/ASTRA_TIPS.md` (binding, wins over the brief), then this file, then `README.md`.

## Far levels and shadows reduced, 2026-12-23 (installed, accepted by the lead)
- Triangles: LOD0 11,585 kept byte for byte; LOD1 5,863 -> **4,784**, LOD2 3,000 -> **2,473**, LOD3 1,800 -> **1,640**; shadows 11,585 / 5,863 / 3,000 / 1,800 -> **3,800 / 2,400 / 1,610 / 869** (20,228 -> 5,920 vertices, doubles joined); sickle 384 kept, 200 / 100 / 60 -> **160 / 72 / 48**. Older numbers further down are from before.
- Installed: `export/mm7_m442.glb` (sha256 ce7cea51...) and `export/mm7_m442_sickle.glb` (89630ba7...); no `actors.yml` change. **Way back:** `bash ../mm7_m246_opus/scripts/reduce/install_any.sh mm7_m442_opus back mm7_m442 mm7_m442_sickle` installs the sources of `work/reduce/before/` (`SHA256SUMS`; cooked files and textures in its `assets_dev/`).
- **Rebuilding with the project's own scripts (`run6.sh`, `low.py`, `far_geo.py`) brings the heavier levels back.** The recipe is `work/reduce/r9.sh`, `r10.sh`, `r12.sh`: LOD1 from LOD0's own vertices over all poses (`work/reduce/near2.npz`, 4,800), LOD2 and LOD3 by `scripts/reduce/far.sh` with the budgets in `work/reduce/e/lods.json` and `f/lods.json`, lining twins where light came through (`leaks.py 2:.42 3:.32`), then `last.sh`. Tools: `../mm7_m246_opus/scripts/reduce/` with `REDUCE_PROJECT` set to this folder.
- Measured on the game's pictures against the level above (new, and the limit of 10 % over the old): LOD1 7.75 (8.58), LOD2 15.67 (15.74), LOD3 10.49 (11.40). There is no room left: LOD1 with 4,600 and LOD2 with 2,300 went over; at LOD3 lighter sleeves, hair and sash went over and thinner boots showed holes.
- LOD0 stays: 0.9 % of its triangles can go within 1 mm, 6.4 % within 2 mm.
- Sheets old | new: `work/reduce/film/p_f/LOD1.png` to `LOD3.png`, `p_c/overview.png`; the installed files as living actors: `work/reduce/film/after_install.png` (death and running; the peasants flee, so no strike in it).

## State
- **Installed 2026-12-23**: `mm7_m442.glb`, `mm7_m442_sickle.glb` and 18 rows (nine MM7, nine Rise of Baa). Waits for the user's verdict. No other row uses the sickle.
- Verified backup: `work/before_install/` (`scripts/backup.py verify`). Way back: README, "Sixth pass".
- Validation of all worlds after the install: 1382 descriptors, 0 refused. Parsed rows: only the 18 differ from the backup, each in stride, run stride, pitch, attack clip and impact.
- Meshy credits used: 0. Codex: 12 picture sets (46 painted views).

## Files (source of truth)
- Installed from `export/mm7_m442.glb` and `export/mm7_m442_sickle.glb`; rows by `scripts/bind_live.py`.
- Game mesh and rig: `work/rig.npz` (topology final), clips `work/clips.npz`, sickle `work/sickle_low.npz`. Detailed mesh: `work/high.blend`.
- UVs, frozen and write protected: `work/geo_Head.npz`, `geo_Body.npz`, `geo_Sickle.npz`. State at the freeze: `work/backup_freeze/`. State of STOP B: `work/backup_stopB/`.
- Painted pictures: `references_repaint/*.png` (over the renders in `work/repaint/`); projected: `work/repaint/paint_*.npz`; settings `scripts/tune.json`, `scripts/lods.json`; maps `work/maps/`.
- After the freeze: README, "Fifth pass" (commands and rules). `finish.sh`, `low.py`, `uv.py` are over: they would change the frozen mesh.

## How to run
Absolute paths, `P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus`. Blender 5.3.1 (`/snap/bin/blender`, extensions still in the 5.2 folder), MPFB extension, python `../claude_shared/gltf_venv/bin/python`. The scripts set TMPDIR to `work/tmp` and queue through `../opus_wave/heavy3.sh`.
Times are with a loaded PC; most of it is waiting for a slot.

    bash $P/scripts/finish.sh low           # after a change of low.py: game mesh, rig, clips, rig relaxed on these clips, clips, every gate, all report pictures (15-20 min; run it with nohup, wait for FINISHED in work/logs/_finish.txt)
    bash $P/scripts/finish.sh               # the same without the game mesh (rig, clips, gates, pictures)
    bash $P/scripts/quick.sh                # rig, clips, contacts and stretch only (about 5 min; work/logs/_quick.txt)
    bash $P/scripts/full.sh                 # everything from the body on, clay pictures, clips, gates (about 8-12 min)
    bash $P/scripts/all.sh "head"           # one or more parts, then game mesh, rig, clips, gates; "" = game mesh on (about 6-10 min)
    bash $P/work/patch/fin2.sh              # rig, clips, all gates, corpse, edges, check_glb, report pictures, shared see_through, head turns, hands, silhouettes (about 8-10 min)
    bash $P/scripts/face_try.sh a b         # face variants from work/var/<n>.json beside the master (work/var/faces.png)
    $P/scripts/b.sh "poke.py"               # what shows through the vest;  "holes.py work/clay.glb Attack" = openings by part
    <venv python> $P/scripts/stretch.py     # longest edges per clip;  floor.py = corpse and sickle against the floor
`clips.py` goes to the second machine first (`on_server.sh`, 75 = busy, then here). `work/patch/tail_in.py` = where the pony tail lies inside a body part.
Blender crashed while drawing on this PC on 23 December (Vulkan); `b.sh` therefore starts it with `--gpu-backend opengl`. After a run check for `rror` in `_finish.txt` and the dates of the pictures: a crash leaves the old pictures in place.
Second machine: `../opus_wave/on_server.sh` / `scripts/sb.sh` (exit 75 = busy, run here); not for MPFB, i.e. not for `body.py`.

## Open list: the lead's message after STOP A (2026-12-23), point by point
- Freeze: **done**. Gap in the left sleeve kept; to be judged at STOP B.
- Pony tail arc: **done**. Sleeve in the body: Fidget corrected in the clip (6 mm now, was 9), Kick 7 mm only grazes and is unbound.
- Face, skin, cloth, hair, collar inside, nine looks: **done**. Waxy check: spread and normals pass, fine detail of the face passes since the short list (4.9).
- Far LODs: LOD2 3,000, LOD3 1,800, **done**.
- STOP B pictures: `review/stopB_looks.png`, `stopB_places.png`, `stopB_heads_hands.png`, `stopB_attack.png`, `stopB_death.png`, `stopB_lods.png`, `stopB_rise_of_baa.png`; single shots in `review/ingame/b*_*/`.

## Open list: the lead's second review of STOP A (2026-12-23), in full
> Goblin woman, STOP A second look: body, clothes, hands, clips and binding plan are accepted. The head and the sleeve length need one last change before the freeze; send ONE picture of the head and the sleeves, then freeze at my word. Everything that does not depend on them can go on meanwhile.

Answers: lengthen the sleeve to the wrist in Standing: **done**. `max_pitch_degrees` 20: **accepted**, in the binding list.
1. > Fringe. Take the bars out, let the cap's own edge form the hairline with 5 to 7 shallow points lying ON the skin, and model the two side locks as part of the mass.

   **Done**: six points, locks to the jaw.
2. > Face. It still reads as a young man. The width stays; high, clear cheekbones with a hollow below, a jaw that narrows to a small chin, large dark full lips slightly open, larger eyes with a dark lid line, thin arched brows. Change these five in the game mesh. Eye opening about 15 % larger, lips fuller by a third, chin narrower, cheekbones out. Bring the frown over as shape, moderate.

   **Done** in both meshes; eye opening 12.8 -> 14.8 mm at the lid rims (+16 %). Lips, brows and lid line are only tinted in the picture until the paint.
3. > Pony tail: about 20 % slimmer from the side, two or three broad grooves in the outline of the game mesh.

   **Done**.
4. > Sleeve hem: no triangular teeth. A smooth wave with enough points at the turns, both sleeves; close the thin dark slits at the blow.

   Hem **done**: smooth waves on both sides. Slits: see "Last numbers"; what is left is a faint line in the left sleeve in Standing.
5. > Small, if it takes minutes: teeth where collar and front border end, the notch in the right rear armpit.

   Armpit **done**. Collar: ends cut square; a dip of about 2 mm where the collar's corner dives into the border is left.
> Accepted as they are: left sleeve 12 mm into the hip in Jog if hidden after the change, otherwise 5 mm; stretch 2.5 at two trouser edges; Standing silhouette from three-quarter; Kick unbound; cloth 9 mm under the floor in Death.
> After my word: freeze, bake, paint, nine looks from the native palettes, LOD0-3, STOP B in the game with all nine looks. Far LODs: read "From the wave" in ASTRA_TIPS.md first. The 18 bindings stay a list until the install; try one Rise of Baa row in the game at STOP B.

## Open list: the lead's STOP A review, in full
> The motion is accepted, the head and the clothes need one more round. Do not freeze the UVs yet. 1. 11,430 is accepted, limit 12,000. 2. Proportions yes, face no. 3. Kick: yes as the second melee attack if the engine's rows take one; measure its contact at full reach of the foot. If they take one clip per role only, keep Attack and leave Kick in the GLB unbound, and say so.

1. > Face. It is broad, flat and staring, more a man's mask than the woman of the sprite. Narrower lower face, high cheekbones, a clear jaw, smaller and straight nose without the hooked tip, shaped lips. Eyes: the lids are too far open and the brow is a flat shelf; lower the upper lid onto the iris, add lid folds, tilt the brows into a frown. Ears smaller and closer to the head: in the sprite they hardly stand out.

   **Done**, but the later message below overrides the width ("your broad face stays broad") and wants visible ear tips. Lead must judge.
2. > Hair. The thin black strands on forehead and cheeks look like spider legs, and the two locks at the parting are loose bars. In the sprite the hair is one full mass combed back with a soft fringe line, short sideburn locks and a thick pony tail. Take the single strands out, model fringe and sideburns as part of the mass, give the cap broad combed grooves in the outline, and make the pony tail fuller with a rounded, tapering end.

   **Done** in the detailed mesh. Partly in the game mesh: the grooves of cap and pony tail mostly live in the bake. Three wide fringe locks were added after the tips (tip 2).
3. > Sleeves. In the sprite they are the richest part: wide bells gathered in many deep folds, hanging from the forearm, with a patterned hem. Ours are smooth cones with a lumpy edge. Model 5-7 long folds in the outline and a smooth hem.

   **Done** (seven folds). The right hem still folds sharply near the bent elbow, less than before.
4. > Vest, sash, trousers. Vest: broad light border as a real raised edge on front, neck and armholes. Sash: wrapped cloth with folds, lying on the body also when she bends; the stripes come with the paint. Trousers: creases at crotch and knee; now they look like latex. Boots: tongue and lacing with buttons in the detailed mesh.

   **Done**. The trouser creases are soft in the game mesh.
5. > The small mesh faults you listed: blouse flap, armhole pinch, throat crease, saw-toothed line at the sleeve.

   **Done**; the shoulder slit is closed too, the collar's lower edge is even.
6. > Hands. Round the fingertips; sickle hand: fingers closed on the handle, thumb across them.

   **Done** (`review/hands.png`).
7. > Sleeve into the hip in Walking and Jog, and pony tail into the back in Attack and Death: repair.

   **Done** except small rests, numbers below.
> Paint plan for later: nine looks from the native palettes; render all nine at STOP B. Export an untextured GLB and run see_through.py and gait_gate.py on it. Report again with: turnaround beside the native views at the same size, head from four sides, sleeves close up, attack strip. Wait for my answer before the UVs.

   **Done**, reported 2026-12-23.

## Open list: the coordinator's later message (three Astra reviews), in full
> Points from three Astra reviews, for your running round; do not freeze the UVs before they are done. Read opus_wave/ASTRA_TIPS.md first (binding; it says that your broad face stays broad).
1. > Right sleeve, frame 25: visible edges stretch from 18 to 91 mm at the raised arm. Spread the weights over several rings, armpit fold.

   **Done**: weights change over up to 167 mm of cloth and are relaxed on the clips; worst sleeve edge 2.4 (was 5.1, limit 2.5). No separate armpit fold was modelled.
2. > Ponytail crosses vest and collar at frames 31-33 of the attack.

   **Done**: no contact in any clip; it also clears nape and hair in Death.
3. > Weight: the pelvis drops 111 mm but does not move forward at all, both feet fixed. A short lead step or a lifted rear heel, and the way back.

   **Done**: left foot steps 170 mm, right heel lifts, pelvis 125 mm forward, both go back.
4. > Ear tips visible, more force in brow and lips. Keep the build, the sleeves and the striped sash; check the sickle's clearance.

   **Done**: sickle and both hands have no contact in any clip. The brow is weaker in the game mesh than in the detailed one. Sash stripes come with the paint.
5. > The model is also used by nine rows in assets_dev/engine/layers/rise_of_baa/actors.yml: your binding and clip names must fit those too.

   **Done on paper** (Binding below); not tried in the game.

## Open list: other tips
- Done: tip 8 (native action 1.0 s, blow at 0.900 s, ratio 0.90), 11 (corpse: vest and heels 3 mm, trousers 13 mm, sickle 18 mm above the floor), 13 (check_glb: no FAIL, one LOOK: 4 loose fragments), 14 (shared see_through).
- Done: tip 6, `review/round3_silhouette.png` (see README). Tips 15 and later belong to the paint, the LODs and STOP B.

## Last numbers
- Triangles 11,585 / 5,863 / 3,000 / 1,800; sickle 384 / 200 / 100 / 60. check_glb: no FAIL on both files. Gait gate with 1.29 / 1.47: PASSED.
- see_through holes: LOD0 748, LOD1 1,088, LOD2 1,906, LOD3 2,735, each of about 3.9 million rays.
- Waxy check (`scripts/wax.py`): face spread 37, fine 4.9 (target 4.5, raw paint 2.3), cheek 4.7; hands and chest see README.
- Known flaws: small grey flecks beside the collar and thin gaps at the armhole on LOD3 when enlarged; light tapes on the back slightly bent on LOD3; short dark line at the left sleeve from behind (accepted); sleeve 6 mm in the body in Fidget and Jog (accepted). A dead peasant turns into a loot sack about a second after the blow, as with the old model: the engine does that.
- Contacts and stretch as accepted at STOP A: sleeves at most 2.3, trousers 2.5, throat 2.7 in one frame of Death; sickle and hands touch nothing.

## Next steps
1. The user's verdict. For the lead: the regression case in README, "For the lead".

## Traps
- `low.py` has very long lines: a `#` comment in the middle swallows the rest (it once left 100,000 triangles). `rows()` parts and `collapse()` budgets are listed in the LOW line of the log; check it.
- The blouse must reach 27 mm under the armhole rims but only 15 mm under the front opening, else purple nicks or white shards appear. The blouse hem band ends at z 1.168 for the same reason.
- Pushing the collar under the vest turned it inside out; now the vest's neckline ends inside the collar.
- `rig_mesh.py` relaxes the weights on the clips of the run before; after a change of the mesh rig and clips must run twice (`finish.sh low` does).
- Do not edit `scripts/` while a chain runs: it reads them step by step. `fin.sh`/`fin2.sh` overwrite `review/`.
- `hand_gate.py` lists contacts at 0 mm depth: touching, not a fault. `see_through` never reaches 0 here.
- `Death` lowers the body onto the back, not the hands (`death()` in `clips.py`). Fidget, Hit and Death share `once()`/`lay()`: rerun every gate after a change.

- `finish.sh` writes one log: never start it again before the old run has printed its last line (`ps`), or an old FINISHED ends the wait too early.

## Binding (installed 2026-12-23)
Nine rows in `assets_dev/worlds/mm7/models/actors.yml` and nine in `assets_dev/engine/layers/rise_of_baa/actors.yml` (BaaInfected25, 26, 27, each A, B, C): `stride_length: 1.29`, `run_stride_length: 1.47`, `max_pitch_degrees: 20`, `attack_melee: Attack`, `events: attack_melee: impact: 0.900`. In Rise of Baa this replaces `attack_melee: Jog` with impact 0.29. All other names stay. Kick stays unbound: the engine takes one clip per role; contact frame 14 = 0.467 s of 1.300 s, toe 0.79 m ahead at 0.94 m height.

## Pictures
`review/installed_old_new.png` (backup | installed), `review/face_before_after.png`, `review/installed_lods.png`. `stopB_*` show the state before the short list, `round*` and `stopA_*` older ones.
