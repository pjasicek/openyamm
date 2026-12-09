# Kore intended views: D11 The Byre (batch d11)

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
(1) the plan of D11 The Byre, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Granary tile set board: the materials of these rooms
(3) the earlier concept painting d11_byre: keep its palette, light and finish
(4) the earlier concept painting b03_autumn_stock: keep its palette, light and finish
(5) the earlier concept painting b01_gardeners: keep its palette, light and finish

Generate 3 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d11/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d11_v1_yard_gate

Camera 1 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing just inside the entrance of a byre's gate room, 15 m square and 7.7 m high, looking across it at a great brass gate in the far wall, 13 m away. The gate's two leaves of thick brass bars have been burst open and bent outward toward the viewer by something enormous, twisted on their hinges in an opening 7.7 m wide and 6.4 m high. Through the gate a long aisle runs on 41 m between stall fronts to a dark gate at its far end. The walls are fluted cream ceramic with brass bands going green, the floor tiles under deep scattered straw and blown autumn leaves. Warm amber light through slatted vents high in the walls; small cyan lamps beside the gate. Quiet, the smell of animals. No creatures.

It must show: The brass gate in the far wall, open, its leaves bent toward the camera; The long stall aisle seen through it, receding to a far gate; Straw and leaves on the floor, cream ceramic and brass; The room small next to the aisle beyond: 15 m square, 7.7 m high.

## d11_v2_stalls_open

Camera 2 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing in a long byre aisle, 13 m wide and 41 m long under a 13 m ceiling, looking down it. Open stalls line both sides, each 9 m wide and 6.4 m deep, deep in straw. In this moment four brass stall gates, two on each side, drop open with a clang, and four great bulls with plated bronze hide and lowered horns lunge out into the aisle, straw flying, 13 to 22 m away. At the far end, beside a tall brass release lever and a gate, stand three bone-white tending machines with one cyan eye each, two tall slender bipeds with pole saws and one squat tripod, turning toward the bulls. Fluted cream ceramic walls with brass bands, a plain ceiling, tiled floor under straw and leaves. Warm amber light from high vents. A three-way fight about to start. No people.

It must show: Four stall gates open at once, two a side, bulls coming out of them; the other stalls empty; Bulls with plated bronze hide and lowered horns, about 2.6 m tall, small against the 13 m hall; Three Gardeners by a lever at the far end, the pen's gate beyond them; The aisle reads 41 m long and 13 m wide.

## d11_v3_the_pen

Camera 3 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the gate of a round breeding pen 36 m across under a roof of ceramic panels 15 m high, looking across it. Four thick ceramic pillars 4 m across stand in a ring round the middle, holding up the roof, each with an enamel tag and a cyan lamp at eye height; the two far ones frame the centre. In the middle, 15 m away, stands the boss, the First Bull: an enormous bull 4.2 m tall at its shoulder hump, plated in burnished brass like armour, great curved horns lowered, one hoof scraping the floor, steam at its nostrils. The floor is tile under trampled straw and leaves, gouged by charges. Fluted cream ceramic walls with brass bands going green. Warm amber light from slatted vents under the roof. Tense and still. No people.

It must show: The First Bull in the middle, brass-plated, horns lowered, facing the camera; The two far pillars either side of it, tagged; the room round with a panelled roof; The pen reads 36 m across and 15 m high; Straw on the floor; warm light from a visible source.
