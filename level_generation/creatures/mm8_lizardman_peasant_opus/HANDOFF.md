# Handoff: MM8 lizardman villager (`mm8_lizardman_peasant`), INSTALLED 2026-12-23

`P` = `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus`. Contract: `../opus_wave/BRIEF.md`, then `../opus_wave/ASTRA_TIPS.md` (wins over the
brief). Prompt: `../astra_prompts/mm8/D01_mm8_lizardman_peasant.md`. Ids 1, 2, 3 = tiers A, B, C = skins `m400_a/b/c`. Who he is and what the user decided earlier: `README.md`.

## State

- REDUCED 2026-12-23 after the lead's word (model only, `actors.yml` untouched, `cooked_check.py` ok). The installed file is `work/reduce/final/mm8_lizardman_peasant.glb` (sha256 `2bafeaef...`), NOT the export: after a rebuild run
  `scripts/reduce/final_liz.sh` and install its output. Way back: `../opus_wave/shared.sh python3 tools/install_model.py P/work/reduce/before/source/mm8_lizardman_peasant.glb --world mm8`. Details: README, "Reduction".
- Installed 2026-12-23 after the lead's word (STOP B approved with three fixes on LOD2 and LOD3, all done). The user then found that his head bobs too much in the walk: repaired and installed the same day ("Head movement").
- `export/mm8_lizardman_peasant.glb` (sha256 `14ec04d0...7ee2`; first install `233d181a...0506`) was, until the reduction above, `assets_source/worlds/mm8/models/mm8_lizardman_peasant.glb`; cooked by `tools/install_model.py`; three rows in
  `assets_dev/worlds/mm8/models/actors.yml` (no other actors.yml names the model).
- Validation: 1382 descriptors on 420 models, 0 refused. Pictures from the installed files, HUD off: `review/installed_old_new.png`, `review/installed_dead_turned.png`; far LODs `review/c_ingame_far.png`.
- Backup of the old model: `work/before_install/` (source GLB, cooked GLB, 12 textures, own rows, the whole actors.yml, `SHA256SUMS`). Way back: install the old source GLB with
  `tools/install_model.py`, then put the three old rows back through `opus_wave/shared.sh`; never the whole old actors.yml, others edit it too.
- Far LODs: belt, trim, rings, claws and fringe feathers are built from rings of the LOD0 vertices (`structured()` in `build_far.py`), each closed; the skin next to claws is protected
  (`GUARD`; toes .3 at LOD3). LOD0, LOD1, clips and images are byte for byte those of the STOP B export (`work/before_farfix/`, `work/tmp/samelod.py`).

## Head movement in Walk, Run and Sprint (user, 2026-12-23): INSTALLED 2026-12-23 after the lead's word (model only)

- Only the keys of the three gaits changed (`patch_gaits.py`); meshes, LODs, images and the other six clips are byte for byte those of the first install. `actors.yml` untouched, strides kept.
  `cooked_check.py`: 3402 ok, 0 stale. Way back: `work/before_bob/installed/assets_source/mm8_lizardman_peasant.glb` through `tools/install_model.py`; its clips are in `work/before_bob/`.
- `bob.py`, first install -> now: Walk up 5.4 -> 3.0, side 6.8 -> 3.6, rises 4 -> 2; Run tilt 9 -> 1 degrees, rises 4 -> 2; Sprint up 6.9 -> 4.7, side 14.4 -> 2.7. Pictures: `review/bob_*.png`.
- Left: Walk side 3.6 (aim 3.5, limit 4.5); measured strides Walk 2 % under, Run 3 to 5 % over the bound ones; knee on the skirt in frame 1 of Run (0 mm) and Sprint (4 triangle pairs,
  not visible in `review/bob_sprint_knee.png`); calves touch in Run frame 17 (2 mm).
- Causes: Walk: the pelvis jerked, from the source clip and from a floor correction that shoved the whole body with the lowest foot. Sprint: the upper trunk leaned 38 degrees from side to side
  and the neck did not answer. Run: `neck_up` turned head and neck about the chest's side axis, and the chest turns 50 degrees.
- `scripts/calm.py` (called by `clips.py` in the gait loop, numbers in `CALM`): pelvis from its first harmonics, trunk lean, neck and head by gains, soles on one height curve, legs solved again. The
  Sprint used to brush the floor two frames before each landing; now each foot comes down once. `finish()` solves the loop without its doubled last frame: all three close exactly.
- `scripts/gaits.py` (6 min; `ONLY=Sprint` keeps the other two) solves only the gaits; `work/bob/all.sh` does everything after it; `bob_cand.py`, `bobcurve.py`, `bobfilm.py` measure and film.
- `work/clips.npz`, `work/mesh_clips.npz` and the gaits in `work/before_chest/clips.npz` (which `post_clips.py` reads) are the new ones; the old ones are in `work/before_bob/`.
  `gaits.py` takes the six other clips from `work/before_bob/`, where they are the same.
- Checked: the old `clips.py` still gives the installed gaits exactly; Attack, Death and Dead differ from its output only because `post_clips.py` changes them afterwards.

## Bend check of the clothes (2026-12-23, asked by the lead after the install): clean, nothing rebuilt or reinstalled

- `review/lod_bend_check.png`: Sprint, Attack and Death frozen at seven moments, forced LOD0-3, front, side and back, HUD off, plus LOD2 and LOD3 at the size where the game starts to use them.
  No tears. Left: a few dark specks of 2-3 cm beside the armhole and dark folds in the skirt at LOD3 (Sprint 0.35 s), a speck on the chest at LOD2, a short dash on the back of the skirt at LOD1.
- `scripts/froz.py` films frozen moments (each becomes a clip of a test copy, mounted, not installed). `scripts/bend.py` compares the coarse meshes with LOD0 in motion: marks standing / worst
  clip LOD1 .035 / .070 %, LOD2 .739 / .768 %, LOD3 1.72 / 1.99 %. The high base value of LOD2 and LOD3 is there in the stand too, where nothing is seen: mostly wrong part labels, not checked one by one.

## Changed since the pause

- Attack: blow moved from 0.35 to 0.80 s (the native action is 0.875 s, see `README.md`), strike speed kept; the fins fold away from the striking arm.
- Death: legs no longer cut the skirt, upper arms no longer twisted thin, apron lies on the body. Hidden chest skin under the tunic pulled in (175 points, at most 34 mm).
- Head texture: four painted fang ends on the lower lip and pale scratches on jaw and throat removed.
- LODs: unseen inner faces left out, skirt lining reduced apart, UVs chosen by colour: no dark patches on belt, rings and skirt any more.
- Order when something changes: `slim_back.py`, `slim_chest.py`, `vis.py`, `clips.py`, `post_clips.py`, then `all_checks.sh` (final.sh, game pictures, see-through, both gates, film strips).
  `clips.py` writes to `work/clips.npz`; `post_clips.py` reads the solved clips from `work/before_chest/clips.npz`: copy them there after a new solve.
- Backups: `work/before_chest/`, `work/before_patch/`.

## Files

| What | Source of truth | Frozen |
|---|---|---|
| Shape | `work/high.blend`, `work/low.blend` | yes |
| Game mesh, weights, UVs | `work/rig.npz`, `work/geo_Head.npz`, `work/geo_Body.npz` (11,711 triangles, 56 joints, 4 influences) | UVs, topology and weights |
| Copy at the UV freeze | `work/frozen/` (the hidden seat not yet pulled in; `slim_back.py` makes the current files from it) | do not touch |
| Clips | `work/clips.npz`, `work/mesh_clips.npz`, made by `scripts/clips.py`, `hunch.json`, `hunch_fins.json`, then `scripts/post_clips.py` (Attack clock and fins, Death) | no |
| Paint | ten sheets by Codex `references_repaint/`, projections `work/repaint/proj_*.npz`, maps `work/maps/`, grading `scripts/tune.json` | |
| LODs | `scripts/build_far.py` (budgets), `build_lods_own.py`, `uv_safe.py` (UVs) -> `work/lod/far.glb` (11,711 / 6,427 / 3,482 / 1,993) | |
| Binding | `scripts/bind.py` -> `work/cand/actors_new.yml` | |

## How to run (each script sets TMPDIR to `P/work/tmp`; never use /tmp)

1. `bash P/scripts/final.sh` (2 min): GLB with LODs, `check_glb.py`, clip comparison, cooked candidate. Uses the existing maps; repaint first only with `look.sh` (compose, tier textures, shots; 10 min).
2. `bash P/scripts/games.sh` (3 min): game pictures into `review/ingame/c2*` (near, look, flight, LOD0-3 forced). `ingame_old.py` is the same with the installed model.
3. `bash P/scripts/holes_all.sh` (8 min): `see_through.py` on every LOD, logs `work/logs/holes/`.
4. `bash P/scripts/gait.sh P/export/mm8_lizardman_peasant.glb` (gait gate). `bash P/scripts/strips.sh Standing Attack Hit Walk Run Sprint Fidget Death` (4 min: film strips and motion gate).
5. `bash P/scripts/bl.sh 6 lodshot.py <glb> <out.png> 900` (LODs side by side, back faces culled). `tshot.py` (close-ups, all tiers; tier `weak` = weak-texel map), `weak_map.py`,
   `skirt_back_test.py` (skin through the skirt), `sheet.py` (picture sheets).
6. Only if clips change: `P/../claude_shared/gltf_venv/bin/python P/scripts/clips.py` (5 min, longer than the 3 min foreground limit: run it in the background), then `clay_glb.py`.

Environment: Blender `/snap/bin/blender` 5.2 headless; `bl.sh <GB> <script> args` tries the second machine (`opus_wave/on_server.sh`), then `opus_wave/heavy3.sh`. Python:
`claude_shared/gltf_venv/bin/python`; the LOD builder needs `lod_repair_claude/venv/bin/python`. Never edit a shell script while it runs. No C++ builds.

## The lead's points (his messages are saved nowhere else; quoted)

STOP A review:
- "Feather tips 22 mm under the floor at rest are fine. The skirt hem may dip for the few frames of the fall, but at rest hem and apron lie on the floor, not in it, and the leg does not
  cut the skirt." DONE at rest (lowest point -17 mm, feather tips). DONE in the fall.
- GOBLIN claw rake accepted; keeping the installed gaits is right. DONE.
- Paint: "wet, living scales with small and large plates, paler belly and throat, darker back, worn weave on tunic and scarf, real feathers with a quill, scratched brass rings. The user's
  word for the old one was rough: keep it crisp, no noise. All tiers from the native palettes (green, violet and so on), skin colour as in each sprite." DONE, looked at in all tiers.
- STOP B must show: "in-game shots of all tiers beside the installed model, head close up, hand close up, Attack strip and Run strip from the final GLB, see_through.py on every LOD,
  gait_gate.py." DONE on the new export.

Colour masks: use `region_variants.write_mask()`, refill gutters at final size, reopen, print coverage per channel, skin not in the mask, garment and trim separate, three tiers different in
the GLB. DONE (body: garment .245, trim .069, both .001; head 0). "Look at the leg fringe at a distance in the game before you freeze anything final" DONE for the near and mid shots.

Astra reviews, message of 2026-12-22:
1. "The amber eyes are tiny and dark: brighten them, they must be found at game distance." DONE.
2. "Separate the pale feathers clearly from the checked apron in brightness." DONE.
3. "The sprite is hunched with the neck pushed forward, yours stands upright: compare once more side by side and lower the neck in the stand if it is so." DONE (`hunch.json`).
4. "Running: fin against the scarf; Death: the skirt." Running DONE (Walk, Run, Sprint: no fin contact). Death DONE.
5. "After every export opus_wave/check_glb.py; use opus_wave/see_through.py instead of your copy." DONE.

`ASTRA_TIPS.md`: all points done; 8: blow 0.80 s against 0.875 s native = 0.91.

## Last numbers (first install; the three gaits: "Head movement"; motion gate from the 00:45 export, same clips and LOD0)

- `check_glb.py` no FAIL (LOOK: one loose fragment of 1-3 triangles on LOD0). Clip error at most 0.002 mm.
- Motion gate (`work/logs/gate_all_final.txt`): Attack left fin on the scarf 4 frames, right fin 2, no hand in a fin. Run: calves touch in frame 17 (4 mm). Sprint: skirt touched in frame 1 (0 mm).
  Death: left fin 4 frames, armband on the fin 1 frame, no leg in the skirt; lowest point -17 mm (frame 24). Standing: fin edge rests on the scarf in 56 and 85 of 121 frames; Hit 3 and 1, Fidget 3.
  "30 mm" in the gate is its search limit, not a depth.
- Gait gate PASSED (`work/logs/gait_final_glb2.txt`). Blow 0.80 s, claws fastest at 0.783 s, 6.8 m/s.
- See-through, holes of rays: LOD0 436 of 4,070,003; LOD1 1,014 of 4,066,240; LOD2 2,435 of 4,053,633 (.060 %); LOD3 2,920 of 3,944,656 (.074 %).
- Weak texels (weight under .35): body skin 6.7 %, head 20.4 %, tunic 29.6 %, skirt 45.0 % (mostly its inside), scarf 38.4 %, rings 17.0 %, apron 5.0 %.

## Next steps

None until the user has looked at him again (head movement). The regression case in `README.md` still has to be changed by whoever owns the C++ file.

## Traps

- Under heavy load the game tour stops with "Menu tour text entry requires active SDL text input": start one game at a time and repeat.
- Corpses are not tilted to the ground: on a slope a leg of the corpse sinks into it (`review/installed_dead_turned.png` shows the same corpses turned). Not a fault of the clip: at rest
  its lowest point is 17 mm under the floor.
- Villagers flee: `--fight` shows Run from behind, and even hostile immobile ones never struck. `ingame.py --strike` therefore plays the clip with `evt.PlayActorClip`; a real blow with
  its damage has never been seen in the game. The console strips double quotes: use `[[Attack]]` in Lua.
- Since 2026-12-23 00:47 Blender on this PC crashes when it draws through Vulkan (`vkCreateDevice` fails): `GPU=opengl bash bl.sh ...` works. Cycles (`tshot.py`) is not affected.
- The game binary refused another session's new `full_shot_level` in the MM9 `modifiers.yml`; `work/cand/cooked` and `work/cand_old` mount the file from git HEAD. Remove both copies once the binary knows it.
- `uv_safe.py` takes a coarse triangle's material from its corners, not its middle (the middle of a coarse belt is nearer to the tunic). The shared builder painted white patches on the skin.
- `ONLY=` in `clips.py` writes a `clips.npz` without the gaits: for tests only. Do not run gate or strips while `clips.py` writes.
- MM9 LIZARDORC clips and a wide stance were rejected by the user; LIZARDWARRIOR's blows look light on him; its gaits leave his flat feet dangling.
- Never run `full.sh`, `chain.sh`, `rig.py`, `geo.py` or `uvbake.sh`: they overwrite the frozen mesh or UVs. Restore: `work/frozen/`, then `slim_back.py`.
- `scripts/see_through.py` and `holes.py` are old copies; report only `opus_wave/see_through.py`.

## Binding, credits, pictures

- Block for A, B, C: `work/cand/actors_new.yml` (rows with `mm8_lizardman_peasant.glb`): strides 1.516 / 2.888 / 4.40, `upper_body_root: B_Spine`, look `[B_Neck, B_Head]`, attacks `Attack` with
  impact 0.80, dead `Dead`. Scale and yaw unchanged. Meshy credits: 0. Codex: all ten paint sets are there, none missing.
- Current: `review/p2_tiers.png`, `b_faces.png`, `b_hands.png`, `b_lods.png`, `p2_weak.png`, `s3_attack_path.png`, `g_attack.png`, `g_blow.png`, `g_run.png`, `g_death.png`, `g_dead.png`, `g_hand_L/R.png`,
  `b_ingame_old_new.png`, `b_ingame_m406.png`, `b_ingame_lods.png`, `b_ingame_look.png`, `b_ingame_strike.png`, `b_ingame_death.png`; `s3_*` strips are older than the clips.
