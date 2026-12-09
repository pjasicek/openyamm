# Kore intended views: D08 The Granary (batch d08)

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
(1) the plan of D08 The Granary, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Granary tile set board: the materials of these rooms
(3) the earlier concept painting d08_granary: keep its palette, light and finish
(4) the earlier concept painting l03_granary: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d08/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d08_v1_silo_floor

Camera 1 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing just inside a doorway and looking across the floor of a giant round grain silo. The silo is 31 m across and 26 m high: a twelve-sided wall of fluted cream ceramic with brass bands going green, rising to a plain flat ceiling. Near, a floor of square threshing tiles with chaff and a few blown red leaves. Across the floor, 30 m away, a great drift of golden seed is heaped against the far wall, about 6 m high, smooth and faintly rippled, burying an arched doorway to its top. High in the wall a ring of slatted vents glows with warm amber daylight; two small cyan lamps beside the doors. Dust hangs softly in the air. Mid-key, warm: cream, brass, gold seed. Big simple shapes: a flat floor, a round wall, one drift. No creatures, no machinery on the floor.

It must show: The far wall reads as a round silo wall rising to a visible ceiling edge: 26 m high, not a squat box; A gold seed drift buries the far arch to its top; no opening shows through it; Fluted cream ceramic with brass bands on the wall, a tiled floor with chaff; Warm mid-key light from the high vents and small cyan lamps; no black floor.

## d08_v2_chute_hall

Camera 2 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing in a lane between square pillars and looking down a granary pillar hall 31 m square and 13 m high. Nine square columns of fluted cream ceramic, 4 m thick, stand in three rows 10 m apart; each rises into a brass-banded chute in the plain ceiling. The lanes between them are 6.4 m wide. Square chute mouths 8 m across open in the ceiling over the lane crossings; from each a thin stream of golden seed and chaff sifts down onto a worn brass plate in the floor, and under each mouth's near edge hangs an enamel tag 2.5 m tall, bone white with a verdigris rim and one cyan lamp. At the far end, 30 m away, a tall gate in the end wall. Tiled threshing floor with chaff, a few grain sacks by the columns. Warm amber light from high vents. Calm, dusty, orderly. No creatures.

It must show: Columns in three rows recede to the far wall: at least six columns in frame, the lanes wider than the columns; At least two chute mouths in the ceiling, each with a seed stream, a big hanging tag and a brass plate below; The boss gate at the end of the lane, about 30 m away; A plain ceiling 13 m up with the columns meeting it; no maze walls between the columns.

## d08_v3_dust_loft

Camera 3 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the top of a ramp and looking down a long granary loft, 26 m wide, 36 m long and 13 m high. The air is thick with hanging flour dust: a soft pale-gold haze that greys the far wall 37 m away without hiding it. Six spark lamps hang on short chains from the plain ceiling in two rows: small brass cages each holding a white-gold spark, each with a small enamel tag and a cyan lamp hanging under it; five are in view, the nearest high up. The walls are fluted cream ceramic with brass bands going green, the floor threshing tiles under a dusting of flour. In the left wall, 20 m away, a small door. The lamps' glow is the light, warm and soft. Quiet and dangerous. No creatures, no flames.

It must show: Flour haze fills the room and softens the far wall, but walls, floor and ceiling edges still read; At least five hanging spark lamps, each glowing, each with a hung tag; The loft reads long: the far wall about 37 m away, the ceiling about 13 m up; Light comes from the lamps: no black corners, nothing blown out, no fire.

## d08_v4_mill_room

Camera 4 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the gate of a square mill chamber 38 m across and 18 m high, looking across it. In the middle stands a squat round hub of brass and ceramic, and from it four long arms, heavy beams of verdigris bronze 15 m long, sweep slowly round the room low over the floor, from knee to above head height; the nearest arm's tip passes just in front of the viewer. In the corners are square bays 8 m deep beyond the arms' reach; in the far left bay stands a tall brass brake lever. Right of the hub, 12 m away, stands the boss, the Miller: a squat bone-white machine 4.4 m tall and as wide as a cart, with two huge millstone arms of grey stone on brass axles, one cyan eye, flour dust on its shoulders. Fluted cream ceramic walls with brass bands, a tiled floor worn in a ring by the arms. Warm amber light from high vents. No people.

It must show: The hub in the middle and at least three of the four arms, low over the floor; The Miller right of the hub: squat, two millstone arms, one cyan eye, small against the room; Both far corner bays as recesses, a brake lever in the left one; The room reads 38 m across and 18 m high.
