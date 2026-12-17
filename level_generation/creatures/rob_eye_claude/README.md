# rob_eye: Rise of Baa Eye A, B, C (763-765), V of MM9's Eye mm9_eye (lane L5, 2026-12-11)

## F4 repairs and verification

The original v3 files remain in `export/pre_f4/`. Rebuild from the locked masters with
`scripts/build_lod0_eye.sh v2`, then `scripts/build_runtime_eye.sh` for `rob_eye_a` and `rob_eye`.
The F4 script fills A’s removed stalk sockets with curved surfaces and matching brain folds.
`splice_eye.py` projects the tentacle rims into the head, pulls the front pair behind the moving
jaw, restores tissue detail beside the right eye and seats the open B/C stalk ends inside their eyes.
The ends move with their own eyeball joints. The upper stalk root also extends into the brain.

`scripts/run_checks_eye.sh f4` recorded the checks in `work/checks_f4.log`. `scripts/check_joins.py`
compares all 14 clips, the joints and inverse binds to the two pre-F4 exports. All matched.
Each file had 80 rim vertices over 879 poses at 30 fps. None emerged and the minimum depth
was 4.89 mm. The five open stalk ends on B/C sit 17.45–36.46 mm inside the eyeballs.
Of 303 A and 270 B/C crown face centres none had all RGB channels above 200. The white highlight
in the pitched view comes from lighting. Death and Dead still reach −3 mm to +8 mm relative to
the floor. All four colour levels on both bodies passed the UV audit with zero escaping faces.

| File | Triangles at LOD0 / 1 / 2 / 3 | Coverage on 2K | Density p10 / p50 / p90 | Spread | Fragment area | Stretch p90 |
|---|---|---|---|---|---|---|
| A | 5,297 / 2,647 / 1,324 / 662 | 60.3% | 1263 / 1355 / 1414 | 1.12 | 0.5% | 1.29 |
| B/C | 7,099 / 3,549 / 1,774 / 887 | 73.1% | 1416 / 1549 / 1643 | 1.16 | 0.0% | 1.26 |

The coordinator accepted A’s existing atlas exception. Removing its stalks leaves the locked
layout below 65% even after the new caps raise coverage from 59.3% to 60.3%. Retaining that
layout preserves the original painted detail without another resampling pass.
The accepted far reductions are r25_12 in runs `rob_eye_a_20261212_221806` and
`rob_eye_20261212_221941`. The candidate viewer completed all 42 switches.
The before/after plates are in `rise_of_baa/audit_20261212/eye/fix_f4/`. No further Meshy jobs.

### Installed 2026-12-12

`rise_of_baa/scripts/install_batch.sh` ran `tools/install_model.py --engine`, checked winding and source
identity, cooked Android and verified the desktop and Android cooks. Validation across all worlds
reported 1382 descriptors on 420 models, 0 refused. The viewer rebuilt from installed sources completed 42 clip
switches without a failure. The composite check passed. Receipts in `rob_eye_claude/work/install_batch.BxetDvGo/`.

| Model | Export and installed source SHA256 | Desktop SHA256 |
|---|---|---|
| `rob_eye_a.glb` | `44ba680f7d3e271fd9401608b36ee1f2c3668e5eb511e83904da40b52dd0fc09` | `f48387c0d6e3f8e0e729f96f461204cf3ee2dc7af58de30d3bb7d7237ce01316` |
| `rob_eye.glb` | `cd913e2eb69a5f98f90c1e3c6831a54bd07c4f794e631efd1dbf1f96aceb7883` | `645de511ce4e134ab74925538f414348dac03f26ffb83ac23ac23930089c00ae` |

The Rise of Baa bindings are still drafts. Earlier builds are recorded below.

## Earlier build history

Lease `engine:rob_eye`, owner rob_L5 (`work/lease.txt`). Masters passed the reviewers 2026-12-11 (`references_hd/`).
Base: installed `assets_source/worlds/mm9/models/mm9_eye.glb`, copied to `work/base/mm9_eye.glb` (MM9's
EVILEYETERROR skeleton, 74 joints with 8 legs and 5 eyestalks; clips Standing, Walking, Running, AttackMelee,
AttackRanged, Hit, Death, Dead, Fidget, Taunt, Search, AttackMelee2, Hit2, Death2).

## Coordinator notes acted on

- Clear alpha < 16 and zero RGB under it before every upload (`scripts/clean_upload.py`).
- Soften the pattern in the grade; C's inner tip colours take the front's.
- A's tips hooking down are acceptable (noted).

## Jobs (Meshy, 20 credits)

| Job | Kind | Credits | Result |
|---|---|---|---|
| `body_a_v1` | 4K retexture of the new body without stalks, tier A views | 10 | `textures/rob_eye_a_*` |
| `body_c_v1` | 4K retexture of the new body with stalks, tier C views | 10 | `textures/rob_eye_c_*`; tier B is C's paint with a region mask and ramps (`textures/rob_eye_b.json`) |

## Runtime candidate v3 (2026-12-11, not installed)

Two files, because tier A has no eyestalks and the LOD and shadow tools take opaque geometry only:
- `export/rob_eye_a.glb` (tier A, variant `eye_a`): `splice_eye.py mode=a` removes the stalk faces and caps the two
  sockets they leave on the head (a fan per opening, one interior head UV, so the cap is a plain skin patch).
  LOD triangles 5,147 / 2,573 / 1,266 / 633; atlas 59.3 %, stretch p90 1.15; ladder run `rob_eye_a_20261211_123100`.
- `export/rob_eye.glb` (tiers B and C, variants `eye_b`, `eye_c`): every face; LOD triangles 7,099 / 3,549 / 1,762 /
  882; atlas 73.1 %, stretch p90 1.16; ladder run `rob_eye_20261211_110454`.

Chain (`scripts/build_lod0_eye.sh`, `scripts/build_runtime_eye.sh <stem>`): splice (base clips byte for byte, the
tentacles on 40 new joints with keys per clip from `tentacle_motion.py`/`tentacle_keys.py`) -> prepare_actor_glb ->
LOD1 seam loop (0 escaping faces) -> shadow LODs -> ladder `c0.2499/0.1249` (step c25_12) -> tier mappings on every LOD
-> winding 0 on both files.

Checks (`scripts/run_checks_eye.sh v3`, `work/checks_v3.log`; the shared humanoid gates do not apply to a floating eye):
- reduction_uv_audit: no escaping faces on any LOD of either file.
- Lowest points: Death and Dead lie on the floor (-3 mm to +8 mm); in the hovering clips the tentacle tips stay 0.5-1.7
  m up (the base's legs hang to 0.43 m: the new tentacles are shorter, the eye floats at the base's height).
- Death: the largest per-frame joint step is 74.7 degrees; 88 body-in-body triangle pairs (base 133).
- Viewer `review/viewer/index.html` (models a, b, c with the variants resolved and B's ramps baked by
  `scripts/viewer_bake.py`; check_viewer 42 switches, 0 failed); shots `review/sheet_a_v3.png`, `sheet_b_v2.png`,
  `sheet_c_v2.png`.

Draft binding: `work/binding_draft.yml`, also block "L5 eye" in `rise_of_baa/bindings_draft.yml` (descriptors Eye of
Baa A/B/C, monsters 763-765, height 154, radius 82; the MM9 Eye's animation, sockets, events and script clips).

At v3, A’s tentacle tips hooked down, B had six stalks and A’s capped sockets were plain skin patches.

## Height and binding scale (2026-12-11)

The coordinator asked for the scale from the measured height, so the figure is 154 game units tall as Maestro's MonList
row (game units = scale x model units, as the Imp's binding). `scripts/measure_height.py <glb> Standing` (LOD0, 30 fps,
the clip's mean):

| File | Top above the floor | Lowest point | Figure extent |
|---|---|---|---|
| `rob_eye_a.glb` (A, no stalks: the brain dome) | 3.294 | 1.551 | 1.743 |
| `rob_eye.glb` (B, C: the stalk tips) | 3.628 | 1.551 | 2.077 |
| base `mm9_eye.glb` | 3.628 | 0.595 | 3.033 |

Maestro's eye hangs its tentacles to about the floor, so his 154 is floor to top. Scale = 154 / 3.294 = **46.75**
for all three tiers (one size): the dome's top 154 units up, B and C's stalks to 170, the tentacle tips hovering 73
units above the floor (shorter than Maestro's; accepted). The MM9 Eye's scale 100 is for the MM9 world.
`scripts/set_binding_scale.py` wrote it into both binding files.

Sheet cameras: AttackMelee (lunges down, y 0.5-2.7 at 0.5 s) and Hit (thrown up, y 2.0-4.2 at 0.4 s) left the
creature partly out of shot; `scripts/make_viewer.py` has two wider sheet focuses for them (`shoulders`, `skirt`,
used by `scripts/shots_v2.sh`). Model unchanged. Sheets `review/sheet_{a,b,c}_v3.png`.

## Installed (2026-12-11, v3)

Coordinator: "install rob_eye (both files)": the reading against xm1013-1015 is right (brain dome, central eye, toothy
mouth, no stalks on A, stalks on B and C, tier colours). Accepted: Maestro's tentacles are longer and hang to about
floor level; ours float shorter. Installed with `scripts/install_eye.sh` (log `work/install.log`):
`tools/install_model.py --engine` for `export/rob_eye_a.glb` and `export/rob_eye.glb` ->
`assets_source/engine/models/`, actor-model validation, composite row `work/row.json` (tier A names its own stem)
published, review viewer rebuilt from the engine copies, check_viewer and check_composite
(`review/gates/check_composite_install.json`, exit 0; check_viewer 42 switches, 0 failed; validation 1378 descriptors,
0 refused; sha256 rob_eye_a 66ed36ef..., rob_eye eb717373..., equal to the exports); lease `engine:rob_eye` released. Never re-export from the installed
files.
