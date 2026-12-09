# Kore intended views: D04 The Glasshouse (batch d04)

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
(1) the plan of D04 The Glasshouse, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Glasshouse tile set board: the materials of these rooms
(3) the earlier concept painting d04_glasshouse: keep its palette, light and finish
(4) the earlier concept painting b02_spring_stock: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d04/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d04_v1_potting_hall

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a long low potting room 18 m square and 6.4 m high, looking toward its open door, 5 m wide, at the far end. Plain work benches line both walls, stacked with clay pots, trays and seed boxes; a few large planter urns stand on the floor, each with a small enamel tag tied on. The walls are white and green enamel tile, cracked and stained, with moss in the joints; the floor is wet flagstones. Through the door, bright morning light, the green of palms and white iron glazing. The room is cooler and dimmer than what lies beyond. No people, no creatures, no text.

It must show: Benches and pots along both walls, urns with tags; The door ahead glows with the Palm house's daylight; Enamel tile walls and flagstones.

## d04_v2_palm_house

Camera 2 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the end of a glass palm house 51 m long, 26 m wide and 20 m high at the ridge, looking down its nave. White iron ribs arch overhead with clear glass between; through the glass the pale luminous built sky with faint panel seams, and a small hard white-gold sun disc ahead near the top. Raised beds of palms and ferns stand like islands in a sheet of white mist knee deep across the whole floor, and spray pipes along the ribs hiss. Three huge round hanging baskets of white orchids, 8 m across, swing and tip over the nave, petals pouring down, and from each two pale pink-white orchid mantises, 2 m tall, drop into the mist. An arch at the far end, a door in the right wall. Glass, white iron, enamel tile, wet flagstones. No people, no text.

It must show: Mist stands knee deep over the floor; beds and palms rise out of it; Three baskets tip and mantises drop from them; The sky, its seams and the lamp disc show through the glass roof; The far arch and the door on the right are in view.

## d04_v3_orchid_house

Camera 3 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the entrance of a square orchid house 26 m across and 13 m high. The floor steps down in tiers toward a sunk square floor in the middle, a few steps below, and every tier is a long bench crowded with orchids in white, pale pink and violet, overgrown out of their pots. A few large planter urns stand on the tiers with small enamel tags. Across the sunk floor, a tall shut gate in the far wall, 23 m away. The roof is white iron ribs with frosted panes letting in soft daylight. Enamel tile, wet flagstones, white iron. No people, no creatures, no text.

It must show: Tiers of benches step down round a sunk floor; Orchids fill the tiers; the gate is shut in the far wall; Soft daylight comes from the roof.

## d04_v4_stove_house

Camera 4 on the plan, tilted 14 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing inside an eight-sided glasshouse 38 m across under a domed roof of white iron ribs and glass, 18 m high. Ahead, left and right of the middle, two big banks of white orchids 8 m across, lush and pale. Out of the left bank, still swaying, the Pale Lady lunges: a giant orchid mantis 3.3 m tall, all white and blush pink, with petal-shaped limbs and wing-shields like an orchid flower, raptorial forelegs raised. Petals swirl behind her. Through the dome, the pale built sky with panel seams and a small white-gold sun disc ahead near the top. Wet flagstones, white iron, glass, enamel. No people, no text.

It must show: The Pale Lady lunges out of a swaying orchid bank; Two orchid banks and the glass dome read; The lamp disc shows through the dome ahead.
