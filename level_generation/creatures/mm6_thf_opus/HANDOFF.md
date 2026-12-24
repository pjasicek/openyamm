# mm6_thf: state

2026-12-24: STOP B reached (all tiers, all levels, private candidate), waiting for the lead's word. UVs are frozen.
Nothing installed. Meshy credits used: 0 of 60. The bench server is off (disk full): `any.sh` runs everything on this PC.

## Where things are

- `work/low.blend` game mesh, `work/high.blend` bake source, `work/rig.npz` + `work/clips.npz` the skinned result,
  `export/mm6_thf_plain.glb` the GLB the gates ran on. `scripts/gates.sh` repeats every check, `scripts/stop_pics2.sh`
  and `scripts/stop_a2.py` the pictures; `scripts/stop_b.py` the sheets `review/stopB_*.png`.
- Order after a change of the mesh: `low.py`, `high.py`, `rig_mesh.py`, `cloak.sh nosim` (about 20 min), `gates.sh`.
  Only hair or face changed: `hair.py` (or `head.py`), `low.py`, `high.py`, `rig_mesh.py`, `rig_update.py`; the cloak stays.
  A single `cloak_fit.py 3 warm` instead of `cloak.sh nosim` leaves the boot and sleeves standing out: only for a quick look.
  After a change of clips, cones or cloth: `cloak.sh sim` (about 25 min; a server job is cut after 30 min, so start the
  gates as a second job). Then read the lines of `cloak_settle.py`; for clips with something left:
  `cloak_settle.py only=Hit,Death rounds=40 step=.35 fit=4` works on from the result with small steps.
- After a change in `clothlib.py` or `hoodlib.py`: `drape.py`, `drape_hood.py` first, then all of the above.

## To do after STOP B

1. The lead's remarks. `scripts/runs.sh` makes the final build and every picture again (`runs.sh films`: only the films).
2. After "install": back up the old model and the old rows into `work/before_install/`, `tools/install_model.py
   export/mm6_thf.glb --world mm6`, rows by `bind.py`, validation, pictures from the installed game, row in
   `astra_prompts/README.md`.
3. Then delete `work/stop_p2/` (frozen data of STOP P2; `trouser_rim.py` reads it).

## Traps found here

- The frozen mesh is `work/frozen/`; `low.py`, `rig_mesh.py`, `cover.py` or a full `cloak.sh fit` would break the UVs.
  One clip can still be done again: `cloak_sim.py <clip>`, `cloak_fit.py 0 nopush only=<clip>`,
  `cloak_settle.py only=<clip>`, then copy `work/clips.npz` to `work/frozen/`.
- The ground of the paint renders is blue; `project.py` takes every blue area as ground, also inside rings and armholes.
- A coarse weave in the brief gives a knitted hood: ask for felt without visible threads.
- `tview.py` still shows a little black between layers .3 mm apart (Cycles shadow rays); judge the undershirt in the game
  with a copy made by `without.py`.
- Actors turn to the camera while a clip plays in a tour: film single frames with `reduce/film.py` (`VIEWS=death|shirt|under`).
- `dagger_out.py` ran once on the frozen clips (key `dagger_out`); do not run it again.

- Donor and library clip names stay in `work/` (git-ignored).
- `cloak_push.py` must not count neck skin, hair, earrings and hood as "standing out": it then pushes without end.
- Do not edit `cloak.sh` or `gates.sh` while a job runs them.
- `proud()` in `lowlib.py` uses the nearest face: on parts with an inner side it pushes the wrong way. The jerkin over the
  shirt is therefore cleared radially in `low.py`.
- The low hood needs its own row at the neck line (`p = 0` in `low.py`), and the front of the collar goes with the chest
  (`rig_mesh.py`): otherwise a black V opens at the throat when the head turns.
- `strip.py` with a small `zoom` height lets the rows overlap; use the default height to judge the cloak.
- `cloak_settle.py`: rays deeper than 46 mm hit other folds or the far side of an open skirt, the push then runs away; big
  steps (.8) swing back and forth in Hit and Death, small ones (.35) converge.
- A full cloth solve of the hood gives a round helmet; the hood is drawn in `hoodlib.py` instead.
- Headwind alone lifts the whole cloak or none of it: the walk needs `trail()` and `bell()` in `cloak_sim.py`.
- `Strand.R2` is short on purpose: longer it touches the mantle in Attack with the head turned to the right.

- `ingame.py --clip` is no use for the thief: he attacks the party at once. Use `reduce/film.py` with frozen frames
  (`VIEWS=Attack|Attack2|AttackRanged|Hit|death|look`; `look` needs the copy made by `look_film.py`).
- Weights under .004 are dropped by the exporter: a script that writes weights must clean them itself (`verify_glb.py`).
- Stepped tracks (daggers shown or hidden) hold their last key: `glblib.key`. Taking the nearest key hid the daggers in film.

## Open after STOP B

- Death frames 20 to 24: vest, strap and left sleeve stand out of the mantle by up to 25 mm in the measure.
- `see_through.py`: 637 of 6.1 million rays (356 at STOP P2). The new ones come from 60 degrees below, through the gap that
  the moved trouser rim leaves; the game has no such view.
- Shadow of LOD3: up to 21 % of the lit surface lies more than 15 mm behind the shadow mesh in the worst pose.
