# Kore intended views: D07 The Aviary (batch d07)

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
(1) the plan of D07 The Aviary, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Glasshouse tile set board: the materials of these rooms
(3) the earlier concept painting d07_aviary: keep its palette, light and finish

Generate 3 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d07/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d07_v1_wire_gate

Camera 1 on the plan, tilted 15 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up, standing behind a tall cage door of fine wire mesh and white iron, looking through it into a vast glass aviary dome 51 m across and 38 m high. In the middle, 24 m ahead, a thick white column rises to a broad round platform 31 m across and 23 m up, seen from below. Round the dome's wall, 10 m up, runs a gantry walkway with garden decks spilling vines and flowers, and ramps climb to it from the floor. High on the left wall, a small deck with a large valve wheel. Perches and feed bins stand on the floor. The dome is white iron ribs and clear glass, and beyond it the pale built sky with a small white-gold sun disc ahead. No people, no creatures, no text.

It must show: The dome reads huge, the column and the nest platform overhead; The gantry ring with garden decks runs round the wall; The valve deck on the left wall; Sky and lamp through the glass.

## d07_v2_hanging_gardens

Camera 2 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing on a gantry walkway 7.7 m wide that rings the inside of a glass aviary dome 10 m above its floor, looking across the dome. Along the ring, square garden decks overflow with ferns, vines and flowering shrubs. Over the nearest deck on the left hang two big woven nest baskets, rocking and shedding feathers, each with a small tag below. Ahead, a ladder climbs the far wall to a small deck with a large bronze valve wheel. On the right, overhead, the rim of a great round platform on a column, with a ramped bridge climbing to it. Far across, more garden decks. The dome of white iron ribs and clear glass, the pale built sky beyond. No people, no creatures, no text.

It must show: Nest baskets over the first garden deck rock and carry tags; The ladder and the valve deck with its wheel; The nest platform's rim and a bridge overhead.

## d07_v3_nest

Camera 3 on the plan, tilted 14 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing on a broad round platform high inside a glass aviary dome, 31 m across. In its middle, 13 m ahead, a huge nest of woven twigs and straw 10 m across, and rising from it the Sunbird: a phoenix 3.3 m tall of gold and white flame-feathers, wings flung wide, trailing sparks and heat shimmer. Beyond the platform's edge the dome's white iron ribs and clear glass curve over, with sprinkler heads set in the glass above the nest, and through the glass the pale built sky and a small white-gold sun disc ahead. Flagstone platform, white iron, glass, straw. No people, no text.

It must show: The Sunbird rises from the nest in gold-white fire; The platform's edge and the dome's glass beyond; Sprinkler heads over the nest.
