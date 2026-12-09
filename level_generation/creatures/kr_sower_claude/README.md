# kr_sower_claude: the Sower (Kore lane C, line C-14)

Rows 12030-12032 (Sower, Broadcast Sower, Drill Sower; 70 x 170, C x 1.1) and the Lastleaf rows 12090-12092 (skins B,
C, C): a Gardener tripod with a seed bowl (b01). Built in Blender on Kore's rigid route (`kr_shared/rigid.py`, the
Pruner's template): nine bones, a three-legged wave gait on two-bone IK, the bowl flinging a KRSeedPod.

## The route (all scripts re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| Build | `kr_shared/bl.sh kr_sower_claude build_sower.py <version>` | `work/<version>/` (rigged.blend, clay views, clip frames, report.json) |
| HD masters | Codex paint-overs of `work/sower_v2/clay_*.png` | `references_hd/00..04_*.png`, `selected_views_review.png` |
| UV layout | `bl.sh kr_sower_claude layout.py sower_v2 layout_v1` (cut_closed, sample_small 24), `kr_shared/freeze_layout.py` | `work/layout_v1/` |
| Paint (paid 10, never re-run) | `kr_shared/meshy_job.py ... kr_sower_retex_v1 retexture requests/retexture_v1.json 10` | `meshy/kr_sower_retex_v1/` |
| AO, compose | `bl.sh kr_sower_claude bake_ao.py layout_v1`, `scripts/compose.py layout_v1 kr_sower_retex_v1` | `textures/` |
| Clips into the layout | `bl.sh kr_sower_claude build_sower.py sower_v3`, `bl.sh kr_sower_claude swap_clips.py layout_v1 sower_v3` | v3's clips (actions and NLA tracks) in `work/layout_v1/rigged.blend` |
| Export, runtime | `bl.sh kr_sower_claude export.py layout_v1`, `scripts/runtime.sh layout_v1` | `export/kr_sower.glb`, `binding.yml` |

The chain from v3 to the export is `output/kore/C/sower_chain.sh`.

## Versions

sower_v1 had spindly legs beside b01's plates; sower_v2 (the masters, the layout, the paint) thickens the plates and
balls; sower_v3 keeps v2's geometry and lengthens the gait for the row's speeds: v2's Walking (1.2 s, 0.33 a cycle)
would have played 3.6 times too fast at speed 160 (scale 165) and skated; v3's Walking 0.583 s travels 0.51 and
Running 0.458 s travels 0.60, about 1.1 and 1.45 times at 160 and 320 (gait_rate [0.8, 1.5]).

## Texture

`layout_v1` (paid, never re-run): atlas 78.2 %, spread 1.27, 40 islands, fragments 0.0 %, stretch p90 1.19; 3,046
triangles laid out, the lens (Sower_Eye, emissive) collapsed. Paint `kr_sower_retex_v1`: cream crackled ceramic,
verdigris fittings, fern moss, brown seeds and soil in the bowl. `compose.py` regions (palette family `sowers`): moss
by hue, the seeds and soil left out of every region (they keep their paint in all tiers), shell by a 25-texel cream
window, the rest fittings: shell 45 %, fittings 32 %, moss 2 %. Base 2K graded once, ORM, normal, mask 1K, gutter fill
last.

## Binding (scripts/write_binding.py)

Scale 165.0 for the row's 170 (bind height 1.03), strides 0.51 / 0.60, Attack's release 0.60 s at `Socket_Bowl`
(KRSeedPod; also the melee impact), cast Attack, eye glow at `Socket_Eye`. Death 1.29 s.

## Checks (C.md section 7), 2026-12-05 stint 6

- LODs from `lods.py` (50 / 25 / 12 %), winding 0; installed (`--root output/kore/root`), six bindings merged by
  `build.py`; actor validation 174 descriptors on 36 models, 0 refused (`output/kore/C/validate_actors_s6_3.log`).
- Floor (`kr_shared/floor_audit.py`): six bindings ok (stand, walk, living and corpse at 0).
- Detached parts (`output/kore/C/audits/kr_sower_detached.md`, threshold 4 mm): the bowl leaves its collar as it
  tips over in Death (the designed spill, 12 poses), and the underside works, sunk into the ball, measure an 8.5 mm
  vertex gap in every pose though the shapes interpenetrate (one bone: it never moves off the ball); nothing else is
  flagged.
- Viewer `review/viewer/`: three skins, eight clips, 24 switches, no console error; shots read (`review/shots/sheet.png`).
- In game (`kr_shared/lineup.py run sower`, kr_p1 station B): `output/kore/review/C/lineup_sower.png`: the three
  tiers (bone and verdigris, ochre and dark bronze, slate and gilt) standing, walking, flinging, hit and dead.
