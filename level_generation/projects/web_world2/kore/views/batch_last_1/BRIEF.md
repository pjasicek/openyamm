# Kore intended views: Lastleaf (batch last_1)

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
(2) the earlier concept painting l01_gold_fields: keep its palette, light and finish
(3) the earlier concept painting s03_sky_lastleaf: keep its palette, light and finish
(4) the earlier concept painting l05_sun_rail_tower: keep its palette, light and finish
(5) the earlier concept painting l04_sunken_terraces: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_last_1/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## last_v1_arrival

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on flagstones in deep shade just out of a great gate and looking east over a sunlit autumn plain. Foreground: worn flagstones and dry orchard grass in cool blue-grey shadow; 20 m ahead the shadow ends in a straight line across the ground. Beyond it: wide fields of standing gold grain, waist high, just below the eye, with a mown stubble swath 20 m wide running straight away from the camera. Rows of tall narrow poplars cross the fields as windbreaks, their long shadows stretching away. At the swath's far end, 300 m off in light haze, a huge harvesting machine of bone-white ceramic and verdigris bronze, 36 m tall. At the right edge, the first red and gold trees of a forest. Above, an amber vault with faint panel seams and pale ribs. Low gold light from behind the camera. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: the camera in shade, the shadow's edge straight across the ground ahead; the swath running straight east between grain fields; windbreak rows with long shadows pointing away; the Combine hazy at the swath's end; no lamp in frame.

## last_v2_season_lock

Camera 2 on the plan, tilted 10 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up 10 degrees, standing in a sunlit stubble swath and looking back west at a massive dividing wall with the low sun above it. Foreground: gold stubble and standing grain in warm light. 45 m ahead the ground falls into the wall's long blue shadow: a flagstone forecourt with a few autumn orchard trees, and at the left a small rail halt and a lamp on a post. The wall, 95 m away, 31 m tall and very thick, bone-white ceramic dark in its own shade; left of centre a great shut bronze gate 20 m wide. Right of centre a slender square tower 18 m wide stands against the wall with a door at its foot and climbs far above the wall's top, 71 m. Just above the wall, right of the gate, the lamp: a small hard white-gold disc on a thin bright rail, in an amber vault with faint panel seams. Leaves drift.

The lamp IS in this frame, about 29 % from the left edge and 18 % from the top: a small hard white-gold disc on a thin bright rail running level across the sky. Light: the deck's lamp stands ahead, 30 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.7 times as long as what casts them.

It must show: the lamp disc in frame just above the wall; the gate shut in the wall, left of centre; the tower against the wall, rising far past its top; the forecourt in shade, the camera's ground in sun.

## last_v3_sunken_terraces

Camera 3 on the plan, tilted 3 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly down, standing on a high grassy dike and looking west-north-west down over a staircase of flooded paddies. Left foreground, 35 to 45 m away: two round bone-white planting beds, one with a small brass plate, and beyond them a small rail halt with a canopy. Below: five rectangular paddies stepping down like a broad shallow stair, each about half a metre lower than the last, their still water covered in lotus leaves, divided by straight earth dikes lined with willows. In the third dike, right of centre and 95 m away, a dark square stair mouth framed in pale ceramic leads underground. Thin evening mist lies on the water. Far behind, the white hull wall stands in gold light. Low gold light from ahead-left: the water glares, the willows are backlit. Amber vault with panel seams above. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands ahead, 30 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.7 times as long as what casts them.

It must show: paddies stepping down like a stair of still water with lotus; willow-lined dikes between them; the stair mouth in the third dike; the Terraces halt with a Cradle and a type bed at the left.

## last_v4_granary

Camera 4 on the plan, tilted 3 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on a bare ploughed field and looking east at a ring of tall silos. Foreground: long straight furrows of dark earth and pale stubble, one leafless grey tree. 75 m ahead: a small rail halt with a canopy and a round planting bed. Behind it, on a low tiled plinth: seven round silos of bone-white ceramic, each 15 m wide and 41 m tall with domed caps and verdigris bands, standing in a ring 82 m across; one has a tall door at its foot; down two of them a vertical crack spills a thin stream of golden seed. Right, far off: low dark compost mounds trailing white steam. Behind everything, the far hull wall glows in full gold light. Low warm light from behind the camera, long shadows stretching away. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: seven silos in a ring on a plinth, one with a door; two silos with seed trickling from a crack; ploughed fallow in the foreground; the Midden's steam and the lit stern wall to the right.
