# MM7 goblin soldier (`mm7_m246`, ids 271-273), rebuilt by Claude (Opus wave)

Contract: `../opus_wave/BRIEF.md` and `../opus_wave/ASTRA_TIPS.md`. State: **installed 2026-12-23**, validated and shot in the
game (`review/installed_old_new.png`); waiting for the user's verdict. Open points: `HANDOFF.md`. Meshy credits: 0. Codex pictures: 14 paint-over sheets, one round.

## Decisions

- Design authority is the native sprite (`review/inputs/native_*.png`), the HD masters sharpen it. Where they differ the sprite wins:
  one **gold-framed scabbard on the left hip** (the masters read it as ten hip panels), a plain round vest neck, no navy flap on the hands.
- User decisions that bind: the attack is the **overhead downward chop** and the **legs take part** (2026-10-20, twice); on
  2026-12-03 he kept the original over a Codex refit of the same mesh, so the new one must be visibly better.
- Paint (lead, 2026-12-22): worn bronze below the face's brightness, teal and navy scales with a calm pattern, skin green with warm nose, ears and
  knuckles, dark red hair, violet goatee, straw plume, tiers from the native palettes.
- Rig and clips: LoMM `ORC`. LoMM `GOBLIN` was read but none of its clips is used: its legs are 1.52 times off ours (ORC 1.26). The MM9 fighter
  sheets are upright guards with a shield and fit worse.
- Body in natural metres (2.015 m with the plume); `export.py` writes them times 92.8 / 110, so `actors.yml` keeps scale 110 and
  the old height of 187 units.

## Steps

1. Shape: `body.py`, `suit.py`, `vest.py`, `cloth.py trousers`, `cloth.py sleeve`, `skin.py`, `headgear.py` (sits on the sculpted face, so after
   `skin.py`), `armour.py`, `sword.py`, then `high.py` (assembly). `sculpt.py` holds the face, arm and fist shapes (`face_targets.json`, `tt.py`).
2. Game mesh and rig: `low.py` and `rig_mesh.py` (64 joints, at most 4 influences): `all3.sh`; with the gates `all4.sh`. `skin_d` weights stay below 1:
   a weight of 1 never collapses and starves the rest of the skin. `hidden.py` lists triangles that no clip ever shows.
3. Clips: `gates.sh` = `clips.py`, `settle.py` (hair, plume, scabbard and shoulder plate kept clear on the real mesh), `gate.py` on every clip.
4. UVs `uv.sh`, bake of the high mesh `bake.py`.
5. Paint: `render_sheets.sh` (own renders) -> `codex_all.sh` (paint-over in the masters' style, `references_paint/`) -> `project_paint.py`
   (soft view weights) -> `compose.py` with `tune.json` (grade per material, region masks, relief) -> `tiers.py`. `wax.py` and `weak.py` measure.
6. `pull_soles.py` once (soles inside the boot outline). `final.sh [maps|mesh]`: everything after an edit of `tune.json`, `compose.py` or `clips.py`,
   up to `export/mm7_m246.glb` and `mm7_m246_sword.glb`.
   `lods.sh` alone redoes LOD2 and LOD3 (`build_far.py`, `feet_far.py`, `straps_far.py`, `openness.py`, `transfer_far.py`, `line.py`, `tuck.py`). `part_probe.py` shows colour and
   light of a part per LOD, `feet.py` the feet of every LOD.
7. `gates_glb.sh <glb> LOD0 LOD1 LOD2 LOD3` (shared `see_through.py`, `look_check`, `gait_gate`), `candidate.sh` (cooked to `work/cand/`, installs
   nothing), `shoot.sh <run>`, `game_sheets.py <run>`, `crops.py`, `final_sheets.sh`. `gates_soles.sh`: contact gate on the present rig and clips.
8. Install: `verify_backup.py`, `install.sh` (GLBs and `bind_live.py`), `validate.sh`, `MODE= bash shoot.sh inst near dark dead fight oldnear olddark olddead
   oldfight` (installed files; `old*` mounts the backup), `old_new.py`. Back to the old goblin: `restore.sh` (written, not needed and not run yet).

9. Stance, walk and thigh (installed 23 December with `install_model_only.sh`): `stance.sh` = `hips.py`, `gates.sh`, the numbers (`sway_npz.py`, `thigh.py`, `waist.py`) and `stance_glb.py`, which puts joints, clips and leg weights into the
   finished GLB; shapes, UVs and pictures of all LODs stay the same bytes. Then `gates_glb.sh`, `bob_cand.py`, `clip_diff.py`, `make_viewer.py`, `report_shots.py`. `hips.py` belongs after `pull_soles.py`.

`geo.py` / `geo.c` skin, draw and intersect the meshes without Blender; pictures draw front faces only, as the game does.

## Reduced far levels (2026-12-23, installed)

- Colour LOD0 11,960 (byte-identical), LOD1 6,043 -> 4,773, LOD2 4,171 -> 2,988, LOD3 1,841 -> 1,509. Shadow meshes 11,175 / 5,586 / 3,148 / 1,325 -> 4,400 / 2,303 / 1,095 / 511. Sword 506 / 250 / 110 / 94 -> 506 / 180 / 77 / 53.
- Installed: `export/mm7_m246.glb` (sha256 2832f5ec...) and `export/mm7_m246_sword.glb` (d636834b...); no `actors.yml` change. **Way back:** `scripts/reduce/install_reduced.sh back` installs the two sources of `work/reduce/before/` (`SHA256SUMS`; cooked files and textures are in its `assets_dev/`).
- **Body installed again the same day with joined shadow vertices** (sha256 53b72723...; 9,063 -> 6,145 in the four shadow meshes, no triangle changed, colour meshes byte for byte; `opus_wave/merge_shadow_doubles.py`). `scripts/reduce/install_joined.sh back` goes one step back (`work/reduce/before_join/`); `install_reduced.sh back` goes back to the state before the reduction.
- **Rebuilding with `build.sh`, `lods.sh` or `stance.sh` brings the heavier mesh back.** After any of them run `scripts/reduce/final.sh p <name>` (far plan `work/reduce/p/plan.json`, LOD1 `work/reduce/near3.npz`), then the gates and films.
- LOD0 stays: with at most 1 mm and 10 degrees of change 1 % of its triangles can go, with 2 mm and 15 degrees 2 % (`scripts/reduce/limit_test.sh`). A version with 9,562 triangles lost the knob's shape and smeared the plate rims close up; a 500 px sheet did not show it.
- `render lod N` forces the colour level only; shadow levels go by shadow-map texels. `scripts/reduce/one_shadow.py` makes a test copy with one shadow level in all four slots.
- Known, seen only enlarged: at LOD3 the edge of the scabbard is darker from behind (a line one pixel wide at the shown size).

## Gates on the installed GLB before the reduction of 2026-12-23 (md5 e8be9275 and 41055809)

- Triangles with lining: 11,960 / 6,043 / 4,171 / 1,841; without it 11,175 / 5,586 / 3,148 / 1,325. Sword 506 / 250 / 110 / 94.
- `check_glb.py`: no FAIL. `gait_gate.py`: PASSED. LOD audit r22_10 accepted.
- `--headless-validate-actor-models --all-worlds`: 1,382 descriptors on 420 models, 0 refused.
- `see_through.py` holes: LOD0 0.021 %, LOD1 0.023 %, LOD2 0.039 %, LOD3 0.080 %.
- `bend.py` (wrong part or hole against LOD0, all parts, bent poses): LOD2 .54 -> .29 %, LOD3 2.6 -> 1.8 %; LOD1 clean. In the game: `review/lod_bend_check.png`,
  `review/lod_fix_before_after.png`.
- Contact gate (`work/logs/gate_final.txt`, equal to the accepted one): sword, sword hand, bracer, legs and floor clean in all 12 clips.
  Hand turns at most 37 degrees a frame.
- Skin: body sd 40.8, detail 4.80; head sd 34.7, detail 4.82. Atlas 72.3 % and 67.0 %. Mask coverage: vest .079, navy .208, head none.
- Known: LOD2 and LOD3 are above the brief's 2,000 and 1,000 (plate lining and hands). Weak texels: soles 98 %, plume 68 %, bronze 37 %.

## Lessons

- **Hip joint and belt:** the body's own hip joint can lie as high as a low belt. Every raised thigh then folds up into the belly, already in the standing crouch, and no contact gate tests thigh against vest. Put the joint into
  the groin, let the crease run lower in front than behind, and keep only a third of a donor's forward pelvis tilt. `thigh.py` measures it.
- **Donor stance:** copied world rotations bring the donor's wide feet along. Set the ankle distance by IK and let the knees point where the feet point.
- **Hair pushed out of the neck radially** flips from side to side (170 degrees a frame, unseen until the clips were compared joint by joint). Push it only backwards (`nape()`).
- **Lining:** the game draws front faces only, so triangles whose inside can be seen get a reversed twin (`see.py line=70` -> `work/lining.npz`; rerun
  after `rig_mesh.py`). `line.py` adds the twins **after** all reductions: the LOD tools weld and tear triangles that lie on each other. Cycles shows
  the twins as dark facets, the game does not: render close-ups from `work/lod0.glb`, which has none. Far LODs line the thin plates whole.
- **Far LODs:** one collapse over the whole body eats hands, feet and plume. `build_far.py` gives each garment and limb its own budget, frees the
  borders (protected borders keep their edges and lose the surface) and turns each spike into a three-sided cone.
- **Far textures:** the shared transfer reads the nearest LOD0 face, on the plume the dark inner sides of its locks. `transfer_far.py` reads only the
  same part and on the plume only faces a player can see. The same test on the plates dropped visible faces and blackened the shoulder: there only the
  inner shell is left out (`openness.py`, `inner()`), for the shape too, since the far lining replaces it.
- **Far feet:** the boot's ragged border under the greave took the budget and the toe opened like a mouth. `feet_far.py` weights the foot and builds the
  sole from the boot's own outline. Weight the upper border of the shaft too (not the gold rim, a body of its own), or it ends slanting and the trousers show.
- **Far belt and baldric:** the collapse tore the back of the belt open at LOD2 and LOD3, at rest as well as bent; no gate and no front view showed it. `straps_far.py`
  builds both from chosen rows of LOD0 vertices, `line.py` gives them a back, and `tuck.py` moves the vest and trousers below them 5 to 9 mm in.
- **Frozen frames:** `froz.py` writes one frame of a clip into Standing of a test copy and films front, side and back per forced LOD; `bend_picture.py` sets them side by side.
- **Far sword:** at 44 triangles the blade kept 35 % of its flat side and vanished in the game. `sword_lods.py` raises the count until 93 % is drawn.
- **Attachment axes:** the sword is written in the axes of its node, without the turn to y-up that the body's root carries.
- Codex outlines and Meshy views need no second round when the renders are sent as they are (outline match 0.83-0.99).

## Binding (`binding.json`, applied by `bind.py`)

Scale 110, strides 1.3035 / 2.8785 / 4.4423, `max_yaw_degrees: 45`, impact 0.80 s; sword on node `Sword`. Only
`assets_dev/worlds/mm7/models/actors.yml` uses the model.

## For the lead: regression case

No case names this model today. Node `M246`; attachment node `Sword`. Clips: Standing 2.60 s, Walking 1.00, Jog 0.80, Sprint 0.67, Attack 1.90
(blow at 0.80; the game fits it into 0.625 s, ratio 1.28), Hit 0.90, Hit2 1.10, Look 2.40, Fidget 1.60, Aware 1.60, Death 1.40, Dead 1.00.
Strides 1.3035 / 2.8785 / 4.4423.

## Notes

- The "before" game pictures were started through `heavy.sh` instead of `heavy3.sh`, once. `ingame.py` starts the game through `heavy.sh 6`.
- The game build of 2026-12-23 starts on the normal data; the two copies of the MM9 file are deleted.
- The engine turns a goblin's corpse into a loot bag within about a second, with a dithered fade: light dots on the corpse are that bag.
