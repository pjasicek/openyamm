# Kore intended views: D05 The Apiary (batch d05)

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
(1) the plan of D05 The Apiary, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Comb tile set board: the materials of these rooms
(3) the earlier concept painting d05_apiary: keep its palette, light and finish
(4) the earlier concept painting b01_gardeners: keep its palette, light and finish
(5) the earlier concept painting b02_spring_stock: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d05/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d05_v1_entrance_cleft

Camera 1 on the plan, tilted 10 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the mouth of a tall narrow cleft inside a giant beehive, 10 m wide, 13 m high and 15 m long, looking along it. Both walls are honeycomb, six-sided cells as big as a chest, some open and dark, many capped with wax and glowing warm amber from within, so the cleft is lit by its own walls. Dark reddish propolis forms ribs where the walls meet the floor and the top. The floor is worn yellow wax. At the far end a door 5 m wide opens onto deeper golden light. Tall and narrow, warm and humming. Wax, comb, propolis. No people, no creatures, no text.

It must show: The cleft reads tall and narrow, its walls of comb; Capped cells glow and light the cleft; The door to the Honey hall glows at the end.

## d05_v2_honey_hall

Camera 2 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the entrance of a long hall inside a giant hive, 38 m long, 28 m wide and 13 m high. Three channels of slow golden honey, 5 m wide, cross the floor from wall to wall, the first just ahead, with broad raised terraces of yellow wax between them. Both side walls are honeycomb, and along them a row of big capped cells glows amber from within, each with a small enamel tag. Thick dark propolis arches frame the far end, where an arch leads on, and a doorway opens in the right wall. Warm golden light, honey gleaming. Wax, comb, propolis, honey. No people, no creatures, no text.

It must show: Three honey channels cross the way between wax terraces; Capped cells glow in the side walls, tagged; The arch to the Brood comb ahead, the Wax works door on the right.

## d05_v3_dance_floor

Camera 3 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the entrance of a round chamber inside a giant hive, 36 m across and 15 m high, its walls glowing honeycomb. Three bronze smoker machines stand on the worn wax floor pouring thick grey smoke. Round them work the tending machines, bone-white with single cyan eyes: two tall slender ones with long pole saws, hovering bell-shaped sprayers, a squat pot-bodied one on three legs and small flying shear-drones, while a swarm of big striped wasp-like pollinators wheels and stings at them through the smoke. Two hanging hives dangle from the ceiling over the floor, each with a small tag beneath. A shut gate in the far wall. Wax, comb, propolis, bronze. No people, no text.

It must show: Smokers pour smoke; Gardeners and pollinators fight round them; Hung hives hang from the ceiling, tagged; The gate to the Royal cell in the far wall.

## d05_v4_royal_cell

Camera 4 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the entrance of a six-sided royal chamber inside a giant hive, 41 m across and 18 m high. Its walls are dark royal comb, and set in each wall is a huge capped brood cell glowing amber from within, with a small tag. A ring of glistening honey 5 m wide runs round the foot of the walls. In the middle, hovering at head height on blurred wings, the Comb Queen: a giant wasp 3.8 m tall, black and gold, with a heavy swollen royal abdomen, armoured forelimbs and a crown of golden wax spikes, her sting lowered. Warm golden light. Wax, comb, propolis, honey. No people, no text.

It must show: The Comb Queen hovers mid-room at head height, crowned; Brood cells glow in the walls behind the honey ring; Six-sided room with the gate in a flat wall.
