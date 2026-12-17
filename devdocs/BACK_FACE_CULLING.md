# Back-face culling of BModel and BLV faces

The original MM6-MM8 engines drew every BModel and BLV face from its front side only. Some content relies on it: The
Windling's bulwarks (MM8 Dagger Wound, `out01`, pins 097/098) are two faces back to back in one plane with different
textures, MM6's `CWT*` towers, `Wag_Top*` wagons, docks and boats repeat the pattern on 24 outdoor maps. Drawn from
both sides they z-fight. Ruling Q16 (pins 2026-12-17): a per-world `world.yml` flag restores the original culling.

## world.yml

```yaml
backFaceCulling: original   # original | twins | off (default)
```

- `original`: every eligible face is drawn from its front only (MM6, MM7, MM8).
- `twins`: only faces with a coplanar, opposite-facing, overlapping twin are culled: the hidden side of a back-to-back
  pair. The fallback for a world whose content needs single faces seen from behind.
- `off` (default): both sides, as before (MM9, Xeen, Hesper and studio worlds).

Code never branches on a world id: `GameDataLoader` reads the map's world's mode and sets each face's `backCulled`
once when the map loads (`game/maps/MapBackFaceCulling.cpp`, `game/maps/BackFaceCulling.cpp`). `[debug]
back_face_culling = original|twins|off` overrides every map's mode for one launch (before/after captures):
`./tools/run_game.sh --isolated <name> ... --set debug.back_face_culling=off`.

## What is never culled

- Portals, translucent faces (scene `translucent_faces`, drawn in their own sorted pass), faces without a texture.
- Liquids (drawn by the liquid renderer) and BLV terrain faces (scene `terrain`).
- Faces whose texture has see-through texels (a fence, a grate, a web): their back shows through their gaps. Indoors a
  face the scene lists in `opaque_faces` counts as opaque. Decided with the texture a group binds, so a texture an
  event swaps on decides again.
- Faces invisible at load (they twin nothing and are drawn from both sides if an event shows them).
- Faces whose winding disagrees with the plane normal the map stores (five in MM6-MM8): the original took the front
  from the normal, the GPU takes it from the winding, so culling would hide the side the original showed.

## Rendering

The decision lives in the draw groups, never per frame: the outdoor static groups (`ResolvedBModelDrawGroup`) and the
BLV draw groups (`IndoorFaceDrawGroupKey::backCulled`, part of the batch key) split by it, and the moving or
destructible BModels' per-face draws carry it. Faces wind counter-clockwise seen from their front, so the state is
`BGFX_STATE_CULL_CW` (`game/render/BackFaceCullState.h`); the water and mirror reflections turn every winding over
and cull `CCW`. MM9's BModel-world chunks are not culled (its world is `off`).

## The gate: tools/back_face_culling/survey.py

Before a world turns `original` on, the survey lists, per map, the faces culling would hide that have no coplanar
opposite twin and whose back is visible from reachable space:

```sh
tools/back_face_culling/survey.py --output output/back_face_culling_survey [--world mm6] [--map out01.odm]
```

The game exports each map's faces with its own decisions (`openyamm --headless-export-face-culling <map> <file>`);
Blender (`rays.py`) casts 64 rays over the back hemisphere from sample points half a unit behind every culled face. A
ray opens when it meets a front side 48 units or more away or leaves outdoors toward the sky, and closes on a back
side, under the ground or into a BLV's void; it opens only toward a place the party could stand (a floor's front
below, nothing's back above, which leaves out the inside of pillars and plazas open at the bottom and everything
under the ground); a point is in open space when 90 % of its rays open. The report
(`SURVEY.md`, `report.json`) sorts faces by the area seen from open space and gives a camera behind each
(`tours/<world>_<map>.yml`, an engine screenshot tour); it also lists faces whose winding disagrees with their stored
plane normal (culling would hide their front). If the list shows faces the content needs, that world falls back to
`twins`.

## Survey result and decision (2026-12-17)

All 203 MM6-MM8 maps (42 outdoor, 161 BLV), `output/back_face_culling_survey/`:

- 457,623 faces would be culled; 3,157 are halves of back-to-back pairs (452 outdoors, 2,705 indoors), none of
  them with a see-through texture.
- Without the stand test (`SURVEY_open_space.md`) 841 faces on 100 maps were flagged. The captures at their cameras
  (`compare/`) were all inside closed solids or under the ground: under Steadwick's plaza (7out03), inside a lava
  block (7d26), below the terrain under Kriegspire's temple (outa3).
- With the stand test, 212 faces on 51 maps remain: 40 outdoors, mostly wharf and ship faces seen from under water,
  and 172 in BLVs. The captures of the top entries (`compare_v2/`) show either no change or a camera inside a wall
  block (7d11, 7d26, 7d08). None shows a face the content needs from a place the party reaches.
- The original engines cull every BModel and BLV face seen from behind (OpenEnroth's `BspRenderer` and outdoor
  `OpenGLRenderer` keep that check). The content was built for it.

Decision: `backFaceCulling: original` for MM6, MM7 and MM8. Evidence for pins 097/098 and the MM6 wagons and boats is
in `output/pins_fb/p11_20261217/after/mm6_mm8/q16_compare/`.
