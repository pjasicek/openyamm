# Kore intended views: Firstleaf (batch first_2)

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
(1) the plan of Firstleaf, north up: a diagram, not a picture. Pale shapes are zones, blue is water, the white outline is the deck's wall, white dots are monorail halts, dark squares are doors. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the earlier concept painting f04_apiary: keep its palette, light and finish
(3) the earlier concept painting t04_comb: keep its palette, light and finish
(4) the earlier concept painting f02_river_meads: keep its palette, light and finish
(5) the earlier concept painting p03_station: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_first_2/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## first_v5_apiary

Camera 1 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a straight aisle of an old orchard and looking north along it. Both sides: rows of blossom trees 13 m apart, pink and white, petals carpeting the grass; the grid is strict but feral, a few trees fallen out of line. From some boughs 5 m up hang pale papery hive pods. At the end of the aisle, 90 m away, three tall comb spires stand in a clearing: tapering bone-white ceramic towers 36 m tall built of hexagonal cells, honey-gold at the seams, the middle one with an arched door at its foot. Behind them the white hull wall, its top lower than the spires', and the vault above with faint panel seams and pale ribs. Morning light from the right, shadows falling left across the aisle. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: a straight orchard aisle leading the eye north; three comb spires at the aisle's end, the middle one with a door; hive pods hanging from boughs; the wall's top lower than the spires.

## first_v6_tree_halt

Camera 2 on the plan, tilted 10 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted 10 degrees up, standing in a riverside meadow and looking north-north-east at a colossal tree. Right foreground, 33 m away: a round planting bed of bone-white ceramic with a folded verdigris bronze arm and a small white lamp. Ahead, 40 m away: a small rail halt, a flagstone platform 15 m long under a curved white canopy, with a cyan signal lamp and a bronze handcar; a thin rail beam leaves it on slender pylons 8 m tall. Behind the halt a green hill rises, and on its top, 100 m away, stands the First Tree: a trunk 20 m thick and 41 m tall, grey-green bark streaked with moss, roots spreading over the hill, and a vast crown of spring leaves and white blossom rising 64 m over the hilltop and filling the top of the frame. Pale ribs and vault behind. Morning light from the right. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: a Cradle in the right foreground; the halt with canopy, signal lamp and handcar, the rail leaving it on pylons; the First Tree on its hill behind, its crown filling the top of the frame; the tree far thicker and taller than the halt.

## first_v7_heartwood_door

Camera 3 on the plan, tilted 18 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up 18 degrees, standing at the foot of a round grassy hill and looking north up at a colossal tree. Foreground: flower meadow and moss climbing the slope; long roots as thick as a person break the turf and run down toward the camera. Upper middle, 60 m away and above the camera: the base of the trunk, 20 m thick, grey-green bark with moss and lichen; between two huge roots a tall pointed doorway framed in pale ceramic and verdigris bronze, dark inside, and a small bronze tap beside it. The trunk rises 41 m and spreads into a vast crown of fresh leaves and white blossom that fills the top of the frame. Morning light from the right: the right side of the trunk bright, the doorway in half shade. A few petals in the air.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: the door between two roots, above the eye, facing the camera; the trunk 20 m thick in the middle of the frame; the crown across the top of the frame; roots running down the slope toward the camera.

## first_v8_white_hart

Camera 4 on the plan, tilted 3 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a riverside meadow and looking north-east across a broad flat clearing. Foreground: flower meadow with blue and pink spikes. A pale trodden herd road enters from the left and runs off to the right. 55 m ahead begins a flat open square of short grass, 41 m across, with no tree on it; on it stands a great white stag, 2.6 m tall, wide pale antlers hung with blossom, alert and facing the camera. Behind it a still river pool with reeds, and drooping willows on its banks. Far off, a thin rail beam on pylons crosses the meadows; left, a small rail halt, and beyond it the colossal First Tree on its hill, its crown cut by the left edge. Vault and pale ribs above. Morning light from the right, shadows to the left. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands ahead, 40 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.2 times as long as what casts them.

It must show: a flat treeless square with the herd road through it; the White Hart standing on it; willows on the river's banks behind; the First Tree far off at the left.
