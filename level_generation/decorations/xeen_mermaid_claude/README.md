# xeen_statue_mermaid: Mirabeth's memorial on D4 (D-201, lane S, 2026-11-27)

A grey stone mermaid seated on a rough rock, her fish tail over the rock's front and curled round its right side with a
two-lobed fluke over its edge, on a low plinth (160 x 160 x 40 of 230) with a plain plaque on the back. No wings; hair
as a cap with strands swept back over the crown and falling down her back. She sits sideways (torso turned 60 degrees),
leans on her left hand and turns her head to the front: the model's front (glTF +Z) is her face, so the map's
`facing`/`turn` is the way she looks and the plaque faces the other way (the land side on D4). No Meshy, no paid
service: decision [D-201](../../../devdocs/xeen/reviews/D201_D207_DECISION.md).

## Recipe (MM7 dec94's, `../mm7_3d/dressing/`, imported read only)

- `scripts/statue_mermaid.py` (Blender 5.2: MPFB2 is installed for 5.2 only, `blender52.sh` runs the snap's kept 5.2
  revision under lane S's Blender lock): the MPFB2 CC0 female from `statue_angel.human()` (Mixamo rig, the arm rest
  refitted to the A-pose mesh), posed with world-space bone operations, baked static; vertices whose strongest Mixamo
  bone is a leg bone are dropped (MPFB's own groups 'body', 'Left' ... are not bones). The tail is a parallel-transported
  tube from inside the pelvis (oval, hip width) to the fluke (`statue_angel.feather` lobes); the rock a noise-displaced
  icosphere with a flattened seat; the plinth and plaque boxes.
- `--stage bake`: `statue_lib.stone_bake` (occlusion, up, box-projected Poly Haven `rock_surface` grain) on the body's
  own UVs; `scripts/compose.py body` runs dec94's `statue_compose` with dec94's own sprite stone ramp pulled to grey
  (30 % of its colour kept); `compose.py tail` makes a tileable carved-scale stone (normal map from the scale relief).
- Build: per-part COLOR_0 tint (occlusion x target) at dec94's outdoor gain (0.88, 0.85, 0.8): body 100/98/94, tail
  98/96/92, hair 88/86/82, rock 90/88/84, plinth 108/106/102, plaque 118/116/110 before the gain. COLOR_0 is drawn by
  placed decorations only; the debug `model spawn` path shows the untinted (paler) textures.
- LODs: LOD0 4,695 / LOD1 2,210 (the body decimated to 3,000 / 1,150 on its UV seams, coarser tail, hair and rock)
  / LOD2 721 / LOD3 396 (`statue_lib.decimate_pieces` of LOD1, 16 pieces). Textures: body 1024 (unique), tail 512,
  shared CC0 stone tiles 512: no cook sidecar needed.
- `scripts/finish.py [--install]`: opaque single-sided materials, `tools/link_static_model_lods.py`, checks (one mesh
  node, 4 levels within [6000, 2600, 800, 420], COLOR_0 everywhere, base on the ground, `check_winding.py` 0 inverted),
  then `tools/install_model.py --world xeen --name xeen_deco_statue_mermaid.glb`.

```sh
D=level_generation/decorations/xeen_mermaid_claude
tools/heavy.sh 16 $D/blender52.sh -b --factory-startup --python $D/scripts/statue_mermaid.py -- --preview     # review/pose/
tools/heavy.sh 16 $D/blender52.sh -b --factory-startup --python $D/scripts/statue_mermaid.py -- --stage bake
python3 $D/scripts/compose.py body && python3 $D/scripts/compose.py tail
tools/heavy.sh 16 $D/blender52.sh -b --factory-startup --python $D/scripts/statue_mermaid.py                   # work/mermaid_export.glb
python3 $D/scripts/finish.py --install
```

## Row and binding

- `worlds/xeen/models/decoration_data.txt` row 4070 `xeen_statue_mermaid`, hint "statue", radius 64, height 230,
  sprite 27070 (`rendering/sprite_frame_data_world_decorations.yml`, a `pending` stub).
- `worlds/xeen/models/decorations.yml` (outdoor): height 230 (LOD0 bounds 1.535 m), `yaw: facing`, `yaw_offset:
  -1.570796327`. Origin: the plinth's bottom centre; place z = the ground.
- D4 (`level_generation/projects/xeen/d4/gen.py`): `thing:mirabeth` at (95, 76), `turn: toward_lake(...)` = -173 (the
  centroid of the lake within 4 cells: her point has water from south round to north; the nearest edge, 141, lies along
  the point's side). Seen placed from a scratch build of D4 (`output/xeen_fb/p7_models/mermaid/placed2/`).

## Limits

- The figure is a nude MPFB body like dec94; the face and hands are the base mesh's, carved only by the bake.
- The fluke lobes are flat slabs and read thin edge-on; the scales are a texture and normal map, not geometry.
- The tail's root overlaps the pelvis (a statue seam, hidden from the usual views).
