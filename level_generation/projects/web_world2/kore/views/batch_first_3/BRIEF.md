# Kore intended views: Firstleaf (batch first_3)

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
(2) the earlier concept painting f05_lilymere: keep its palette, light and finish
(3) the earlier concept painting d07_aviary: keep its palette, light and finish
(4) the earlier concept painting b02_spring_stock: keep its palette, light and finish
(5) the earlier concept painting f06_season_lock: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_first_3/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## first_v9_lilymere

Camera 1 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on the muddy west shore of a broad shallow lake and looking east across it. Foreground: reeds, lily pads and mud bank; calm shallow water. Right of centre, 80 m out in the lake: a giant turtle the size of a small hill, 10 m across and 7 m tall, its domed shell grown over with moss and reeds and a young tree, a bone-white canister fixed on top; it grazes with its head low. Straight ahead across the water, 160 m away: a low mossy bluff 8 m above the lake carrying a sealed dome of white iron ribs and fogged glass, 51 m across and 38 m high. Left, on the north shore 140 m away: a small rail halt with a canopy and two round planting beds. Beyond the dome, a lower and thicker hull wall in its own shadow. Morning light from ahead and above: glare on the water, the dome rimmed with light.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands ahead, 40 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.2 times as long as what casts them.

It must show: the lake wide and shallow from the west shore; the Islandback in the water with a canister on its shell; the glass dome on its bluff across the lake; the Lakeside halt and its beds on the left shore; the Season Lock wall behind the dome, in shadow.

## first_v10_season_lock

Camera 2 on the plan, tilted 15 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up 15 degrees, standing at the head of a paved avenue and looking east at a massive dividing wall. An avenue of tall narrow cypresses leads straight to it over flagstones and clover. 90 m away: the Season Lock wall, 31 m tall and very thick, bone-white ceramic with verdigris fittings, its whole face in cool shadow; in its middle a shut gate 20 m wide and 20 m tall of heavy bronze leaves; right of it a shallow stream runs out through a low sluice arch. Left of the avenue, 60 m off: a small rail halt with a canopy and a round planting bed beside it. Above the wall the lamp: a small hard white-gold disc on a thin bright rail, the one bright point in a pale blue vault with faint panel seams and pale ribs. Shadows fall toward the camera.

The lamp IS in this frame, about 50 % from the left edge and 10 % from the top: a small hard white-gold disc on a thin bright rail running level across the sky. Light: the deck's lamp stands ahead, 40 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.2 times as long as what casts them.

It must show: the lamp disc in frame straight above the gate; the gate shut in the middle of the lower, thicker wall; the wall's face in shadow, the avenue in sun; the Lock halt and its Cradle left of the avenue; the stream leaving through the sluice.

## first_v11_parterre

Camera 3 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in the mouth of a hedge maze and looking north along a straight gravel walk. Both sides: clipped dark-green hedges 3.8 m tall, just over head height; the walk between them is 7.7 m wide, with gaps where curving ring walks cross it. The walk runs 40 m to the maze's centre: a small round court with a bone-white stone basin of dew and a low bronze-bound chest beside it. A few tall narrow cypresses rise above the hedges. Far away, above the right-hand hedge tops, the crown of a colossal tree on the horizon. Pale blue vault with faint panel seams above. Morning light from the right; the right-hand hedge shades half the walk. Petals on the gravel. One stretch of hedge along a ring has brown leaves.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: a straight walk between hedges taller than the eye; the maze's middle with a basin and a chest at the walk's end; ring walks crossing the spoke; the First Tree's crown far off over the right-hand hedges.

## first_v12_the_fall

Camera 4 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up 8 degrees, standing on a green spring lawn and looking south-west at a frozen place. Foreground: grass giving way to white frost grass and a thin crust of snow, the edge sharp and clean. 55 m away, in the middle of a frozen circle 72 m across: a block of clear blue ice the size of a cart with a bone-white canister inside it, a lit seam in the ice and meltwater at its foot. From high above, a narrow column of falling snow descends straight onto the circle, cold and grey against the warm vault, and rises out of the top of the frame. Behind, 125 to 175 m away, two white hull walls 41 m tall meet in a corner, frost on their foot. Morning light from behind the camera; the snow column is lit; everything outside the circle is green spring.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 40 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.2 times as long as what casts them.

It must show: a sharp line where green lawn turns to frost; the ice block with a canister inside at the circle's middle; the column of snow falling onto the circle; two hull walls meeting in the corner behind.
