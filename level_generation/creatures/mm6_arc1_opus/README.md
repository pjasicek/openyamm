# MM6 archer woman `mm6_arc1` (475 Archer, 476 Master Archer, 477 Fire Archer), Opus wave

State: **installed 2026-12-23, new head (old hairstyle, younger face) and level head in the run installed the same day**, waiting for the user's verdict. LOD0-3: 11,923 / 6,076 / 3,500 / 2,000 triangles. 35 Meshy credits spent (the new head). Install, backup and known flaws in `HANDOFF.md`.

## Decisions

- **Model**: hand-modelled in Blender scripts on a MakeHuman body, proportions brought to the master by `scripts/warp.py` (modelling scripts work in the plain build; `rig_mesh.py`, `clips.py` and `warp_blend.py` apply the warp). The bake must use `work/high_w.blend`, not `high.blend`.
- **Face**: `scripts/face_targets.json`, then `scripts/sculpt.py` moves the cage itself: almond lids with thickness and crease, brow ridge, cheekbones, lips. `low.py` (`lids()`) sews the lids in as their own 14-column loops; `rig_mesh.py` smooths the normals on that seam. The game mesh is thinned from the body mesh's own eye and lip loops (`work/skin_cage.npz`), shading normals come from the detailed surface.
- **Hair**: one melted mass of locks, cut to one line for fringe and hem (`edge()`, `hem()` in `hair.py`), fringe open over her left brow.
- **Shirt and armhole**: `gusset.py` makes one closed tube per arm from under the armhole into the sleeve; `low.py` (`armhole()`) cuts the bodice rim to a leather binding (`Trim`) that is welded to the bodice and to the shirt, so nothing gapes. `cloth.py` then solves, over all clips, how much each cloth point goes with the arm so that no edge is pulled long (`work/cloth_m.npz`, read by `rig_mesh.py`). It needs the clips, so the build runs `rig_mesh.py` and `clips.py` twice.
- **Leather caps** take the weights of the cloth under them; the front of the **right** one goes .6 more with the arm (`CAPF`), else the sleeve comes through it at the draw. The same on the left lets the sleeve through in the plain stand: do not.
- **Death**: the source clip has three doubled frames (6, 9, 15), a visible stutter; `undouble()` merges each pair. The bow leaves the raised hand at frame 14 and lies beside her.
- **String**: 12-triangle tube in the body mesh, skinned to `BowTop`, `BowNock`, `BowBottom`, as in the installed model. The limbs are rigid. Bow and arrow stay separate attachments on `Bow` and `Arrow`; the arrow is hidden by node scale 0.
- **Bracer** only on the left forearm (native sprite).
- **Bow hand**: `scripts/grip.py` solves the closed fist against the unchanged grip, then the thumb alone over the first two fingers; the answer is `scripts/grip.json`, read by `rig_mesh.py` (place of the bow in the hand) and `clips.py`. The fingers are 1.42 wide (`FAT` in `warp.py`), so that they lie side by side.
- **Run**: `even_feet()` in `clips.py` gives both feet the mean of the two half cycles, half a cycle apart, and one constant speed on the ground (3.07 m/s).
- **Side lock and arm**: `PUSH`, `PUSH2` in `clips.py` turn the right lock out of the way of the raised arm in Attack and Cast.
- **Borders**: boot cuffs and bodice trim are edge loops of the game mesh (`cuff_on()`, `trim_loop()` in `low.py`). Take the region mask from the game mesh's face materials; the detailed mesh has jagged borders there.
- **Melee** keeps the shot (lead).
- **Donors**: every clip but the shot comes from MM9 women; the body of Attack/Cast from two library archery clips (exact names in `work/donors.txt`, not for git). Arms, hands, bow, string and arrow are solved in `clips.py`; the arrow's way from quiver to string in `arrow.py` (quarter frames, against the skinned mesh and the stave).
- **Installed Attack** compared (`review/a_installed_attack.png`): feet together, leans back, no step into the shot. Not kept.

### After the freeze

- **Thumb** (`thumb_mesh.py`): the bow thumb lies on the ends of the first two fingers in every clip that holds the bow, one pose. The gap came from the thick capsules in `grip.py`, not from the camera, as I first reported.
- **Split and UVs**: `split.py` makes the skin above the choker its own part (`Face`) and writes the family of every triangle; `uv.py` lays out Body (2K) and Head (1K). `work/rig_split.npz`, `work/uv_*`, `work/geo_*` are frozen: do not run `split.py`, `uv.py`, `low.py` or `rig_mesh.py` again. State at the freeze: `work/stateB0/`.
- **Toes** (`toe_fix.py`, after the freeze, positions only): 8 corners a boot; the toe stood open over the sole.
- **Bake** (`bake.py`): normals and AO part by part from `work/high_w.blend`.
- **Paint**: own renders (`repaint_views.py`), 51 pictures by Codex image generation (`codex_repaint.sh`, words in `references_repaint/CODEX_BRIEF.md`), laid on the UVs by `project_paint.py`. The face sets the skin tone of bust, arm and hand.
- **Maps** (`compose.py`, `tune.json`): grade, AO, cavity, own painted eyes, lash line and brows, darker palm at the grip, region mask (red sleeves and frills, green trousers and choker). Tier colours from the native bitmaps (`native_tiers.py`); skin, hair and leather are the same in all three, as in the native frames.
- **LODs** (`lods.py`): a budget per part; linings go as whole sheets, layers under another step back, lips are sewn, the boot takes the place of its sole. `far_maps.py` gives LOD2 and LOD3 their own UVs and maps, `cover.py` turns copies of open back faces within the limits 12,000 / 3,500 / 2,000.
- **Arms on LOD2 and LOD3** (`tube()` in `lods.py`): binding, shirt, sleeve and frill of an arm are one closed tube from LOD0's own rings (`TUBE`: part and row; every second of 20 columns), from under the leather to the inner ring of the frill, closed there by a fan round the arm. The leather's edge is held on the tube's columns (`hem_ring()`, `snap()`), the elbow is held in the collapse. Collapsed one by one these parts tore open under the raised arm.
- **Dyed cloth is grey in the base colour** (`undyed()` in `compose.py`): the tiers only read its luminance, and grey cannot leak blue over a border into the red and green tiers (bluish line at the armhole).

- **Second head (user, 2026-12-23; installed the same day)**: the old hairstyle as one closed shell (1,504 triangles, `new_head.py`): centre parting, inverted V, cheek edges close to the face, hem turned in, no cards. Face corners moved onto a Meshy head made from the head masters (35 credits), softer jaw, lips closed with a dark plate of 16 triangles behind them. Hair paint and relief come from one flow of strands out of the parting (`head_paint.py`), palette measured on the old model. Brows, lashes, lips: `make`, `lash` in `tune.json`. The head set has new UVs, the body's are unchanged. Running: neck and head take back most of the roll (`head_up.py level()`), tilt 14 to 5 degrees. Softened after the lead's look (younger): the skin is one computed even tone with blush, and only the pores of the Meshy paint are kept, because its shadows beside nose and mouth, under the eyes and on the jowls made her 40; the same folds are taken out of the relief. Smoothing the lid normals over neighbours tears dark facets into the lids; pull the sliver triangles in by position instead and leave the rims alone.
- **Head after STOP B** (`head_fix.py`, `forehead.py`, `head_up.py`; order in `HANDOFF.md`): fringe up so that both brows are free, crown and sides in, hem locks out, face lighter (`open`, gain in `tune.json`), hair lit from above (`hairlight`), head 6.5 degrees higher in the calm clips. Thin single locks must be wide at the root, slanted and as dark as the fringe tips: narrow, upright, light ones looked like drips of blood in the game.

## Binding (installed by `bind_live.py`; `bind.py` writes it into the candidate)

`run: Running`, `stride_length: 1.35`, `run_stride_length: 2.25`, `impact: 1.0` for attack_melee, attack_ranged and cast (before: 0.8), `glow_scale: 0.4` for the cast. Release 1.0 s against the native 0.875 s: ratio 1.143. Sockets, scale, yaw and look nodes stay.

## Commands

    bash scripts/maps.sh           # tune.json -> maps, LOD0 with tiers (work/lod0.glb)
    bash scripts/fartest.sh <tag>  # LOD shapes, far maps, their pictures
    bash scripts/close.sh          # open faces, export/mm6_arc1.glb, check_glb.py, cooked candidate (KEEP=1: only textures changed)
    bash scripts/shoot.sh <name> day near grass dark fight look strike lod2 lod3    # in the game; attack with IDS=477 CLIP=Cast plays one clip, DIST=330 brings strike closer; CAND= shows the installed model
    bash scripts/views.sh work/lod0.glb <tag> a|b|c ; bash scripts/farviews.sh export/mm6_arc1.glb <tag>
    bash scripts/farall.sh <tag>   # fartest + close + holes + every frame of the raised arm (arm_holes.py) + pictures (armviews.sh)
    bash scripts/arm_films.sh <run> [--cand] ; python3 -B scripts/lod_fix_sheet.py <before run> <after run> <out.png>
    bash scripts/reinstall.sh      # only the body model: backup check, install_model.py, films, validation, cooked_check.py
    python3 -B scripts/wax.py ; bash scripts/weak.sh
    bash scripts/bl.sh "script.py args" ... -- "independent chain"      # on the second machine; "py:x.py" = venv Python

Pictures: `strip.py` leaves out back faces as the game does (`cull=0` shows both sides); the older pictures without that hid torn cloth. `cmp_head.py`: head masters over the game mesh.

Gates: `gate.py` (depths, floor, and true triangle crossings of bow and arrow at every arrow scale above 0, four steps per frame), `stretch.py` (edges against rest), `../opus_wave/see_through.py`, `cap_depth.py` (sleeve through the caps), `gaits.py`, `jumps.py`. Search helpers: `tune.py`, `grip.py`, `push.py`, `drop.py`, `face_try.py`, `face_count.py`.

## Second machine

- Works for Blender (5.3.1 on both machines now) and the venv. After an edit wait 3-4 s: its file view lags, and an old `__pycache__` file can win.
- Blender's Python there has no scipy; matplotlib is missing in every venv (PIL is used).
- "Server busy" (75) is retried for 25 minutes before the local fallback, because the local guard waits while swap is more than half used.
- `/tmp` is at its quota: `TMPDIR` is `work/tmp`.

## For the lead: regression case

`mm6_archer_actor_model_tiers_share_the_native_height` and `mm6_mm7_mm8_actor_models_build_every_binding` use this model. Clips and seconds: Standing 2.0, Walking 1.1, Running 0.733, Attack 1.667, Cast 1.667, Hit 0.6, Death 1.3, Dead 1.0, Fidget 3.0. Release 1.0 s. The run clip is `Running`, not `Jog`. Mesh node `Archer` (LODs `Archer_LOD1..3`), skins `arc1_a`, `arc1_b`, `arc1_c`, sockets and look nodes as before.

**Other users**: Rise of Baa does not bind the model. Xeen Barbarian D and E (`assets_dev/worlds/xeen/models/actors.yml`) have their own body `xeen_arc1.glb` but attach `mm6_arc1_bow.glb` and `mm6_arc1_arrow.glb`: leave these two files as they are, or give a new bow another name. The new body uses the installed two as they are.

## Left

The user's verdict.

## Reduced levels (installed 2026-12-23 at 18:47, lead's order)

- Triangles now: colour 11,923 / 5,588 / 2,500 / 1,570 (were 11,923 / 6,076 / 3,500 / 2,000), shadow 1,865 / 1,865 / 1,209 / 875; bow 1,360 / 560 / 420 / 193; the arrow is unchanged. LOD0, clips, skeleton and colour variants are the same bytes; `actors.yml` was not touched.
- **`fartest.sh` and `close.sh` still build the heavier levels.** After any rebuild copy the new export to `work/reduce/before/source_mm6_arc1.glb`, then `scripts/reduce/final.sh` (writes `work/reduce/cand/final/`, installs nothing), then `scripts/reduce/install_reduced.sh mm6_arc1 mm6 mm6_arc1 mm6_arc1_bow` (`BK=<new backup folder> FROM=<live file>` for a second install).
- LOD1: texture-aware collapse of LOD0, eyes, lids and mouth exact, the hair is the one installed before, face for face (`hair_back.py`: a lighter one, 312 instead of 750 triangles, had an angular outline). LOD2 and LOD3: smaller budgets per part. LOD3's crown point is lowered (`crown.py`). Shadows: outer cloth of LOD2 and LOD3.
- What stopped it: LOD1 below 5,150 (with light hair): mouth corners flecked or the step to LOD0 over 10 %; bow LOD2 at 193: the step to LOD1 over 10 %, so it stays at 420.
- Gates against the levels before: see-through 122 / 341 / 774 of 4.4 M rays (105 / 368 / 757); steps in the game LOD1 5.0 / 60.8 / 98.4 (6.7 / 60.1 / 98.1), LOD2 11.4 / 84.6 / 94.7 (10.6 / 80.3 / 95.8), LOD3 11.5 / 89.0 / 95.9 (11.5 / 84.3 / 95.8) as mean, p99, outline overlap; dots in the hair (`hairdots.py`) 266 / 3,600 / 396 (1,316 / 3,974 / 4,140).
- The bow is also carried by the Xeen Barbarians D and E: picture `work/reduce/sheets/xeen_barbarian_bow.png` (`scripts/reduce/xeenfilm.py`), archers `review/ingame/reduced_mm6/`. Backup: `work/reduce/before_install/`. Sheets: `work/reduce/sheets/`.

## Second clip name `Jog` (24 December 2026)

`Jog` plays the same keys as `Running` (`../claude_shared/add_clip_alias.py`). The published content mod The Exiles 1.1.0 binds
`Jog`; without it the game refuses its maps. After a rebuild add the name again before the install.
