# mm8_m424 dark elf man: handoff, 2026-12-23 (installed with the relaxed stand and the steadier head, waiting for the user's verdict)

Contract: `../opus_wave/BRIEF.md` and, stronger, `../opus_wave/ASTRA_TIPS.md`. Decisions, donors, dagger frame, lessons: `README.md`. P = this folder, S = `P/scripts`.

## Reduced levels: installed 2026-12-23 in the afternoon (lead's order)

- **Installed now (second install, 18:22): `export/mm8_m424.glb` (sha256 fab1f04f...: new LOD1 head, 5,521 triangles, shadow doubles joined; backup of the first one, e6a855ba..., in `work/reduce/before_install2/`) and `export/mm8_m424_dagger_opus.glb` (e7c9a01e...)**, made by `scripts/reduce/final.sh`; README, last section: numbers, commands, backup. `lods.sh` alone brings the heavier levels back.
- The section below describes the file before (fab03726...); its clips and LOD0 are unchanged. `swap_clips.py` may still be used on the present export.

## The relaxed stand and the head in walk and run (user, 2026-12-23): accepted and installed at 10:28

- Order: the last two sections of `../opus_wave/lead_messages/mm8_m424.md` and `../opus_wave/HEAD_BOB.md`. The held-out dagger arm in Standing was a mistake; undone.
- **Installed: `export/mm8_m424.glb` (sha256 fab03726...)** with `install_model_only.sh`. Only the clips differ from the file of 08:04 (`swap_clips.py` proves it); rows and dagger are unchanged.
- Chain: `clips.py` (accepted clips, raised stand) -> `work/clips_raised.npz` -> `rest.py` (arms of Standing and the ends of Attack, Hit, Fidget, Death) -> `calm.py` (trunk, neck, head and hair of Walking and Running) -> `work/clips.npz` -> `swap_clips.py`.
  All of it with gates and pictures, 8 min: `bash S/stand_round.sh` (needs the helpers in `work/tmp`). One clip only: `rest.py only=Death`.
- Backup of the state of 08:04: `work/before_stand/` (29 files, verified; `project/` = scripts, clips, export). The old model stays in `work/before_install/`.
- Install again after a change of the model: `install_model_only.sh` (`install.sh` also binds the rows and checks an old hash: do not use it as it is).
- Pictures: `review/rest_*.png`. Page with candidate: `work/viewer/index.html#inst` and `#old` on the viewer's server.

## State

- The lead **accepted** (2026-12-22, 23:26) body, trousers, sleeves, hair, vest skirt, all clips and the dagger model: do not rework them. Also accepted as they are: the stretch
  of 2.9 to 3.8 in the death, the 3 triangles of hair in its frame 13, the skirt panel riding up in the run, the last see-through rays in crevices.
- STOP A passed on 2026-12-23 at 01:00, STOP B at 05:31 with a short list (`../opus_wave/lead_messages/mm8_m424.md`). Short list **done**: brow, socket and cheek hollow lighter; hairline without a line; belt, lapels, trouser hem, hand and dye specks at LOD1 to LOD3.
- **First installed at 08:04** with `install.sh`: `mm8_m424.glb`, `mm8_m424_dagger_opus.glb`, three rows of MM8's `actors.yml`. `mm8_m424_dagger.glb` is unchanged; no row uses it any more.
- File of 08:04 saved with scripts and maps in `work/good_20261223d/`, the present one with its clips and scripts in `work/good_20261223e/` (STOP B file: `good_20261223c/`). Game sheets: `stop_b_game.sh <run>`, textured strips: `stop_b.sh`, gates: `final_gates.sh`.
- UVs are **frozen** (`work/frozen/geo_Body.npz`, `geo_Head.npz`; body 67 %, head 70 % of the atlas): never run `uv.py` again. Bake done, all nine sets painted by Codex.

## Paint and LOD chain (from the frozen set on)

1. `bake.py <set> [i/n | ao]` (shards on the second machine with `CAP=9`), `bake_join.py`, `clean_normal.py`, `matcol.py`: normals, material number and AO in `work/<set>_*.png`.
2. `repaint_views.py [set]` -> `work/repaint/`; `codex_all.sh <sets>` with `references_repaint/CODEX_BRIEF.md` -> `references_repaint/<set>_<view>.png` (tracked, paid with Codex time: keep).
3. `project.py [set]` -> `merge.py` -> `compose.py` (all settings in `tune.json`) -> `export.py` -> tiers. `build.sh merge` or `build.sh compose` runs these -> `work/lod0.glb`.
4. `lods.sh [far]`: LOD1 with `build_lod1.py` (shared builder, cloth and lining kept apart), `stitch_lod1.py` and `lod1_normals.py`, LOD2 and LOD3 with a budget per part (`build_far.py`, `farparts.py`), own-part textures (`transfer_far.py`), twins (`line.py`) -> `export/mm8_m424.glb`.
5. `candidate.sh` cooks into `work/cand` with `bind.py`; `shoot.sh <name>` shoots it in the game (nothing installed). `tview.py` is the textured Blender view.

## Files (source of truth)

- Shape: `S/body.py` + `S/shape.json` -> `work/body.blend`; cloth `work/cloth_*.blend`, `suit`, `parts`, `trim`, `head`, `hair`.blend. Detailed mesh: `work/high.blend`.
- Game mesh: `S/low.py` -> `work/low.blend`. Rig and weights: `S/rig_mesh.py` -> `work/rigged.blend`, `work/rig.npz`. Clips: `S/clips.py` -> `work/clips_raised.npz`, `S/rest.py` and `S/calm.py` -> `work/clips.npz`.
- Untextured GLB: `export/mm8_m424_plain.glb` (dagger left out, `Dagger` joint kept).
- Face: `S/head.py` writes the sculpted cage `work/skin_cage.npz`, `S/face_low.py` (run by `low.py`) makes lids, lips, nostrils and the thinning from it.
- Grip: `S/grip_fit.py` -> `work/grip_close.json` (finger joints, place of the dagger in the hand), read by `rig_mesh.py` and `clips.py`. Hair of the death: `S/death_hair.npz`.
- **Shared dagger: `export/mm8_m424_dagger_opus.glb`, finished** (see below).
- All of these belong together. Copies of the set and of all scripts: `work/good_20261223b/` (git-ignored, this PC only). `good_20261223/` is the set the lead saw before the face round.

## How to run

`any.sh` tries the second machine and falls back to a heavy slot here (`GB=8` for more). Blender 5.3.1 (`/snap/bin/blender`), Python = `../claude_shared/gltf_venv/bin/python`.
Extensions path and TMPDIR (`work/tmp`) are set by `steps.sh`; logs in `work/logs/`. Start long ones in the background.

1. All meshes, about 10 min: `bash S/any.sh bash S/steps.sh body.py suit.py "cloth.py shirt | cloth.py vest | cloth.py trousers" "head.py | parts.py | trim.py" hair.py high.py low.py rig_mesh.py`
   (hair needs trim; after a change of only the fist: body, head, hair, high, low, rig_mesh). high 5 s, low 1 min, rig_mesh 5 s.
2. Game mesh, rig, clips (3 to 8 min), strips, all gates, plain GLB with `check_glb`, `see_through`, `look_check`, `gait_gate`, report pictures, 8 to 14 min:
   `bash S/any.sh env W=200 bash S/round_a.sh > P/work/tmp/round.out 2>&1`. Without low and rig: `env W=200 NOLOW=1`.
3. Pictures only: `S/steps.sh "$(bash S/look_hair.sh low)"`, `look_body.sh low|high`; close-ups with back faces in magenta: `holes_pic.py out.png clip:frame:az,el:zoom,x,y,z ...`; strips: `strip.py`.

4. Face sheet for the lead: `bash S/face_sheet.sh` -> `review/face_sheet.png` (server only while the driver here is broken).
5. After a change of the right hand: rig_mesh.py, `../claude_shared/gltf_venv/bin/python S/grip_fit.py`, rig_mesh.py again, then the clips.

Blender on this PC: only with `--gpu-backend opengl` (`scripts/shim/blender`, `tv.sh`); Vulkan fails. It also crashes when the card's 8 GB are full (many games of other agents): wait until `nvidia-smi` shows 1.5 GB free.

## The lead's second review (23:26), point by point

1. Eyes: "Set both to look straight ahead, iris centred in the opening, the upper lid covering its top. [...] build them as loops [...] at least 10-12 points round each eye). Keep the stern brow." **Done**: iris 14.0 mm from the inner and 13.7 mm from the outer corner, lid 2.3 mm over it, 19 points round each eye, lid thickness runs out to the corners.
2. Mouth: "One smooth line with two peaks, both lips on it, corners closed." **Done**; a pocket under both corners, dark in real light, was found in `look_plain.png` and closed.
3. Nostrils: "Close them with dark inner faces or make them shallow dents." **Done**: dark shallow dents; the edge of the wing stood 2.4 mm too high and showed a lit shard, lowered.
4. Budget: "take the 150-300 triangles from places nobody sees [...] stay under 12,000 without the dagger." **Done**: 11,961.
5. (Undone by the user on 2026-12-23, see Open.) Blade from the front: "Roll the weapon about its own long axis in the stand by about 40-60 degrees through the forearm twist (wrist straight) [...] In the attack the edge must still lead at the blow". **Done**: 42 degrees (`SHOW`), wrist 7 degrees; .6 of the flat faces the front; at the blow the edge is 0 to 4 degrees off.
6. Grip: "Move the dagger into the palm or close the joints until the pads touch, thumb over the first two fingers, skin at most 1.5 mm into the grip." **Done**: 1.5 mm at most in all clips; the dagger moved in the binding only, the shared file is untouched.

For the paint (his words): "trousers are matte wool with gathers above the boots and a real pocket flap; boots laced at the back with a metal-edged knee band and the wide, pointed belt plate from the sprite; without them he looks like smooth plastic beside the sprite."

## The lead's first STOP A review, point by point (his words shortened only where marked [...])

1. "slim him. The sprite is a lean elf: narrow chest and waist, slim neck, long legs; ours is a bodybuilder. Bring chest, shoulders, neck and thighs to the sprite, and make the trousers straighter: they balloon at the thigh now." **Done**; legs 9 % slimmer at the thigh, nothing at the knee.
2. "You rebuild the dagger, for both dark elves [...] never overwrite the installed file. [...] about 300 triangles, own small texture. Write its path and grip frame into your README". **Done.**
3. "Tones: each follows the own sprite. His skin is a deep red-brown and his hair a cool silver grey; hers is a little lighter and warmer. They should look like one people, not like one paint pot." **Done.**
4. "Face [...] strong brow with a frown, deep-set eyes, high cheekbones with hollows below, narrow straight nose, defined lips, a firm jaw. Put these planes into the game mesh." **Done**; the two frown furrows live only in the detailed mesh (thinned, they became dents).
5. "Hair [...] Close the groove, give it 6-8 broad strands swept back from the forehead, let the sides fall behind the ears onto the collar, and end it in clean points at shoulder height. It must lie ON the collar and vest, not cut into them, in all clips." **Done**: no crossing in Standing, Walking, Running, Attack, Hit, Fidget; Death 1 frame (13), 3 triangles, while he falls.
6. "Sleeves. The sprite's are full and gathered into the cuff with long folds; ours are smooth tubes. Put the main folds into the outline at the cuff and the rest into the detailed mesh." **Done.**
7. "Skirt of the vest: the thighs cut it in five clips. Fix it with weights or a little more room, and give it the loose folds of the sprite." **Done** (no finding in any clip); in the run the front panel rides up on the raised thigh.
8. "Fingertips are cut off square, round them. Dagger hand: thumb closed over the fingers." **Done.**
9. "Raise the dagger forearm a little and turn the blade up and forward; then re-run the start and end match of all one-shots." **Done**, blade start = end in all one-shots.

"Limit stays 12,000 triangles without the dagger." 11,961. He wants "again: turnaround beside the native views at the same size, head from four sides, both hands, the dagger, attack strip, and see_through.py, gait_gate.py and look_check.py on an untextured GLB. **Wait for my answer before the UVs.**"

## Astra points sent by the lead

- "The two locks at the nape look like blades: soften them, more than one end each." **Done**: every strand ends in two blunt tongues.
- "Keep the catch of the dagger toss exactly; check the release and catch frames with the new dagger." **Done**: release frame 19/20, catch 38/39, motion unchanged, `review/st_toss.png`.
- "Later, in the paint: the white lapels must not take the vest's dye." **Done** (region mask on the vest only).
- "After every export opus_wave/check_glb.py; use opus_wave/see_through.py instead of your copy." **Done**, in `round_a.sh`: no FAIL; 57 holes of 4,054,640 rays, crevices, none at the eyes.
- Tips: 1 lids and lips: done. 2 hair: done. 3 folds: done. 4 grip against skin: 1.5 mm. 5 long edges: shirt 3.8, crotch 3.0, neck skin 2.9 (accepted). 6 silhouette: `review/st_silhouette.png`. 7 free triangles: 39. 8 blow time ratio .667 / .625 = 1.07. 13, 14 done. 15 to 21: later stages, open.

## Next steps

1. Nothing open from the lead. On the user's verdict: paint in `tune.json`, then `build.sh compose`, `lods.sh`, `candidate.sh`, `final_gates.sh`, `install.sh` (its backup check must say "damaged: []"; the live rows then differ from the backup, that is right).
2. A full model cook of another session can bring the old model back: `../opus_wave/cooked_check.py`; if he is STALE, run `tools/install_model.py export/mm8_m424.glb --world mm8` again.
3. The dagger lies twice in the install, byte for byte the same: `mm8_m424_dagger_opus.glb` (his) and `mm8_m428_dagger_opus.glb` (hers). The lead may merge them.
4. The regression case (README) is the lead's.

## Traps

- Lapel lift in `low.py` keeps the vest from cutting through at the shoulder, but at the nape it pushed the hair up: it now fades out behind y = -.005 to .030.
- Hair in Attack: do not go back to `hang()` and `lie()` there; `hair_fit.py` needs its strong ties (README, Lessons).
- `strip.py zoom=` does not clip between rows: a zoom smaller than the figure lets the rows overlap.
- `hand_gate.py` prints "depth 0 mm" for hair: count its crossing triangles, and look. Hand against grip is only in `extra_gate.py`; its "open frames" in Fidget also count the closed hand before the toss.
- `holes_pic.py` shows eyeball rims and the inside of the open collar in magenta: harmless. RIG prints 12,247 because it counts the dagger.
- `lie()` lands elsewhere after any small change of the mesh (3 to 17 crossing triangles in the death), so the accepted hair of the death is kept in `S/death_hair.npz`.
- `work/tmp/pf*.py`, `pg*.py`, `apply_*.py`, `op.py` are applied patches too.
- Do not read a finger radius from the bones (skin was 11 mm in the grip); do not thin the frown; do not map lining weights by index.
- `chain.sh`, `runner.sh`, `q.sh`, `par.sh` are old; `work/tmp/p*.py` are applied patches, never run them again.

## Dagger for both dark elves

Finished and textured: 286 / 154 / 50 / 50 triangles, variants `m424_a/b/c`, `check_glb.py` no FAIL, picture `review/st2_dagger.png`. Frame and sizes in README. Tip at y .375 (installed: .325).
Installed for him; the woman's agent installed the same bytes as `mm8_m428_dagger_opus.glb`. The blade looks dark slate in the open morning light (accepted).

## Binding (live, for the three `Dark Elf Pesant Male A/B/C` rows, `assets_dev/worlds/mm8/models/actors.yml` about 1059 to 1140)

`scale: 110.9`, `yaw_offset` as now, `run: Running`, `stride_length: 1.5160`, `run_stride_length: 2.6896`, `upper_body_root: B_Spine`, look nodes `[B_Neck, B_Head]` 45/25; clips standing Standing, walking **Walking** (was Walk2), attack_melee and attack_ranged **Attack** (was Walking), hit Hit, dying Death, dead Dead, fidget Fidget; attachment the new dagger on `Dagger`.
Blow to bind: .667 s. With scale 110.9 the gait gate gives wander x .96, chase x .78. Regression case: see README.
Meshy: 0 credits used. Codex: 5 body and 5 head masters, 9 x 4 paint views in `references_repaint/`.

## Pictures (all in `review/`)

Installed: `installed_old_new.png`. STOP B: `B_turnaround.png`, `B_faces.png`, `B_hands.png`, `B_attack.png`, `B_toss.png`, `B_weak.png`, `B_ingame_*.png` (new above installed in close, near, mid). STOP A: `face_sheet.png`, `stopA2_native.png`, `st_*.png`, `traj_attack.png`, `look_plain.png`.
