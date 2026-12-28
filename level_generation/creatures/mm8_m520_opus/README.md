# mm8_m520_opus: MM8 cyclops, rebuilt by hand in Blender/numpy

Worker project of lead H. Ids 91/92/93, variants `m520_a/b/c`, mesh `Cyclops`, node `Boulder`, height 2.388724 m (304.5 units). Nothing here is installed.

## What makes him recognisable from 10 m

1. One big eye in the middle of the face, green iris with white on both sides.
2. One thick, short, bushy brow right above it, hardly wider than the eye, a block in profile.
3. A high bare skull; the dark matted hair starts ragged above the ears, climbs behind them and falls in uneven locks to the shoulders; the ears are free.
4. A thick beard along the jaw from the temples down to the collar bones, the heavy chin between bare.
5. Giant's build: sloping shoulders, head pushed forward on a short neck, deep chest, long heavy arms held away from the body.
6. Three round discs in the tier colour on a brown cord (brown, blue, red).
7. Two ropes in the tier colour round the hips over a torn dark hide, short in front, a tongue behind.
8. Dark leather wrist wraps with thin tier cords; a double cord round the right upper arm only.
9. Shapeless strapped hide boots with a wide turned-down shaft and bare toes.
10. The throw: down on one knee, both hands tear a grey-violet boulder out of the ground, over the head, and the back whips level.

## Order of the steps

`./pl <script>` for light numpy steps, `./py <script>` through `wave_heavy.sh h`.

1. `cage.py`..`sculpt.py`, `face.py` (body, once), `bulk.py` (masses against the sprite; reads the `*_0.npz` copies; runs `headform.py`: skull, face, lids, lips, ears, and `handform.py`: thick fingers, legs above the boots)
2. `garments.py` (hair.py, clothes.py, boots.py; `ONLY=hair` for one of them; `ARG=1` also builds the detailed gear)
3. `low.py` (game mesh), `rig_mesh.py` (83 joints, weights), `boulder.py`
4. `clips.py [names]` (clip_attack/gaits/small/death.py; donors by key in `work/donor_clips.json`, not in git)
5. `sim.py Standing`, then `sim.py <clip>` side by side, then `sim.py merge` (hide, whiskers, hair, discs)
6. `cover.py`, `export_clay.py` (`work/clay.glb`, `work/mm8_m520_boulder_opus.glb`)
7. checks: `gates.py`, `blow.py`, `look_gate.py`, `limbtable.py`, `wobble.py`, `backfaces.py`; pictures: `sheets.py`

All of it in one go: `work/tmp/final.sh` (log `work/tmp/full.log`, ends with ALLDONE; `COVER=1` starts at step 6).

Texture (UVs are frozen in `work/frozen/`; never run `uv.py`/`uv_trim.py` again): `bake_all.sh`, `repaint_views.py` (views), `codex_all.sh` (pictures in `references_repaint/`, brief beside them), `project.py`, `merge.py`, then `paint.sh grade` (compose.py with `paint_tune.json`, export.py, tiers) -> `export/`. Four sets: Body 2K, Head 1K, Trim 1K, Rock 1K. The tier mask exists in Trim only (discs, ropes, thin cords): skin cannot take a tier colour.
`round.sh <maps|grade|glb> <pictures> <game names>` = paint plus pictures; `gates_final.sh` = all gates on the GLB; `game_boards.py` = boards; `ready.sh` = package. The caches `work/raster_*` and `work/repaint/paint_*` are deleted after STOP B; `raster.py` and `merge.py` make them again.

After panel 1 (V1-V10) the last steps are: `work/frozen` -> `shape2.py` (forearms, waist, head, cords, hide patches) -> `clips2.py` (toe hold, hide in the fall, lifting f0-11) -> `weights2.py` (shoulder helpers B_*_Delt1/2, 90 joints in all) -> `mouth.py` (mouth, belt loop, hidden faces, turned copies) -> `paint.sh glb`. All four in that order every time (`quick.sh [film]` does it into `work/try.glb`); `shape2.py` resets `work/fixed`. Changed the shape? Then choose the turned copies again: empty `work/extra_copies.npy`, `mouth.py`, `seen_back.py list`, `mouth.py`. Checks: `toes.py`, `grip2.py`, `shoulder_measure.py`, `widths.py`, `seen_back.py`; before/after sheets: `panel2_sheets.py`.
After panel 2 the last steps are: `panel3.py` (attack f3-28, wrist wraps, ankles, hem; reads `work/before_panel3/fixed`) -> `mouth.py` -> `skin_tone.py` (sand coloured skin) and `disc_wear.py` (both read `work/before_panel3/maps`) -> `paint.sh glb`. Do not run `shape2/clips2/weights2` again after it.
After panel 3: `rock_rise.py` after `mouth.py` (the rock pushes out of the ground), then `paint.sh glb`.

Far levels (`scripts/reduce/`, settings `levels.json`, work in `work/reduce/`): `shape.py` (collapse over posed frames; rope and wraps are bars from LOD2 on; backs behind open cloth) -> `uv.sh` -> `bk.sh` (own textures; straps from LOD1, cords, brow and teeth from LOD2, side hair at LOD3 are paint) -> `shadow.py` -> `assemble.py`; `rock.py` for the rock; `ready_lods.sh` puts both into `export/` and `ready/`. Checks: `lodview.py` (without the game), `film.sh` + `lodsheet.py`, `switch_sheet.py`, `one_shadow.py` + `shadow_sheet.py`, `holes.py`, `geomgate.py`. The tier mask exists only in the Trim set at every level.

## Donors

- Walking, Jog, Running, Sprint: legs and trunk of one giant of the MM9/LoMM sets (key `walk`, `run`): long rolling stride, trunk forward, heel first. The second giant (`walk_g`) keeps his arms stiff, the troll crouches too low. Arms are swung anew: long, nearly stretched, far to front and back, hands open (sprite `walk_side.png`).
- Attack: no donor lifts from the ground and throws with both arms (three giants and trolls with two attacks each tried on this body; the local humanoid library has only one-handed or standing throws). Keyed by hand after the sprite's eight frames; the troll's two-armed slam gave the timing of hips before chest before arms.
- Hit, Fidget, Death: keyed after the sprite, the donors tried (`hit`, `fall`, `fall_g`) fall sideways or on the face.

## Attack

Sprite: 1.0 s with the contact at 0.75 s. Here: 1.6 s, release at 0.9667 s (ratio 1.29). `Boulder` has scale 1 from 0.233 s (still wholly under the floor) to 0.933 s, STEP keys; it breaks out of the ground at 0.267 s.

The eight questions of `opus_wave/REVIEW_PANEL.md`, 2 A (pictures `review/stopA2/3_attack_side_front.png`, `review/stopA/4a`-`5`):

1. **Reads as a blow?** Yes: a two-handed overhead throw of a boulder. Within half a second he is down on one knee and has torn the rock out of the ground up to the chest (0.10-0.50 s). It fits the body: slow, heavy, both arms.
2. **Wind-up:** rock over and behind the head, furthest back at 0.73 s (0.59 m behind the body's middle, hands level with the crown), chest bent back 33 degrees, elbows bent. Not an arm that goes up in front.
3. **Path:** straight up before the body, over the head, back, and forward over the head in one arc; no hook. From the front it goes from 5 cm on his right in the kneel to 7 cm on his left behind the head and is in the middle from 0.88 s: 1 degree off the victim at the release, 2.2-2.4 m high, 25 degrees downwards.
4. **Rotation:** a rock has no edge; it turns with the hands, no jump in the grip. It comes out of the ground up to 13 degrees askew, his left side first, tips 10 degrees the other way behind the head and is level at the release. Wrists at most 37 degrees back, 34 sideways.
5. **Grip:** palms on both flanks, fingers spread over the edge, from 0.30 s to the release. The right palm is up to 9 mm off its place for two frames (0.63 s). Hand 32 mm in the rock for half a frame while it comes out of the ground (0.28 s), else on the surface.
6. **Weight:** peaks one after the other: hips 0.77 s, hands and rock 0.83 s, chest 0.90 s. The chest is NOT before the hands; it runs on with the follow-through to 71 degrees at 1.10-1.13 s. Weight goes from the right, back leg to the left, front leg. The right shoulder goes back with the rock and comes round after the release, the head follows. Feet stay planted. Back in the stand without a jump at 1.6 s.
7. **Through body, cloth, ground:** forearm 7 mm in the body, rock 17 mm at the left thigh for a frame as he rises (0.38 s), cords 7 mm in the rock. Hide 45 mm in the hip and hair tips 48 mm in the upper back in the bow (1.13 s); neither is seen.
8. **Hands:** open on the way down, closed round the rock, open at the release with the palms to the victim, then fall unevenly, the right one lower.

Donor motion is missing here (see Donors): this clip is keyed by hand.

## Cloth and hair

- `sim.py`: hide, whiskers, back hair and discs swing as chains, then are pushed out of the body. The hide is also tested at edge and triangle middles. Back hair may lift 24 degrees in the gaits and Fidget (it rests on the shoulders), 77 elsewhere. In the attack the back of the hide is drawn to the plumb line until 0.70 s, so it hangs on the calf in the kneel. Its gap must stay above -20 mm: below that the collision switches itself off.
- `rig_mesh.py`: the hide follows the thigh under it (up to .97), so no skin comes through in Standing, Walking, Jog, Running, Sprint.
- `cover.py` turns copies of what is seen from behind, 11,990 triangles at most, what is seen longest first. `backfaces.py` lists what is still seen, `wobble.py` the shaking of hide, hair, whiskers, discs.

## Better than the installed model

One green eye with white under one bushy brow (installed: an old ogre face, ears instead of whiskers); hair as a mass on the shoulders; body without the cracks and holes at the back and hands; two ropes, wrapped wrists, open toes as in the sprite; a real rock-lift from the ground and a throw with the back in it (installed: half a squat, hands lifted before the face, no wind-up behind the head, back upright); hide, hair and discs that move.

## For the lead: regression case

`mm8_cyclops_actor_models_keep_tiers_and_boulder_release` looks for an attachment whose source path contains `mm8_m520_boulder.glb`. The new rock is `mm8_m520_boulder_opus.glb` (the old one stays, the Xeen giant row uses it). Either the test's string or the file name must change at the install. The other conditions hold: node `Boulder` visible at 0.5 s of Attack and not at 0, 1.0 and 1.4 s; the clips Standing, Walking, Running, Attack, Hit, Death, Dead, Fidget exist.
The live rows say `impact: 1.0`; the rock leaves the hands at 0.967 s: the rows get `impact: 0.9667`.

## After STOP B: mouth, belt, softer paint (28 December 2026)

- `mouth.py` works after the freeze: it reads `work/frozen` (never changed) and writes `work/panel/`, which `export.py` reads. It rounds and tightens the belt, drops faces nobody can see, cuts the lips open, builds inner lip, pocket, 16 teeth and tongue, adds `B_Jaw`, `B_LipU`, `B_LipD` and their curves (`KEYS`), and adds turned copies up to 11,990 triangles.
- `hidden.py` finds the faces nobody sees. Order: `ALL=1 ./pl mouth.py`, `LIM=1500 ./pl hidden.py` (about 6 min), `./pl mouth.py`.
- `mouth_paint.py` paints the mouth into the head maps (called by `paint.sh`). Colours: `paint_tune.json` (`calm`, `dark`, `flat`, `pale`).
- `seen_back.py` counts, from the party's eye height, pixels one looks through.
- `tview.py` pictures: set `MAPS=<folder>` to use a GLB's own maps (without it, today's `work/maps` are used, also for an old GLB) and `NOCOPY=1` to leave the turned copies out. A copy lies exactly on its twin and Cycles then shows a hole that neither the mesh nor the game has.
