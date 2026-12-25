# mm6_bar1_opus: MM6 Magyar, Magyar Soldier, Magyar Matron (ids 478-480)

Hand-made rebuild of the swordswoman (Opus wave, lead D). Contract: `../opus_wave/BRIEF.md`; task: `../opus_wave/lead_messages/mm6_bar1.md`. State: see `HANDOFF.md`.

- Route: MPFB body cage -> numpy pipeline; every shape is a function in `scripts/`, the detailed mesh and the game mesh come from the same functions. Meshy 0 of 60 credits.
- Frame: metres, z up, she looks towards -Y, +X is her left. The clay GLB is scaled to the installed height of 1.693 m.
- Ranking of references: raw bitmaps (`../mm6_bar1/native/`) > lead's task > HD masters (`references_hd/`, `references_head/`). The masters show golden armour and curls to the waist; the sprite's blue steel and shoulder-long hair win.
- Runner: `./py <script.py> [args]`: on the server when its load is low, else here through `../opus_wave/heavy3.sh 6`.

## Build

1. `scripts/first.sh` (body, face, head, base); only when body or face change.
2. `scripts/all.sh`: `suit.py`, `hair.py` (detailed mesh), then `full.sh low`, then `checks.sh`. About 6 minutes.
3. `scripts/full.sh [low]`: game mesh (`low.py`), skeleton and weights (`skel.py`, `rig_mesh.py`), body clips (`clips.py` with `clip_*.py`), hanging pieces (`hangall.sh`, `hang.py`), own gates (`gates.py`, `holes.py`), clay GLB and sword (`export_clay.py`) -> `work/clay.glb`, `work/mm6_bar1_sword_opus.glb`.
4. `scripts/checks.sh`: both gait gates, `check_glb.py`, `see_through.py`, `stretch.py`.
5. `scripts/boards.sh`: all pictures -> `review/stopA2/` (the first round is in `review/stopA/`). Single boards: `./py boards.py head hands`.

6. Third pass (review of STOP A2): the same functions; `scripts/boards.sh` now writes to `review/stopB/shape/`.
7. UVs, once and frozen: rig, low, suit, hair, head, clips, sword npz are copied to `work/frozen/`, then `scripts/freeze_uv.sh` (`uv.py`, `bake.py`, `clean_normal.py`, `idmap.py`, `repaint_views.py`) and `scripts/sword_uv.py`. Body 2048 (73.6 % used), Head 1024, sword 1024. `freeze_uv.sh trial` writes to `work/tmp/dry`.
8. Paint: `scripts/codex_all.sh <sets>` (the picture model paints over the renders of `views.py`, brief in `references_repaint/CODEX_BRIEF.md`), then `scripts/paint.sh` = `project.py` (views to texels), `compose.py` (grade from `paint.json`, gold, stones, red leather, eyes, one skin colour, masks, ramps from `tiers.json`), `export.py`, tiers -> `work/lod0.glb`. `sword_export.py` -> the sword. `wax.py` measures the skin.
9. `scripts/lods.sh`: LOD1 to LOD3 and four shadow meshes -> `export/mm6_bar1_opus.glb`. `lodshots.sh`: close pictures of the levels.
10. `scripts/check_final.sh`: gait gates, `check_glb.py`, `see_through.py` on the export. `scripts/private_game.sh` (private copy of the game, 9 GB, delete after use), `candidate.sh`, `game_b.sh <run> <names>`, `sheets_b.sh <run>`; `boards_b.sh`: textured pictures beside the sprites.
11. Finishing round (review of STOP B): `game_b.sh <run> near full fullturn fullturn2 face`, `boards_final.py <run> <older run>` -> `review/final/`. `same_mesh.py <a.glb> <b.glb>` shows that two exports differ only in textures and materials.

`grip.py solve` only when hand or grip change. Donors: roles only, resolved in the git-ignored `work/donor_clips.json`. Stand, walk, hit, fidget and the push of the hand come from one armed woman; the cut from a sword fighter; the runs from a running peasant woman; the first half of the death from another peasant woman. The path of the sword, the feet, the end of the death and the hanging pieces are solved here.

## Decisions

- Rings round the body (belt, strap, choker) are cleared straight out from the body axis (`radial` in `low.py`), not by nearest surface: the scale pieces are thin slabs, and the nearest surface can be their back.
- Blade 58 mm wide and scabbard 62 mm, measured on the sprite; the first version had half of that.
- In Standing the blade is rolled so that its flat side also shows from the front, at the price of a wrist bent about 25 degrees.
- The turn of the neck stays within 6-10 cm of its axis (`noneck` in `rig_mesh.py`); wider weights pushed skin through the plates when she looked up.
- Hair rests in part on the ribs (`HOLD` .55), so a turned head does not drag it through the plates. A dark lid inside the hair (12 points, `low.py`) closes the view from the nape up into the crown.
- `X.lining` parts are one-sided inner faces; the game does not draw their backs.
- The left thumb lies over the closed fingers (`THUMB_L` in `anim.py`); it stood off like a spike before.

Second pass (review of STOP A):

- Hair: a plain shell under 31 thick locks (`FRINGE`, `OUTER`, `UNDER` in `hair.py`: angle, height, width, wave). The edges of a lock sink into the shell, so there is no slit between them. Lock ends stop on the plates; a tip that crosses a plate's edge crumbles.
- Scale pieces: the round edge scales are parts of their own (`FlapF.rim`, `FlapB.rim`) and follow the piece. The inner face of a piece is the outer one turned round, 2.4 mm further in, with the same diagonals and weights: other diagonals came through as magenta spots when it bent. The chains of `hang.py` hold the shape of the seat and only straighten when bent further than at rest (a chain that wants to be straight stood off like a board). Their test points also lie on the edge scales.
- Elbows: half-way joints `B_L_Elbow` and `B_R_Elbow` (77 joints in all).
- Skin inside the cuirass is cut away only far below its rim, at the sides hardly at all: with raised arms one looked through the arm hole.
- Armpits: `pits` in `rig_mesh.py` spreads the shares evenly along the mesh. A wider area (over 9 cm) makes other clips worse.
- `gates.py`: a point more than 25 mm from the fur does not count as inside it; its tufts are open shells and gave a false 48 mm for the scabbard.

Paint and far levels:

- `idmap.py` darkens only hair and fur by the occlusion: elsewhere the picture model painted the bands under belts, rings and hair as if they were part of the surface.
- Values in `paint.json` are set in the game, not in Blender: the game's light makes skin and gold paler, so both are more saturated and darker here; skin has almost no gloss.
- The shade baked under the hanging pieces is weakened on the thighs, since the pieces move.
- `SINK` in `lods.py`: on the far levels skin under clothes and hair sinks 10 to 15 mm, else the coarse triangles come through belt and plates. `gain2`, `gain3`: hair and fur of the far levels are lighter, because coarse strips catch less light.
- On LOD2 and LOD3 the two sides of the scale pieces and shoulder plates cross by a few mm. Cycles then lets the inner side block all light from the outer one (black patches); the game does not. `lodview.py` moves the sides apart in its copies only, so hair and plates look a little more ragged there than in the export. `twins.py` counts coinciding faces. Fur of the far levels is drawn towards its bright tufts (negative gain in `lods.py`), else the dark band between them takes over.
- Boots: the pointed plate under the fur is painted inside the relief line that was there already; it belongs to the stone region, so it takes violet, leather and blue from the tiers. Both boots have their own charts, nothing is mirrored. The toes (`toe` in `paint.json`) are rough and their painted highlight is flattened.
- Sword: three base colours, one normal and one ORM map (`sword_export.py`). Blade measured on 2,774 pixels of four frames that lie at the same place in all tiers; medians A (167,142,130), B (165,196,209), C (229,201,181).

## New clips and joint weights of 2026-12-25 (exported)

- **Attack** (`clip_attack.py`): a swordsman's diagonal cut at its own speed. Weight back and sword up to .25 s, tension to .35 (chest and hand still creep back, `creep`, while the hips already go forward), front foot lunges 0.30 m and lands at .467, blow .50 s, end 1.267 s. `chain()` in `clipkit.py` samples hips, spine, chest and shoulder a little ahead of the arm, so they peak one after the other. After the hit the edge is carried along with the blade; on the way home it turns once, by about 35 degrees, never back and forth. A way home without that turn needs the point low past her front, and there the forearm would have to turn beyond its limit.
- **Cast** (`clip_cast.py`): an overhand throw of the left hand. The hand is drawn back in a wide swing past her side (with the elbow at the waist the upper arm only spins about itself; path solved for at most 14 degrees of spin a frame, `HTAB`, `ETAB`), release .50 s, half step 0.20 m, sword arm back as counterweight, end 1.20 s.
- **Hit** (`clip_small.py`): the trunk is thrown further back and to the side, the hips give way.
- `hang.py`: the scale pieces get a stronger low-pass in Attack and Cast (`CALM_`), else they swing twice after the blow; Attack also has more air drag (`DAMP_`), without it the front piece tips over with the smallest change of the pose.
- **Weights** (`plate_weights.py`): 470 vertices round breastplate, armpit and the rim of the left glove with its cord. Reads the older `work/scripts_user1/rig.npz`, writes `work/rig_try.npz`, now in `work/rig.npz` and `work/frozen/rig.npz`. Look at the corpse too when you change it: a first version tore the back plate only there.
- `carry.py <old export> <old lod0> <new lod0> <out>` puts new weights and clips into a finished export, on every level and shadow mesh, without touching meshes, UVs or textures (`lods.sh` would bake the far textures again). The files before it: `work/before_user1/`.

## Lighter levels of 2026-12-25 (approved, installed)

`ready/`, `export/` and the installed files have these levels. The files before the reduction are in `work/before_reduce/`.

| | LOD0 | LOD1 | LOD2 | LOD3 | shadows |
|---|---|---|---|---|---|
| body, old | 11,888 | 4,999 | 2,200 | 1,250 | 1,599 / 1,249 / 799 / 450 |
| body, new | 11,888 | 3,846 | 1,529 | 830 | 1,200 / 999 / 599 / 350 |
| sword, old | 650 | - | - | - | - |
| sword, new | 650 | 324 | 134 | 86 | - |

Build again (`scripts/lods.sh` alone brings the heavy levels back), all in `scripts/reduce/`:
1. `seen.py LOD2`: skin that shows in some clip; without it LOD2 has a hole in the hip in the lunge.
2. `try.sh final final.json`: `lods.py` with `LOD_SET` (number and weight per part). `final.json` is made by `mix.py`: LOD1, LOD2 from `c.json`, LOD3 from `a.json`.
3. `spots.py shells fur hip 30`, then `splice.py`: the last corrections as swaps of single pieces, every other triangle stays. LOD1: fur cuffs collapsed on their own (370). LOD2: eight front locks from the old LOD2 (needs `work/lod/LOD2.npz`). LOD3: 30 triangles of hip skin between belt and thigh. `push.json` moves two places of LOD1 without new triangles: the strap over the right instep 4 mm out, the skin under the right top of the breastplate 6 mm in. -> `work/reduce/last/`, `last.json`.
4. `try.sh last last.json` -> `work/reduce/last.glb`, copied to `work/reduce/mm6_bar1.glb` (sha256 `6e1ecf28...`).
5. The second name: `python3 -B ../claude_shared/add_clip_alias.py work/reduce/mm6_bar1.glb ready/mm6_bar1.glb Jog Running`. Published mods still bind the old clip name `Running`; without it the game refuses their maps. It gives the installed file byte for byte (checked).

**After any rebuild** (`export.py`, `lods.sh`, `paint.sh export`) the heavy levels are back and `Running` is gone: do steps 2 to 5 again (lists that already lie in `work/reduce/final/` and `last/` stay) and `sword_lods.py` for the sword. After `carry.py` (clips or weights only) the levels stay, but check for `Running` and do step 5 if it is missing. Before the install: 3,846 / 1,529 / 830 and the clip `Running`.

Sword: `sword_lods.py <in> <out>` (rings laid by hand, not collapsed).
Tests: `gates.sh`, `same.py`, `gaps.sh`, `films.sh`, `films2.sh` (sky, shadows), `cmp.py`, `closeup.py`, `partview.py` (close view of a level, textured and by part, without the game), all in `scripts/reduce/`; the films need the private copy of the game (`private_game.sh`). Git ignores the `.json` files there: `git add -f`.
Holes over all frames, old / new (ppm): LOD1 80 / 331, LOD2 5,416 / 3,478, LOD3 8,477 / 7,126.
Pictures: `review/reduce/last_*.webp` are the present files; the others there show the candidate before (LOD1 3,700, LOD2 1,499, LOD3 800).
Known: LOD1 has a few specks more than the old one where the ground shows at edges; LOD3 has slightly narrower feet.

## INSTALLED 25 Dec 2026

Installed by the lead with the permission of the user. Regression case unchanged, `cooked_check.py` clean, seen in the game. `ready/`, `export/` (as `mm6_bar1_opus.glb`, `mm6_bar1_sword_opus.glb`) and `assets_source` hold the same two files.

**Way back** (from the repository root): `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm6_bar1_opus/work/before_install/source_mm6_bar1.glb --world mm6 --name mm6_bar1.glb`, right after it the three old rows Barbarian A, B, C from `work/before_install/actors.yml` (only these rows: others may have changed since; new file and rename). Do not copy `runtime_mm6_bar1.glb` back: game builds prune its old cooked textures.

How it was installed, for the next time. Everything lies in `ready/` (git-ignored). All commands from the repository root; `X` stands for `level_generation/creatures/mm6_bar1_opus`.

| file in `ready/` | goes to |
|---|---|
| `mm6_bar1_sword_opus.glb`, 3,679,056 bytes, sha256 `95d87a681e0a79d3ab273208a2f5f0d9b65d401580c3766233ee358e9248b50f` | `assets_source/worlds/mm6/models/mm6_bar1_sword_opus.glb` (new file), cooked into `assets_dev` by the install |
| `mm6_bar1.glb`, 23,566,000 bytes, sha256 `c54f9613b77fd44c005e3e0d416764de21fb8073849be417003b59dd499f681b` | `assets_source/worlds/mm6/models/mm6_bar1.glb`, cooked into `assets_dev` by the install |
| `actors.diff` (rows Barbarian A, B, C) | `assets_dev/worlds/mm6/models/actors.yml` |

`mm6_bar1_sword.glb` stays: four rows of `assets_dev/worlds/xeen/models/actors.yml` use it. The diff is for reading; `bind.py` makes the same change (compared 2026-12-25: the same file).

1. Back up into `X/work/before_install/`: `assets_source/worlds/mm6/models/mm6_bar1.glb`, `assets_dev/worlds/mm6/models/mm6_bar1.glb`, `assets_dev/worlds/mm6/models/actors.yml`.
2. `sha256sum X/ready/mm6_bar1_sword_opus.glb X/ready/mm6_bar1.glb`
3. The sword first, because the rows name it: `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_bar1_sword_opus.glb --world mm6`
4. The body: `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_bar1.glb --world mm6`
5. Right after it the rows; the old ones name the joint `B_L_Finger2`, which the new model does not have (`assets_dev` files are hard-linked: a new file and a rename, never in place):
   - `python3 -B X/scripts/bind.py assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (prints `bound 3`)
   - `diff -u assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (only the three rows, as in `actors.diff`)
   - `install -m 0644 X/work/tmp/actors_new.yml assets_dev/worlds/mm6/models/actors.yml.new`
   - `mv assets_dev/worlds/mm6/models/actors.yml.new assets_dev/worlds/mm6/models/actors.yml`
6. Checks: `build/game/openyamm --headless-validate-actor-models --all-worlds` (0 refused), `python3 level_generation/creatures/opus_wave/cooked_check.py`, the regression case below, one look in the game.
7. Then the State in `../astra_prompts/README.md` and `../astra_prompts/build_ledger.py`. Android textures only when the user asks for a cook.

- Scale: the model is 1.693 m high, as the installed one; the scale in the rows does not change.
- Strides: walk 1.5038, run (Jog) 2.7286, sprint 3.5028 (were 1.65 / 3.2856 / 4.2974).
- Times: blow .50 s of 1.267 (Attack), release .50 s of 1.2 from the left hand (Cast, also the missile attack).
- Triangles: 11,888 / 3,846 / 1,529 / 830; shadows 1,200 / 999 / 599 / 350; sword 650 / 324 / 134 / 86.
- Sword colour: the file holds the material variants `bar1_a` (default), `bar1_b`, `bar1_c`; the game picks the one named like the skin of her body, so the rows need no skin for the sword.
- Run on the lighter files: gait gates, `check_glb.py`, `see_through.py`, `gaps.py`, films in a private copy of the game.
- Not run by this project: the headless scenarios, the missile attack against a party after the real install, Android.

## For the lead: regression case

- Model `mm6_bar1.glb`, mesh `Barbarian`, node `LOD0`; sword file `mm6_bar1_sword_opus.glb` on node `Sword` (child of `B_R_Hand`). Sockets: `Socket_Gaze`, `Socket_Palm_L`, `Socket_Palm_R`.
- Sockets in `actors.yml`: `l_hand` = `Socket_Palm_L` replaces `l_finger2` and `r_hand` (glow and release of the missile). The left finger joint is `B_L_Finger21`; the installed file has `B_L_Finger2`. All rows: `ready/actors.diff`.
- Look joints `B_Neck`, `B_Head`; upper body root `B_Spine`.
- Clips in seconds: Attack 1.267 (blow .50), Cast 1.2 (release .50), Hit .5, Fidget 2.833, Death 1.333, Dead, Standing 3.0, Walking .733, Jog .6, Sprint .467.
- Strides: Walking 1.5038, Jog 2.7286, Sprint 3.5028 (gait gate on the export). `run` is bound to `Jog`; `Running` is a second name of the same clip, for mods.
