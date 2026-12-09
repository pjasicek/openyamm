# kr_breakable_actor_claude: the unseen box (Kore lane C, line C-01)

The body of the eleven deck-structure stand-in rows (12570 to 12580: Thin Hedge Panel, Cracked Pier, Ice Block, Wax
Cap, Cracked Silo Wall, Brass Fence Panel, Crust Plate, Hollow Log, Fuel Cell, Side Hatch, Glasshouse Pane). Each
row stands inside a structure, takes the blows and arrows aimed at it, and its kill hook hides the structure (lane
W's `world/breakables.yml`). They retire with engine item W-9 before wave 2 (K-15). Proof P13 (`kr_p1.odm`, patch D)
tests the Thin Hedge Panel; wave 1 uses 12572 and 12580 in Firstleaf's west third.

## What the file is

`scripts/build_box.py` writes `export/kr_breakable_actor.glb` directly as glTF (no Blender, no Meshy, 0 credits):

- one closed box, 1.2 x 1 x 1.2 m, its base at the origin, 12 triangles, on one bone (`Root`);
- one material, `BLEND` with base colour alpha 0: drawn invisibly; the sun-shadow pass skips blended materials
  (`ModelRenderer::renderSunShadows`), so it casts no shadow either;
- clips Standing (1 s, still), Death (one frame at 30 fps: the box collapses to scale 0), Dead (collapsed): a broken
  structure leaves nothing to point at.

Why a box and not "nothing to draw": the game reads three things from a bound model.

| What | Engine | So the box |
| --- | --- | --- |
| Aim height | `actorTargetHeight`: 60 % of the collision height, or of the bound model's height when lower | spans 0 to 1 m and each binding's scale is the row's height: the aim is 60 % up the structure |
| Picking | outdoors the box of the posed geometry (`OutdoorBillboardRenderer`, `ModelInstanceSystem::pickingBounds`), indoors its triangles (`pickRay`) | is about the structure's size: 1.2 times the height across |
| Death | the dying and dead clips | collapses in one frame |

## Binding

`scripts/write_binding.py` writes `binding.yml` from `monsters.yml`: one entry per row whose body is this file,
`scale` = the row's height (lane W's build multiplies it by the row's `size`, 1 on all eleven), clips standing,
walking, hit and fidget on Standing, dying on Death, dead on Dead. No `animation` block (the rows never attack or
cast; Hesper's spawn pod actor is bound the same way).

## Checks

- `check_winding.py`: 0 inverted closed parts (2026-12-05).
- `kr_shared/glb_info.py`: bind pose height 0.0 to 1.0, clips Standing 1.0 s, Death 0.033 s, Dead 1.0 s.
- Installed 2026-12-05 11:44 with `tools/install_model.py --world kore --root output/kore/root` (source
  `assets_source/worlds/kore/models/kr_breakable_actor.glb`, 4,268 bytes; runtime copy cooked into the root).
- Actor validation (`output/kore/bin/openyamm --world kore --headless-validate-actor-models`): waits for lane W's
  package (no Kore monster table yet).
- In game: proof P13 is lane O's run on `kr_p1.odm`. If it fails (the box is not targeted, or shows), the written
  fallback is a plain slab model per kind (ENGINE_WORK.md E-8).

## Rebuild

```sh
python3 level_generation/creatures/kr_breakable_actor_claude/scripts/build_box.py
python3 level_generation/creatures/kr_breakable_actor_claude/scripts/write_binding.py
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py \
    level_generation/creatures/kr_breakable_actor_claude/export/kr_breakable_actor.glb
python3 tools/install_model.py level_generation/creatures/kr_breakable_actor_claude/export/kr_breakable_actor.glb \
    --world kore --root output/kore/root
python3 level_generation/creatures/kr_standins/make_binding.py
```
