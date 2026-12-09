# kr_decanting_bank_actor_claude: the Decanting Bank (Kore lane C, line C-20)

Rows 12350-12359 (Firstleaf) and 12510-12521 (Lastleaf), descriptors `KR Decanting Bank 1` to `22`, 152 x 260: a
prop-actor (stationary monster row), the nursery cabinet of b02/p04: bone-white ceramic, verdigris trims, six domed
amber-lit windows with a sleeping young creature behind each, a cyan eye between the rows, cyan side lights. Built in
Blender on Kore's rigid route (the Hung Hive's prop-actor template); Meshy only paints.

## Route (all re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| Build, rig, clips | `kr_shared/bl.sh kr_decanting_bank_actor_claude build_bank.py bank_v3` | `work/bank_v3/` (3,704 triangles; v3 sets the eye proud of the shelf, v2 hid it) |
| HD masters (paint-overs of the clay) | `kr_shared/codex_masters.sh`, `references_hd/CODEX_BRIEF.md` | `references_hd/00..04`, `selected_views_review.png` |
| Layout | `bl.sh ... layout.py bank_v3 layout_v1`, `kr_shared/freeze_layout.py` | layout_v1 PASS: atlas 79.7 %, spread 1.11, fragments 0 %, stretch p90 1.30 (paid, never re-run) |
| Paint (10) | `meshy_job.py ... kr_bank_retex_v1 retexture requests/retexture_v1.json 10 ...` | `meshy/kr_bank_retex_v1/` |
| AO, compose | `bl.sh ... bake_ao.py layout_v1`, `scripts/compose.py layout_v1 kr_bank_retex_v1` | `textures/` (+ `emission.png`, the windows' light) |
| Runtime | `scripts/runtime.sh layout_v1` (export, LODs, skins, cyan eye and lights, amber windows, winding, binding) | `export/kr_decanting_bank_actor.glb`, `binding.yml` |

Chains: `output/kore/C/bank_chain.sh` (paint to install), `bank_runtime2.log` (the rebuild after the region fix).

## Rig, clips, binding

Bones Root, Body, Lid_1..6 (each window's dome, hinged at its foot). Clips: Standing 3.0 s, `Decant` 2.5 s (the lids
drop open from 0.15 s, lie open 0.7-1.75 s, close by 2.5 s; `script_clips: {decant: Decant}` for `Kore.bankDecant`),
Hit 0.5 s, Death 1.29 s, Dead. Sockets: `Socket_Tag` (lane P's `kr_fault_tag.glb`, node scale 1/260), `Socket_Eye`.
Skins `kr_bank_firstleaf` (1-10) and `kr_bank_lastleaf` (11-22), palette families `banks1`-`banks3`.

## Texture

Regions (`compose.py`): glass = the Lid bones' faces (8 %); fittings = the bronze texels by hue (35 %); shell = the
rest (55 %). The first rule (cream by a 25-texel window) gave the narrow ceramic between the windows to the fittings
(61 %) and was replaced before the reinstall. The tops of the cabinet and crown, which no master shows, came out dark
brown in the paint; they sit above eye height.

## Checks (stint 7)

Winding 0; installed with lane E's cooker; stand-ins regenerated (the Gargoyle stand-ins gone); `build.py`; actor
validation 174 descriptors on 39 models, 0 refused (`output/kore/C/validate_actors_s7_2.log`).
