# Kore intended views: R00 The Rind (batch rind_2)

Read `level_generation/projects/web_world2/kore/art/STYLE.md` and apply it to every image.

These images are TARGETS. A level builder reproduces each one in a low-poly first-person RPG engine in the
manner of Might and Magic VI-VIII, from the same camera, and puts the game's frame beside your painting to judge it.
Outdoors the ground is a heightmap terrain with tiled ground textures, cliffs are steep terrain or flat-faced models,
buildings and machines are hand-modelled meshes with flat faces, trees and plants are repeated models and grass cards,
water is a flat surface. Indoors every room is built from flat textured walls, floors and ceilings with props and
decorations; open-air rooms have a sky above their walls. So every image must be BUILDABLE:

- The camera is the game's: a person's eye height (about 1.8 m) unless the item says otherwise, a 60-degree vertical
  field of view on a 3:2 frame (82 degrees across), horizon level unless the item gives a tilt, no fisheye, no wide
  angle distortion. The lower part of the frame is floor or ground the party could step onto.
- Sizes as the item gives them. Big, clear, readable shapes; large flat walkable floors; walls as planes; ceilings at
  their height; repeated parts; materials as large readable areas. Nothing tangled, lacy or finer than a game models.
- Light exactly as the item says: its direction, its colour, its sources. Indoors every light has a source you can
  see (a lamp, a glowing panel, glass with daylight behind it, a channel).
- Clear air: haze only in the far distance, thin low mist only where the item asks for it. No god rays, light shafts,
  lens flares or sparkles.

The attached images, in order:
(1) the plan of R00 The Rind, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Rime Alloy tile set board: the materials of these rooms
(3) the earlier concept painting r04_drift: keep its palette, light and finish
(4) the earlier concept painting s01_sky_rind: keep its palette, light and finish
(5) the earlier concept painting r03_rimeworks: keep its palette, light and finish

Generate 3 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_rind_2/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## rind_v5_drift_thaw

Camera 1 on the plan, tilted 4 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on a field of rough blue ice at night, looking east. 13 m ahead a long ejected canister of bone-white alloy, about 5 m long and half sunk in the ice at a tilt, has just burst open: warm light glows from the seam round its lid, meltwater pours out, a cloud of white mist rolls off, the lid has fallen aside, and two shaggy white Yetis, each 2.5 m tall, are climbing out of it, steaming. Across the ice a dozen more canisters lie half buried at all angles, some cracked, one cased in a block of clear ice. Far ahead, 78 m away, a ridge of ice with a sealed pressure hatch glowing faint cyan, and beside it a gap closed by a sheet of clear ice. Black sky, stars, a green aurora low on the left, blown snow. Blue ice, bone-white alloy, verdigris hinges. No people, no text.

It must show: The opening canister is the focal point: lit seam, meltwater, mist, lid down, two Yetis climbing out; Other canisters lie half sunk all over the ice; one is cased in clear ice; The Cold Stacks' hatch and the ice sheet read far ahead in the east ridge; Mist comes from the canister, not from the whole field.

## rind_v6_rimeworks_foot

Camera 2 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing on a snow-swept court of hull plate at night, looking along a row of colossal radiator fins. Three thin tapering blades of bone-white alloy, each 51 m tall, stand in a line across the court and recede from left to right: the nearest 27 m away at the left edge, the middle one 41 m away with a round pressure hatch 5 m wide in its broad foot, glowing cyan, the third 72 m away. Their edges glow a soft pale green-white along their whole height, and ice glazes their flanks; all three rise out of the top of the frame. Beyond a high wall of ice at the back, more fins stand against a curtain of green aurora. Black sky, stars, snow blowing in a hard wind. Plate floor, blue ice, bone-white alloy. Big simple slabs. No people, no creatures, no text.

It must show: Three fins recede in a row, all rising out of the top of the frame; The middle fin's foot holds the Rimeworks' door, lit cyan; The fins' edges glow and give the court its light; More fins show beyond the north wall against the aurora.

## rind_v7_thaweds_pocket

Camera 3 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on a narrow shore of ice at the edge of a round frozen grotto at night, looking across a pool of dark meltwater 26 m wide. Three flat floes of ice, 5 m across, float on the pool just above the water. In the middle of the pool a huge serpent-like koi, its scales white and orange under a crust of frost, rears 4 m out of the water with jaws open and long fins spread, water streaming off it. Six great icicles hang over the pool from a vault of clear ice above, their points 6 m over the water, each with a small enamel tag hanging under its tip. The far wall of blue ice, 32 m away, holds a ragged hollow in the shape of the creature. Cold light: starlight and a faint green aurora glow through the clear vault; the water is black-green. Blue ice, frost, black water. No people, no text.

It must show: The Thawed rears from the pool's middle; floes and shore read as places to stand; Icicles hang over the water within bow shot, each with a tag under it; The far wall shows the hollow where it was frozen; The water is dark, its surface just below the shore.
