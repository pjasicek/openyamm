# mm6_mfp_opus: MM6 Cutpurse / Bounty Hunter / Assassin (ids 601-603, PeasantF3 A/B/C)

Fresh hand-made rebuild of the woman in the sari (Opus wave, lead D). Contract: `../opus_wave/BRIEF.md`; task: `../opus_wave/lead_messages/mm6_mfp.md`. State: see `HANDOFF.md`.

- Route: MPFB body cage -> numpy pipeline (scripts descended from `../mm7_m294_opus/scripts`), own blouse, sari, braid, jewellery, sandals and knife. Meshy 0 of 60 credits, Codex: 28 repainted views (7 sets).
- Runner: `./py <script.py> [args]` (numpy venv, TMPDIR in `work/tmp`). Blender only through `../opus_wave/on_server.sh`.
- Ranking of references: raw bitmaps (`../mm6_mfp/native/`) > lead's task > HD masters (`references_hd/`, `references_head/`).
- Frame: metres, z up, she looks towards -Y, +X is her left. Sprite height 1.648 m (177.1 units / 107.4957).
- Sprite measures (z in m): chin 1.42, neckline front 1.31, blouse edge 1.14, waistband .94-1.00, hem .31, corner .24 at x = +.06, ankle rings .115-.196, bangles .84-.92, fingertips .70, braid end .90; skirt width .32 all the way, feet at x = +-.10.

## Build

1. `bash scripts/build.sh`: shape, head, skin, blouse, sari, hair, jewel, knife --place, low, rig_mesh (50 s). `bash scripts/build.sh "low rig_mesh"` runs single steps. `shape.py` narrows the shoulders and rounds the bust; it always starts from the untouched `work/body_src.npz`.
2. `./py clips.py [names]`: the body motion (`clips_set.py`, `clip_attack.py`, `clip_death.py`) -> `work/clips_body.npz`. `grip.py` holds the solved fist round the knife (`scripts/grip.json`); solve again only when hand or knife change. `clip_attack_end.py` (run from `clip_attack.py`) solves the knife arm anew from frame 21 on; its numbers come from `end_search.py` (4 minutes). `./py steps.py [file] [clip] [from] [to]`: degrees every arm joint turns per frame; `./py blade_cloth.py`: where the drawn blade cuts cloth.
3. `bash ../opus_wave/heavy3.sh 8 bash <abs>/scripts/clothall.sh [names]`: skirt, braid, earrings (`cloth.py`) -> `work/clips.npz`.
   Since 25 December 2026 the simulation gives only the earrings. Skirt and braid are solved over all frames of a clip at once, so nothing whips or starts by itself:
   - `T=4 ./py drape.py Standing`, then `./py drape.py <clip>` for the others (15 to 90 s each, they may run side by side) -> `work/drape_<clip>.npz`. The cloth follows hips, thighs and shins with a small lag, keeps its size, lies over the inner layer and outside the drawn legs; every change of speed costs. Death follows the older simulation (`work/death_cloth.npz`), smoothed. Settings: environment `DR_*`, `DR_TAG=x` writes a trial beside the result. It needs torch: `pip install --target work/tmp/pylib torch` (CPU, 1 GB, not kept).
   - `./py merge_drape.py [out.npz] [clips]` puts them on the bones of `work/clips.npz`, then `./py plait.py [out.npz] [clips]` solves the braid on the finished body and skirt. Death first needs `./py old_braid.py` (its braid starts from the simulated one in `work/keep_attackend/`). Do not run `untwist.py` after them.
   - Checks: `./py wrap_check.py [file] [clips]` (layers, legs, speed, turning back), `./py cloth_motion.py <abs glb> <clip>`, `./py arm_spin.py`, `./py energy.py` (copies of the lead's tools), `./py gates.py`.
4. `./py gates.py [names]`, `bash scripts/check_all.sh` (clay GLB, both gait gates, `check_glb.py`, `see_through.py`, stretch), `./py boards.py [boards]` -> `review/stopA2/` (`OUT=` for another folder).

5. `./py untwist.py`: last step of Death (spin of the skirt bones smoothed over time; keeps `work/clips_before_untwist.npz`, which must go after a new cloth run, else the old clips come back). `bash scripts/redo_cloth.sh <clips>` does steps 3 to 5 in the right order and leaves Death alone unless it is named (a second untwist would smooth it twice). `./py blow.py`, `./py feet.py`: the blow and the drag of knees and shoes in numbers.
6. UVs, normals, AO, paint views: `work/frozen/`, made once by `scripts/freeze_uv.sh`. Never again.
7. `scripts/codex_all.sh <sets>` (brief in `references_repaint/CODEX_BRIEF.md`) -> `references_repaint/`. Sets: face hair braid blouse skin arml armr. The sari has no painted view: `weave.py` lays the pattern by the cloth's own coordinates.
8. `./py tuck_top.py apply .010 .020 .014 quiet` -> `work/shape_fix.npz` (positions only, read by `export.py`): skirt top under the waistband, sash edge over the hip. Then `./py sash_poke.py fix`: belly in under the sash (at most 10 mm), sash out (at most 6 mm), always from `work/shape_fix_before_belly.npz`; delete that file after a new run of `tuck_top.py`. Without `fix` it only counts.
9. `bash scripts/paint.sh [project|compose|export]` (settings `scripts/paint.json`) -> `work/lod0.glb`; `./py knife_export.py` -> `export/mm6_mfp_knife_opus.glb`; `heavy3.sh 8 ... lods.py [levels]` (or `scripts/lods.sh [levels]`) -> `export/mm6_mfp_opus.glb`. `scripts/lodshots.sh`: the far levels close up; look at the time of the picture, the server can be busy for minutes.
10. `scripts/check_final.sh` (gates on the export), `scripts/candidate.sh` (cooks to `work/cand/cooked`), `scripts/private_game.sh`, `scripts/game_b.sh <run> <names>`, `scripts/sheets_b.sh <run>` -> `review/stopB/`; `scripts/tv.sh` for Blender pictures. All in one: `scripts/final_run.sh <run>`, then `scripts/sheets_c.sh <run>` and `scripts/shots_c.sh` -> `review/stopC/`.

Donors: keys only, resolved in the git-ignored `work/donor_clips.json`. Stand, hit, fidget: a gowned woman; walk and slash: two armed women; run and first half of the death: two peasant women. The second half of the death (topple onto her left side) and the knife's path are solved here.

## Decisions

- The knife is its own GLB on the node `Knife` (child of `B_Spine`), at the waist and in the fist, constant scale; eight keys a frame while held, so it does not swim in the fist.
- The skirt is a 12 x 5 sheet simulated against leg capsules (chains `B_SkirtA1..L4`), then the drawn cloth is pushed out of the drawn legs. The free edge at the front may slide only so far (`HOLD`), so the wrap stays closed in stand, hit and attack and opens to the knee in the runs.
- The braid's second link hangs from `B_Neck` in the exported file, so a turned head takes the braid along only half way.
- Hit and Fidget: one jolt back with low hands; left hand on the hip while she looks to her right.
- Death: feet flat until the knees give way, down on her knees with the donor, then the left knee stays on the floor and she topples onto her left side; no frame without a shoe or a knee on the floor. While she topples the left shin rolls on the spot (`rolled()` in `clip_death.py`: the whole body is turned and shifted so that left knee and shoe keep the points they touch); the right shoe is lifted over instead of dragged.
- Knees follow the foot's direction seen from above (gaits: 2 degrees outwards; planted feet: the angle of Standing).
- Blouse: hem and coins stay on the ribs, the part under the sash moves with the sash.
- Blow: the turn comes from trunk and shoulder; at the hit the blade is 16 degrees off the line to the victim, the wrist bent 29.
- Sari colours: orange gold, and shadows that turn red-brown (`shaded()` in `weave.py`); a grey shadow turned the gold olive in the game.
- Face views are joined in two bands (`project.py`): tone over 3 cm, detail sharply; no line down the cheek.
- Levels: a coin is only its front (6 triangles), none on LOD3; the lining and the end face of the wrap are lit like the cloth on LOD3 (no dark slit); the sash stands 2 mm (LOD2) and 8 mm (LOD3) further out.
- **Lighter levels and second clip names (approved and INSTALLED 25 Dec 2026).** Body 11,967 / 3,699 / 1,599 / 800, shadows 1,200 / 1,000 / 600 / 350, knife 263 / 137 / 72 / 35. A rebuild keeps them only with these three steps, in this order, after step 9 of the route has made `work/lod0.glb` and the knife (absolute paths for the knife and the names):
  1. `bash scripts/reduce/try.sh final "$(cat scripts/reduce/final.json)"` -> `work/reduce/final.glb`. Triangle lists that already lie in `work/reduce/final/` are used again; delete that folder if the mesh of LOD0 has changed. **`scripts/lods.sh` and `scripts/final_run.sh` do not read `final.json`: they build the old, heavier levels into `export/`.**
  2. `./py knife_lods.py <knife with LOD0 only> <out>`: `knife_export.py` writes LOD0 alone, this adds LOD1 to LOD3 (the installed one was made from `work/before_reduce/mm6_mfp_knife_opus.glb`).
  3. Last, on the body: `python3 ../claude_shared/add_clip_alias.py <in.glb> <mid.glb> Walk2 Walking`, then the same on `<mid.glb>` with `Jog Running`. Mods call the walk and the run by these old names; they share the data of Walk2 and Jog. Run on `work/reduce/mm6_mfp.glb` (levels without the second names) this gives the installed file byte for byte.
  Every corner stays a vertex of LOD0 with its weights, so the skirt moves as on LOD0. `final.json`: weights per part; `RINGIN` drops the side of the bangles and anklets that lies on the skin; `tube` makes the plait of LOD2 and LOD3 one closed tube with the rings in its texture (the loose lumps fell apart and LOD2 was golden); the under layer of the wrap goes 1.5 mm inwards on LOD2 (`under()`), or it crosses the outer one.
  Tests in `scripts/reduce/`: `layers.py` (wrap and legs, every frame), `holes.py` (every frame), `film.py` + `cmp.py` (needs `private_game.sh` first), `gates.sh`, `same.py`. LOD0 stays: `seen.py` finds 241 triangles no camera sees, `near.py` reaches 11,713 (2 %).
- Far levels: sari pattern drawn 10 % (LOD2) and 28 % (LOD3) to its mean colour so that it does not shimmer (more turned it olive); the necklace is one even colour on LOD3.
- Game light is brighter than Blender's: the green of the blouse, the pommel and the steel are set darker than the bitmaps for that reason.

## Installed
**INSTALLED 25 Dec 2026** by the lead with the user's permission: both models and the three rows. `ready/` (git-ignored), `export/` (`mm6_mfp_opus.glb`, `mm6_mfp_knife_opus.glb`) and `assets_source` hold the same bytes. Way back: `work/before_install/` (`source_mm6_mfp.glb`, `runtime_mm6_mfp.glb`, `actors.yml`, `sha256.txt`). The steps below are the record and serve a later renewal. All commands from the repository root; `X` stands for `level_generation/creatures/mm6_mfp_opus`.

| file in `ready/` | goes to |
|---|---|
| `mm6_mfp.glb`, sha256 `efa2ea5f863216d7eae1172b30bb9af06e0edf9170bc002839cef8d63c883d6e` | `assets_source/worlds/mm6/models/mm6_mfp.glb`, cooked into `assets_dev` by the installer |
| `mm6_mfp_knife_opus.glb`, sha256 `6bdad404892de997285643e60e01a332c960d55e56897195bbbf566a56b99ebe` | `assets_source/worlds/mm6/models/mm6_mfp_knife_opus.glb` (new name), cooked likewise |
| `actors_rows.patch` (rows PeasantF3 A, B, C) | `assets_dev/worlds/mm6/models/actors.yml` |

The patch is for reading; the script in step 4 makes the same change and stops with an error if the rows were changed meanwhile. Its result was the one tested in the game (skirt and braid tracks of all clips are newer than that run). Newer than that run: frames 21 to 38 of Attack (putting the knife away), the levels LOD1 to LOD3 and all shadow meshes (filmed in the game in frozen poses only) and the second clip names. Length, frame count and contact time of Attack are unchanged, so the rows and the patch are too.

1. Back up into `X/work/before_install/`: `assets_source/worlds/mm6/models/mm6_mfp.glb`, `assets_dev/worlds/mm6/models/mm6_mfp.glb`, `assets_dev/worlds/mm6/models/actors.yml`.
2. `sha256sum X/ready/mm6_mfp.glb X/ready/mm6_mfp_knife_opus.glb`
3. The knife first, because the new rows name it, then the body:
   - `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_mfp_knife_opus.glb --world mm6`
   - `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_mfp.glb --world mm6`
4. Right after it the rows (`assets_dev` files are hard-linked: a new file and a rename, never in place; shared files through `../opus_wave/shared.sh`):
   - `python3 -B X/scripts/bind.py assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (prints `bound 3`)
   - `diff -u assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (only the three rows, as in `actors_rows.patch`)
   - `install -m 0644 X/work/tmp/actors_new.yml assets_dev/worlds/mm6/models/actors.yml.new`
   - `mv assets_dev/worlds/mm6/models/actors.yml.new assets_dev/worlds/mm6/models/actors.yml`
5. Checks: `build/game/openyamm --headless-validate-actor-models --all-worlds` (0 refused), the regression case below, `python3 level_generation/creatures/opus_wave/cooked_check.py`, one look in the game at close range, attack and corpse.
6. Then the State in `../astra_prompts/README.md` and `../astra_prompts/build_ledger.py`. Android textures only when the user asks for a cook.

Rows: walking Walk2, run Jog, sprint Sprint, the other clip names as today; strides 1.1465 / 1.9247 / 2.3292 (were 1.6 / 2.05 / 2.6); look limits 45 / 20 degrees (were 60 / 35); knife under its new name on the node `Knife`; look nodes, `upper_body_root: B_Spine`, scale and yaw_offset unchanged.
Sockets: the rows name none today and need none. The model carries `Socket_Gaze`, `Socket_Palm_L` and `Socket_Palm_R` for later use.
Attack timing: impact 0.467 s for melee, ranged and cast (was 0.35), frame 14 of Attack. The line `mfpatta: {contact_frame: 3}` in `assets_dev/engine/rendering/sprite_attack_timing.yml` belongs to the sprite and stays.
Way back: put the three files of step 1 back the same way (new file and rename). `mm6_mfp_knife.glb` stays where it is, so the old rows work again at once; remove `mm6_mfp_knife_opus.glb` only after that.
`game/coop/CoopBodies.cpp` uses PeasantF3 A as one of the bodies of human women in co-op (knight and peasant; `tests/CoopNetTests.cpp`); no change needed there, but not looked at in a co-op game.

## For the lead: regression case

`mm6_peasant_f3_actor_model_tiers_share_the_native_height`: height 1.648 m x 107.4957 = 177.1 units for all three tiers. Mesh node `PeasantF3`; three variants on the body primitive, blouse colour only. Triangles LOD0 to LOD3: 11,967 / 3,699 / 1,599 / 800; shadow meshes 1,200 / 1,000 / 600 / 350. Knife 263 / 137 / 72 / 35. Not run: the case itself (`HeadlessOutdoorDiagnostics.cpp`; it reads the installed model). It needs no change: it summons 601 to 603 and wants three equal heights between 168 and 186 units. Attack 1.267 s, blow at 0.467 s, frame 14 (native contact 0.375 s).
Durations and strides: Standing 2.0, Walk2 0.733, Jog 0.533, Sprint 0.40, Attack 1.267, Hit 0.533, Fidget 2.0, Death 1.50, Dead 0.033 s (one resting pose); stride_length 1.1464, run_stride_length 1.9245, sprint_stride_length 2.3289 (measured by `claude_shared/postprocess/gait_gate.py`, which passes).
