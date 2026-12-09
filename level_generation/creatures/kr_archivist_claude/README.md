# kr_archivist_claude: the Archivist (Kore lane C, line C-10)

Row 12121 The Archivist (D02 boss, 160 x 420, stationary): a hanging filing machine of the Ancients (b04): a bone-white
ceramic dome with one cyan eye, a lantern neck under a hanger rod up to the rail, a bronze hub and seven two-segment
arms that each hold a glass seed tube. It stands on the floor at the rail's east end of D02 room 8, the hanger rising
from its trolley to the rail's underside at 1,536 (lane D's answer, 2026-12-05 18:0x). Built in Blender on Kore's rigid
route (`kr_shared/rigid.py`), Meshy only paints.

## The route (all scripts re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| Build, rig, clips | `kr_shared/bl.sh kr_archivist_claude build_archivist.py archivist_v1` | `work/archivist_v1/` (6,140 triangles, clay views, clip frames) |
| HD masters (paint-overs of the clay) | `kr_shared/codex_masters.sh` with `references_hd/CODEX_BRIEF.md` | `references_hd/00..04_*.png`, `selected_views_review.png` |
| UV layout | `bl.sh kr_archivist_claude layout.py archivist_v1 layout_v1`, `kr_shared/freeze_layout.py` | `work/layout_v1/` (paid, never re-run) |
| Paint (10) | `kr_shared/meshy_job.py ... kr_archivist_retex_v1 retexture requests/retexture_v1.json 10 ...` | `meshy/kr_archivist_retex_v1/` |
| AO, compose | `bl.sh ... bake_ao.py layout_v1`, `scripts/compose.py layout_v1 kr_archivist_retex_v1` | `textures/` |
| Runtime | `scripts/runtime.sh layout_v1` (export with clips, prepare, LODs, skin, eye, winding, binding) | `export/kr_archivist.glb`, `binding.yml` |

The chain from AO to the install is `output/kore/C/archivist_chain.sh`.

## Rig and clips (scripts/build_archivist.py)

Bones: Root, Turn (the traverse, 60 degrees a second by the row's tactics), per arm Arm_k, Fore_k, Tube_k (k 0-6).
Materials: Archivist_Body (painted), Archivist_Eye (signal cyan, self-lit, a slow 6 % pulse), Archivist_Mast (the hanger
rod, flat verdigris bronze, unpainted). Sockets: Socket_Eye (the Ice Bolt's launch and glow), Socket_Launch (the front
tube: the cold canister). Clips (24 fps): Standing 3.0, Fidget, Attack (the canister leaves at 0.708 s), Cast (the Ice
Bolt at 0.75 s), Hit, Death 1.29 s (its own), Dead.

## Texture

Masters gated 2026-12-05 19:0x (the first Codex run lost its prompt; `kr_shared/codex_masters.sh` now launches master
runs). `layout_v1`: atlas 69.4 %, spread 1.15, 120 islands, fragments 0 %, stretch p90 1.20 (PASS). Paint
`kr_archivist_retex_v1` (meshy-7 4K PBR on the four paint-over masters). `compose.py` (palette family
`great_machines`): the glass tubes, the seeds and the moss keep their paint in the skin; shell 11 % (the glazed dome),
fittings 56 % (hub, arms, joints, caps, lantern neck). Skin `kr_archivist`.

## Checks (C.md section 7), 2026-12-05 stint 7

- LODs 6,140 / 3,070 / 1,534 / 710; winding 0; installed into `output/kore/root` with lane E's cooker; stand-ins
  regenerated (the Robot A stand-in gone); `build.py`; actor validation 174 descriptors on 38 models, 0 refused
  (`output/kore/C/validate_actors_s7_1.log`).
