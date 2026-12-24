# mm8_m656: MM8 mercenary with horned helmet, hand-modelled rebuild (Claude worker, lead session)

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`, `../opus_wave/BATCH2_NOTES.md`, `../opus_wave/lead_messages/mm8_m656.md`, `../astra_prompts/mm8/B07_mm8_m656.md`.
Meshy credits used: 0. Nothing here needs Blender up to STOP A: `scripts/nb.py` is a modelling kit in numpy (ray casts in `rays.c`), `shot.py` makes the pictures.

## State (2026-12-24): INSTALLED after the lead's word (STOP B accepted, three paint fixes made); accepted by the user and committed the same day; mesh, clips and UVs are FROZEN in `work/frozen/`
- [x] native sheets, body, head, clothes, armour, hair, limbs, sword and scabbard, rig (77 joints), nine clips, all gates; pictures `review/stopa/`; old model in the game: `review/ingame/before`, `before_fight`
- [x] the three fixes of "Review 2": studs keep clear of the strap (`KZ` in `nb.py`), the hair ends in points of different length (`TIP` in `hair.py`), detailed skin under collar, tunic and plates cut (`rig.py`, `work/high/Skin.npz`, pictures only: the bake takes part by part)
- [x] frozen: 11,778 triangles, `work/frozen/sums.txt`; all light and shared checks passed on exactly this state
- [x] UVs: Body 2K (76 % of the atlas), Head 1K (69 %), Sword 1K, Scabbard 512, all PartUV + seam pass + sparrow, no fallback, stretch p90 1.12 to 1.16
- [x] sword and scabbard painted and exported: `props_glb.py`
- [x] bakes, Codex paint-over (`references_repaint/`), projection, grading, three tiers, LOD1-3 and shadow meshes, candidate in the game; pictures `review/stopb/` (`game_*` are from the game)
- [x] "Review 3": sharp scales on the three small tab charts (`coarse.py`), brown hair tips at the collar, grinding marks on the blade; close pictures `review/stopb/points.png`
- [x] installed with `scripts/install_all.sh` (body, sword, scabbard, 15 lines in the three rows; the game's check: 0 refused); pictures old beside new `review/installed/` (`installed.sh`); checksums `work/installed_sums.txt`. Back: `python3 scripts/backup.py restore` (backup in `work/before_install/`)
- [ ] for the lead: `cooked_check.py`, ledger, HANDOFF, the regression case, commit

## Decisions (the sprite wins over the masters)
- 1.69 m from the soles to the tips of the horns, scale 112.2247 stays (drop-in). Eyes at 1.522 m, belt at 1.00, notches of the hem .715, tabs to .635, fur cuffs .40 to .32.
- Helmet: close steel dome that comes to a blunt point, eight ridges with flatter segments between them, low rim band with rivets, a low jagged crest from front to back, a plain tapering nose guard; no cheek guards (user); ears modelled (user). Pale horns with thick roots at the temples, tips curling in over the dome.
- Brown hair as one full mass from ear to ear round the back, outside the collar, with seven broad locks half sunk into it; a flat moustache with a parting in the middle; stubble comes with the paint.
- A steel neck ring instead of the masters' green collar; no green sleeves: dark shirt under dark olive upper arm plates with a copper edge, steel at the elbow, an olive elbow cop with a copper ring and spikes, steel forearm, black band, long studded gauntlets in the tunic's colour.
- Shoulder plates: thick domed shells, valleys between five ribs, the edge rolled up and over in five lobes; the inner edge lies on the tunic.
- Tunic: studded leather, raised studs in rows (user), square tabs of different width at the hem. Black belt with pale oval plates and a closed square frame buckle with a tongue (the sprite's "E" is that frame in few pixels); thin strap slanting to the scabbard at the left hip.
- Boots: fur cuffs under the knee, wrinkled shaft, a band of brass studs round the ankle, thin sole.

## How to run (light, no Blender): `PY=../../claude_shared/gltf_venv/bin/python` in `scripts/`
1. `facefit.py` -> `face_targets.json`; `build.sh [steps]` runs body head headlow tunic armour hair limbs props rig in this order (about 2 minutes). Each part is a cage whose vertices are the game mesh; the detailed mesh is its subdivision plus relief. Result: `work/parts/*.npz`, `work/props/parts/*.npz`, `work/rig.npz`.
2. `grip.py` + `grip.json`: finger angles of the fist round the grip (solved, fixed).
3. `donor.py`: samples donor clips from library GLBs into `work/donors/<key>.npz`; the keys are resolved in `work/donors.txt` (not tracked).
4. `check.sh` = `clips.py` (-> `work/clips.npz`), then `gates.py`, `turned.py` (head turn, see-through, blow) and `clay_glb.py` (-> `export/clay.glb`) and the shared `gait_gate.py`. About 2 minutes. `clips.py <name>` redoes one clip.
5. `stopa.py`, `film.py <clip> <frames> <directions>`, `posed.py`: pictures. `where.py <clip>`: worst stretched edges.

6. After the freeze (steps in Blender go through `any.sh` + `steps.sh`: second machine first, else a heavy slot here; wait 20 s after an edit, the second machine can still serve the old file):
   `freeze.sh` (once), `high.py`, `uv.py <set>` (never again), `bakes.sh` (bake.py, bake_join.py, clean_normal.py, matcol.py, repaint_views.py), `codex_all.sh <sets>` (brief `references_repaint/CODEX_BRIEF.md`; the sets are in `sets.py`: items stand apart in one picture, so nothing hides anything),
   `project.py`, `merge.py Body|Head`, `compose.py` (settings `tune.json`) = `paint.sh`, then `lods.py`, `final_gates.sh`, `candidate.sh`, `stop_b_game.sh`. `props_glb.py` paints and exports sword and scabbard with their far levels.
   **All of it from the paint on: `final.sh <run> [project|merge|compose]`** (maps, sword and scabbard, LODs, candidate, gates, game sequences, textured pictures; about 14 minutes; logs in `work/logs/`). For one quick look: `look.sh <run> [stage]`.

Helpers: `motion.py` (retargeting by differences from the rest pose), `plant.py` (feet stay where they stand), `calm.py` (head movement in gaits), `dress.py` (skirt panels, tabs, plates, elbow cops, scabbard), `corpse.py` (contacts of the dead body).

## Clips (30 fps, metres; donors by key)
| Clip | Seconds | Donor | Why, and what is our own |
|---|---|---|---|
| Standing | 3.0 | s_stand | trunk of the donor; own feet, upright sword, hanging left arm, one slow breath |
| Walking | .967 | s_walk | a steady march; stride 1.75; own sword carry and left arm swing as on the sprite |
| Running, Sprint | .667, .533 | s_run | same donor; strides 3.16 and 3.95 |
| Attack | 1.8 | b_w1 | chop from above the head; retimed, left foot steps 165 mm forward and back; contact at .63 s (sprite .50 to .625) |
| Hit | .7 | s_hit2 | |
| Fidget | 2.4 | s_f1 | raises the sword and looks along it, as on the sprite |
| Death, Dead | 1.8, 1.0 | s_die | knees, then face down; end pose solved by contacts |

## Rules learned here
- The exporter must write translations for `Scabbard` as well: its strap lets it move out when the skirt opens. `clay_glb.py` does.
- Skirt: eight panels and tabs, cut nearly straight in the bind pose (there the splayed legs stand out of it; no clip shows that). The four corner panels open forwards and backwards with the legs, not diagonally: diagonal opening makes a bell. The side panels hang and only swing halfway with their neighbours. Front three and back three panels lift each other, never the sides. Hidden edges (lining, upper edge of the tabs) must not ask for the full gap, or the sides open. On the ground the cloth is pressed flat.
- Relief that adds width counts: the waves in the skirt had pushed the hem out 12 mm per side.
- Collar and lower hair must turn together (the same share of chest and neck up to z 1.40), or the collar comes through the hair when the head tilts back. `turned.py head` tests it.
- The free hand: never let hand and forearm blend apart. Death blends the hand relative to its forearm, and `rolls(R, .38)` gives the forearm a share of the roll.
- A coarser inner sheet of a domed plate needs its rows on the crests, otherwise it cuts through the outside (purple in the pictures).
- The skirt has a lining up to .82 m and a dark ceiling, so nobody looks up into the empty trunk. Crease the corner between them, or subdivision pulls it 2 cm inwards.
- In the dead pose check every body part against the floor, not only the lowest point: one sunk hand had lifted the whole body by 24 cm.

## Paint and far levels
- The colours in `tune.json` are set against the sprite in the game, not in Blender: the game shows cloth and metal lighter, so cloth stands at .76 to .86 of the sprite's value.
- `merge.py` throws out paint that is not of the texel's own material: copper on arm steel, pale picture background on the dark undershirt. Look at the dead body from behind, that is where such spots show.
- Three side tabs have small charts (400 texels per metre, the others 1050): `coarse.py` paints them with 9 mm scales, a frame and lighter shade.
- The baked shade is almost zero on the hair tips behind the collar and turned them black: `compose.py` limits it there.
- Studs are drawn into the map under every stud mesh, because LOD2 and LOD3 have no stud meshes. LOD2/3 are filled from own maps (`m656_far_*`): studs without the dark ring, and the inside of skirt and tabs in cloth colour.
- `upright()` in `lods.py`: reduction can leave a face with the normals of the lining (black band on the skirt); it turns them back.
- LOD3 drops the parts of collar, shirt and skin that the tunic hides.

## Numbers at STOP B (final GLB)
- Triangles 11,778 / 5,300 / 2,300 / 1,289, shadows 1,600 / 1,600 / 849 / 499; sword 340 / 189 / 99 / 55; scabbard 256 / 180 / 56 / 28. 77 joints, 4 influences.
- Body 2K: atlas 76.1 %, stretch p90 1.16, fragments 1.1 %, density spread 1.59 (target 1.3; on purpose: belt and collar denser, linings and soles coarser). Head 1K: 68.5 %, 1.14. Head skin sd 22.9, detail 7.65.
- See-through rays: LOD0 .03 %, LOD1 .04 %, LOD2 .08 %, LOD3 .17 %.

## Reduction of the far levels (2026-12-24): INSTALLED and committed
- Final mix: `work/reduce/cand/final/` (= `cand/pick`). Body LOD1 5,300 -> 4,800 and its shadow 1,600 -> 1,249; sword LOD1/2 189/99 -> 139/70; scabbard LOD2 56 -> 46. LOD0, LOD2, LOD3 of the body and everything else are the installed ones.
- Build it again: `scripts/reduce/build.sh pick LOD1=4800,S1=1250 '{"Sword":[140,70,56],"Scabbard":[180,100,90]}' 5`.
- Installed with `scripts/reduce/install_reduced.sh mm8_m656 mm8 mm8_m656 mm8_m656_sword mm8_m656_scabbard`; `actors.yml` unchanged. Way back to the heavier levels: `work/before_reduce/` (source, cooked files, textures, export); to the old model: `work/before_install/`.
- **Building again without this step brings the heavier mesh back**: `export.py`/`lods.py`/`props_glb.py` without `LOD_SET` and `PROP_SET` write the old levels to `export/`. Use the `build.sh pick` line above and install `cand/`.
- After the install: validation 1,382 descriptors, 0 refused. SHA-256 source / cooked: body ba9c5d40 / 55d6fc0a, sword 03d94264 / b00c2780, scabbard fe9580f9 / 9b9f1202. Walk, death and attack filmed in the game at LOD1: `work/reduce/sheets/installed_moving_LOD1.png`.
- Film frames and test mounts (`work/reduce/film`, `work/reduce/mount`) are deleted; `films.sh` and `checks.sh` make them again.
- Candidates a (4,800 / 1,900 / 1,000) and b (4,300 / 1,650 / 850) spoiled small parts. The third and last, c (`scripts/reduce/final.sh`; `LOD_KEEP` in `lods.py` keeps whole parts at the installed triangles; LOD2 1,900, LOD3 1,049), keeps head, horns, hair, hands and buckle, but shows on the enlarged sheets: LOD2 elbow cop shrunk to a point without its copper rim and thinner arm steel; LOD3 skirt tabs merged, narrower boots, a loose copper pixel at the elbow. By the lead's rule both levels keep the installed mesh.
- If somebody tries again: `Elbow`, `Forearm`, `Cuff` and `Tabs` belong in the kept list too; that leaves tunic, trousers, boots and shirt to save from.
- Checks: `same.py`, `cmp.py`, `tri.py`, `hairdots.py`, `checks.sh <tag>` (switch film of the candidate, shadows at quality 3). Sheets in `work/reduce/sheets/`.

## Numbers at STOP A2
- Head in gaits (up / side, % of its height): walk 3.2 / 2.3, run 2.6 / 2.3, sprint 1.8 / 2.3. Strides measured 1.75 / 3.16 / 3.93.
- Look limits of the live rows (30 sideways, 15 up and down): all corners tested in Standing, Walking, Running, Attack, Fidget.
- See-through: .02 % of the rays (shared test).
- Hem to belt 1.23 in the stand (sprite 1.1; asked 1.15 to 1.2). The outer thighs set it: narrower needs slimmer thighs or feet that touch.
- Sprint: feet and toes turn at most 33 degrees in one frame (limit 35); `calm_feet` in `clips.py` evens them out in the air. The attack ends low across his body (accepted).

## Values in `actors.yml` (three descriptors, set by `bind.py`)
`stride_length: 1.75`, `run_stride_length: 3.16`, `sprint_stride_length: 3.95`, `impact: 0.63` for `attack_melee` and `attack_ranged`; clips, nodes, sockets and look limits keep their names and values.

For the lead: regression case `mm8_mercenary_actor_models_keep_tiers_equipment_and_simulation` needs the new clip lengths, strides and impact. `scripts/*.json` is ignored by git: `shape.json`, `face_targets.json`, `grip.json` and `tune.json` must be force-added.

## Motion repair (2026-12-24): INSTALLED, way back `work/before_attack_install/`

The user did not like the slash or the way he moves. All clips are new, same names and seconds; mesh, textures, far levels and shadows are the installed ones.

- Cause: the sword followed the donor's hand as if the blade ran along another axis, so it swept flat from the side. `donor_blade` in `clips.py` reads the donor's true blade. Attack: overhead cut down the middle line, step of .27 m, free arm bent, low end short, way back in front of him. Hit keeps the sword at his side, fidget raises it upright before the face, death only takes the true blade (its last pose and Dead are unchanged).
- Walk, run, sprint: footprints are the same to .1 mm; hips shift over the standing foot and turn against the chest (`HIPS`), slight forward lean, more give in the sword arm. Stand: weight on the right leg, left foot out and forward.
- In `actors.yml` since the install: `impact: 0.60` (was 0.63) for `attack_melee` and `attack_ranged` in the three descriptors. Strides and scale stay.
- Files: candidate `work/attack_fix/mm8_m656.glb`; page `work/attack_fix/viewer/index.html` (installed left, new right; review server on 8912); sheets `review/attack_fix/before_after_*.png`; everything from before in `work/before_attack_fix/`. `work/clips.npz` and `work/frozen/clips.npz` both hold the installed clips.
- Again: `clips.py`, `check.sh skip-clips`, `new_clips.py ../work/before_attack_fix/mm8_m656.glb ../work/clips.npz ../work/attack_fix/mm8_m656.glb` (writes only the animation outputs and proves the rest equal), `motion_numbers.py ../work/clips.npz Attack contact=.60`, `compare_viewer.py page|sheet`.

Knees (2026-12-24, after the user's note on .8-1.05 s of the attack): `plant.py` kept the donor's knee plane, which follows the donor's hips, while the hips have own keys: knees swung sideways over feet that stood still. `apply(..., knee={'L': degrees outwards per frame, 'R': ...})` makes the knees point with their feet; used by Attack and Hit, off elsewhere (all other clips are the same to the byte). Measure with `knees.py ../work/clips.npz [clip] [table]`; pictures `review/attack_fix/knees.png` and `knees_hit.png`; the candidate before this step is `work/attack_fix/before_knees.glb`.
