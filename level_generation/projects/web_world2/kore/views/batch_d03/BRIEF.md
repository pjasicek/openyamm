# Kore intended views: D03 The Rimeworks (batch d03)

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
(1) the plan of D03 The Rimeworks, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Rime Alloy tile set board: the materials of these rooms
(3) the earlier concept painting d03_rimeworks: keep its palette, light and finish
(4) the earlier concept painting r03_rimeworks: keep its palette, light and finish
(5) the earlier concept painting b04_wardens: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d03/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d03_v1_fin_root

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing inside the low root of a giant machine, close to its open door 5 m wide, looking out into a long industrial gallery 46 m long, 23 m wide and 13 m high. Its whole floor is heavy grating with cold cyan light glowing up through it. Two channels of glowing cyan coolant, 3.8 m wide, cross the floor from wall to wall, each spanned by a flat bridge 7.7 m wide. Beside the way, two square grates 10 m across sit in the floor, each with a small blinking lamp, wisps of steam and a tagged stake. Along both walls run thick coolant pipes behind glass, glowing. At the far end an arch opens into a larger hall. Bone-white alloy, frost, verdigris, cyan light. No people, no creatures, no text.

It must show: The grating floor glows cyan; two channels cross it under bridges; Both grates show a lamp, steam and a tagged stake; The arch to the Pump hall closes the far end.

## d03_v2_pump_hall

Camera 2 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing in an eight-sided pump hall 31 m across and 15 m high. In its centre, 13 m ahead, a massive round pump column 7.7 m thick rises from floor to ceiling, ringed by a moat of glowing cyan coolant. In two of the angled walls beyond it, deep round recesses hold huge turning impellers with broad curved blades of verdigris bronze, blurred with motion. On the left an arch 7.7 m wide leads on. Riveted bands on the column, frost in the corners, walls of bone-white alloy panels with inlaid cyan lines. Cold industrial light from the moat and the strips. No people, no creatures, no text.

It must show: The column with its coolant moat is central; Two impellers read as turning, in deep recesses; The arch to the Vane stair shows on the left.

## d03_v3_vane_stair

Camera 3 on the plan, tilted 40 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted steeply up, standing at the foot of a tall square shaft 26 m wide and 38 m high, looking up into it. Broad ramps 6.4 m wide with verdigris rails wind up round its walls to a landing halfway up and another at the top beside a gate. The whole right-hand wall is a sheet of clear blue ice, and behind it a green and violet aurora ripples across a black starry sky, lighting the shaft. High on the left wall, beside the middle landing, a panel of ice holds the dark frozen shape of a giant with one fist raised, a small tag below it. A straight ladder climbs the far wall. Icicles hang under the ceiling. Bone-white alloy and frost, small cyan lamps on the landings. No people, no text.

It must show: The east wall is ice with the aurora behind it, lighting the shaft; Ramps and the upper landings read as one climb; The frozen giant shows in the west wall's ice by the middle landing; The ladder and the gate at the top are in view.

## d03_v4_fin_crown

Camera 4 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing on the flat open top of a colossal radiator fin at night, 41 m by 36 m, with a low parapet round its edge and nothing beyond it but black sky full of stars, above and below the horizon. In the middle, 18 m ahead, the Winter Warden: a tall slender machine-knight 4.2 m tall of bone-white alloy, shoulders and arms wrapped in a mantle of icicles and frost, one cyan eye, holding a long polearm of clear ice crystal, standing ready. In the two far corners, heavy coolant couplings, squat verdigris machines with glowing cyan ports, each with a small enamel tag tied on. A green aurora hangs low on the left. Wind-blown snow, frost on the plate. No people, no text.

It must show: The Winter Warden stands mid-platform: tall, ice-mantled, with a polearm; Two tagged couplings at the far corners; Open sky past the parapet on every side, stars below the horizon.
