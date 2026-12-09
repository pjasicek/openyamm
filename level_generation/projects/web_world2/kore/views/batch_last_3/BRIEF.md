# Kore intended views: Lastleaf (batch last_3)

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
(1) the plan of Lastleaf, north up: a diagram, not a picture. Pale shapes are zones, blue is water, the white outline is the deck's wall, white dots are monorail halts, dark squares are doors. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the earlier concept painting d11_byre: keep its palette, light and finish
(3) the earlier concept painting l02_russetwood: keep its palette, light and finish
(4) the earlier concept painting b03_autumn_stock: keep its palette, light and finish
(5) the earlier concept painting l05_sun_rail_tower: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_last_3/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## last_v9_byre

Camera 1 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the southern edge of a grain field and looking south at a long grassy mound against a red forest. Foreground: stubble and the last stalks of gold grain. 60 m ahead: a low fence of brass panels with verdigris, closing a small yard of autumn fruit trees heavy with fruit, and a bronze tap on a post. Behind the yard, 70 m away, a long low mound covered in grass and fallen leaves, with a heavy sealed gate of bone-white ceramic and bronze set into its face. Behind and round it rises a dense forest of red and gold maples and beeches. Low warm light from the right, shadows pointing left. Amber vault and pale ribs above. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 30 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.7 times as long as what casts them.

It must show: the brass fence round a small orchard yard; the long mound with a sealed gate; the red and gold forest behind; stubble in the foreground.

## last_v10_sire_hollow

Camera 2 on the plan, tilted 3 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing just inside a round clearing in a red and gold forest and looking south-east across it. The clearing is 61 m across, its floor deep in fallen red and amber leaves. In its middle, 25 m away, a great gold dragon lies curled asleep, half buried in leaves, 6 m high where its back rises, wings folded, head on its forelegs. A ring of straight trunks, each 2.6 m thick and 8 m apart, stands round the clearing's edge like pillars, crowned with red foliage. Beyond them the dense forest; above the treetops, in haze, the top of a white hull wall. Low gold light from behind and to the right slants between the trunks, and their shadows lie across the leaves like long bars. Amber vault above. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 30 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.7 times as long as what casts them.

It must show: a round clearing ringed by straight trunks; the Sire asleep under leaves in its middle; long trunk shadows across the clearing; the hull wall's top over the far trees.

## last_v11_ride

Camera 3 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a straight ride through a dense autumn forest and looking east along it. The ride is 15 m wide, its floor a thick carpet of red, amber and gold leaves over gently rolling ground, ferns at its edges. Both sides: walls of tall maples and beeches in deep red and gold. Hanging over the ride from high boughs, 4.5 m up, are pale seed pods the size of a barrel, the nearest 20 m ahead. 120 m ahead the ride opens into a small round clearing where one drift of leaves turns in a slow swirl with no wind. Low gold light from behind the camera runs down the ride; the trunks' shadows stripe the leaves. Glimpses of the amber vault between the crowns. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: a straight ride between walls of red and gold trees; pods hanging over the ride; a clearing ahead with a swirling drift; trunk shadows striping the ride's floor.

## last_v12_sun_rail_tower

Camera 4 on the plan, tilted 15 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up 15 degrees, standing on a shaded flagstone forecourt and looking north-west at a slender tower built against a massive wall. Foreground: worn flagstones, dry orchard grass and fallen leaves, a few autumn orchard trees in shade. 65 m away: the tower, a square shaft 18 m wide of bone-white ceramic with rounded edges and thin inlaid lines, ribs of verdigris bronze running up it; at its foot a tall sealed door. The tower climbs past the top of the 31 m wall beside it and on to 71 m, its top near the top of the frame. Its lower part is in the wall's cool blue shadow; above the wall's top its edges catch warm gold light. The wall runs away left and right, its face shaded. Amber vault with faint panel seams. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your left, 30 degrees up; faces turned to the left are sunlit, faces turned to the right in shade; shadows fall to your right, 1.7 times as long as what casts them.

It must show: the tower against the wall with a sealed door at its foot; the tower rising far above the wall's top; the forecourt and the tower's foot in shade, the tower's top lit; orchard trees in the forecourt.
