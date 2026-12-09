# Kore intended views: D02 The Cold Stacks (batch d02)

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
(1) the plan of D02 The Cold Stacks, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Rime Alloy tile set board: the materials of these rooms
(3) the earlier concept painting d02_cold_stacks: keep its palette, light and finish
(4) the earlier concept painting b02_spring_stock: keep its palette, light and finish
(5) the earlier concept painting b04_wardens: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d02/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d02_v1_hatch_index_hall

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a small frosted hatch room close to its open door, 5 m wide and 4.5 m high, looking through it into a long cold hall 31 m deep, 26 m wide and 13 m high. Both side walls are drawers from floor to ceiling, hundreds of frosted drawer fronts each glowing faintly from inside, a few marked with small enamel tags. Down the middle stand two rows of three square index towers, 3.8 m wide, rising to the ceiling and covered in drawers too. In the ceiling over the middle of the hall, three large rectangular panels are outlined in thin cyan light. At the far end a console with three lit tags stands before an arch 7.7 m wide, and through the arch glow tall glass tubes. Bone-white alloy, frost, cyan light lines: a filing hall for a world's species. No people, no creatures, no text.

It must show: Towers and drawer walls rise to the ceiling and read as filing; Three ceiling panels framed in cyan, with tags under them, read from the door; The console and the arch to the tubes close the far end.

## d02_v2_tube_gallery

Camera 2 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the end of a long cold gallery 41 m long, 20 m wide and 15 m high, looking down its length. Two rows of tall glass specimen tubes, each on a round alloy plinth, line both walls and recede into the distance, 6.4 m apart, leaving a clear floor 13 m wide down the middle. Five of the tubes are lit from below in cold white-cyan and hold a whole dark creature shape floating in frosted liquid; the others are dim. Frost crusts their caps, and meltwater shines on the floor. At the far end an arch opens onto a further chamber where one larger tube glows. A small door in the right wall. Bone-white alloy, frost, glass, cyan light. Calm and still. No people, no text.

It must show: Two rows of tubes recede to the far arch with a clear floor between; The five lit tubes with whole shapes stand apart from the dim ones; The Thaw bay's tube glows through the far arch.

## d02_v3_thaw_bay

Camera 3 on the plan, tilted 15 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the entrance of an eight-sided chamber 26 m across and 13 m high. In its centre, 10 m ahead, a great glass specimen tube 5 m across on a round plinth has just shattered: curved sheets of glass fly outward, frozen liquid gushes over the plinth in a cloud of frost, and out of it bursts a griffin 2.4 m tall, eagle head and lion body, its feathers patterned like a pheasant's in russet, gold and green, with a stiff fanned tail and a crest, its two great wings flung wide as it rears. Cold white light blazes up from the broken tube's base. The walls round the room are frosted drawers glowing faintly; a door in the far wall. Bone-white alloy, frost, glass. No people, no text.

It must show: The centre tube breaks with shards, meltwater and mist, and the griffin comes out of it; The griffin has two wings, a pheasant-patterned body, a tail fan and a crest; There is open air over the tube for it to rise into.

## d02_v4_archivists_stack

Camera 4 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the entrance of a high archive vault 38 m by 36 m and 18 m high. Four massive free-standing shelf walls, each 15 m long, 7.7 m high and 2.6 m thick, packed with frozen drawers, stand across the floor in a loose grid with lanes 7.7 m wide between them and dark tracks in the floor where they slide. In the far wall, banks of drawers, each crowned by a glowing index lamp with a small tag. A heavy rail runs along the ceiling; at its far end hangs the Archivist: a domed bone-white carriage with one cyan eye and seven jointed arms, each ending in a frosted canister tube, reaching down to the floor, 4.2 m tall over all. Frost, bone-white alloy, verdigris joints, cyan light. No people, no text.

It must show: Four shelf walls stand in the floor with clear lanes between them; Drawer banks with lit, tagged index lamps in the long wall; The Archivist hangs at the rail's east end, arms down to the floor.
