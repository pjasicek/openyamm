# Kore intended views: R00 The Rind (batch rind_1)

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
(1) the plan of R00 The Rind, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Rime Alloy tile set board: the materials of these rooms
(3) the earlier concept painting r01_dock: keep its palette, light and finish
(4) the earlier concept painting s01_sky_rind: keep its palette, light and finish
(5) the earlier concept painting k01_look_down: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_rind_1/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## rind_v1_dock_arrival

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on a wide landing pad of bone-white hull plate at night, looking east. The snow-dusted plate floor runs 24 m ahead to a low parapet 1 m high that spans the whole view. Beyond the parapet the ground goes on as a pale band of blue-white ice, flush with the parapet's top, to a horizon only 47 m away and just below eye level, where it visibly curves down out of sight like the edge of a small moon. Past that near horizon there is only black sky with hard stars, beginning right at the ice's edge. On the far left, the square jamb of a wide opening 20 m wide and 10 m tall. A green aurora hangs low on the left. Fine snow streams sideways in a hard wind. Cold cyan light from a glowing ring behind the viewer falls across the floor. Weathered bone-white alloy plate with inlaid seams, blue ice in the joints. Vast, quiet, empty. No people, no creatures, no text.

It must show: Past the parapet a band of ice runs flush with its top to a near horizon just under the eye line, curving away; Stars begin right at the ice's edge; no far ground or horizon haze beyond it; The parapet spans the frame edge to edge at about 24 m, knee high; Cyan light from the gate ring behind the camera falls across the floor; the floor is not evenly lit; The aurora is low on the left and snow blows across the frame.

## rind_v2_heated_track

Camera 2 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the foot of a broad road of dark hull plate at night, beside its outer edge, looking north along it. The road is 20 m wide and climbs gently for 41 m to a wide square opening 20 m wide and 10 m tall. On the right a low parapet, knee high, runs straight ahead along the road's whole edge; beyond it a broad shelf of blue ice, flush with the parapet's top, runs out 20 m to a near horizon just below eye level and curves away out of sight, and past it there is only black sky full of stars, below the horizon as well as above it. On the left a ridge of wind-carved ice 20 m tall; halfway along it a crack in the road vents a white plume of warm air and snow, and a thick slab of ice hangs over it. Bare dark grey plate with seams; green aurora far left. No people, no creatures, no text.

It must show: Beyond the parapet a level shelf of ice runs to a near horizon and curves away, stars below the horizon past it; The track is bare dark plate, free of ice, rising toward the arch; The leak's plume and the ice shelf over it stand by the west ridge, left of centre; The arch into the Skylight court is ahead, a little left.

## rind_v3_look_down

Camera 3 on the plan, tilted 30 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted 30 degrees down, standing on a vast floor of clear glass at night and looking down through it. Under the feet, 18 m below, lies a whole valley in miniature, 92 m across, glowing softly from within like a lit model: a small lake right below, a winding river through meadows, a round hill near the middle with one great tree 10 m tall, orchards in neat rows and pink blossom, terraced nursery beds and small glasshouses, ringed at its edges by low walls. A thin layer of mist drifts over it like cloud. The glass is perfectly clear, crossed by the faint seams of eight huge wedges that meet toward the centre. At the top of the frame, the far edge of the glass and a rim of bone-white alloy and ice. Warm spring light rises from below and lights the seams from underneath; above, everything is night. No people, no creatures, no text.

It must show: The miniature reads from above through the glass: lake, river, the Tree on its hill and the walls; The glass reads as a surface (seams, faint reflection) without hiding the model; The model glows warm from within; the glass seams are lit from below; The far rim of the well is at the top edge; nothing stands on the glass.

## rind_v4_antenna_field

Camera 4 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing at the edge of a vast icy field at night, looking west along a cleared path of bare hull plate. The path runs straight 60 m to a colossal dish antenna 41 m across on a heavy mount, with a round pressure hatch glowing cyan in a low bunker beneath it. Slender masts of bone-white alloy, 15 to 31 m tall, stand scattered across the field on both sides, glazed with ice and hung with icicles, the nearest rising out of the frame. Off the path, domes of clear ice 8 m across and 3 m high sit on the snow crust, each with a dark curled shape frozen inside and a small enamel tag on a stake beside it, its one cyan light blinking. Ridges of blue ice 26 m tall close the field in the distance. Black sky, hard stars, a green aurora low on the right. Snow crust, blue ice, bone-white alloy, verdigris fittings. No people, no text.

It must show: The great dish and the Lock's hatch under it close the view down the cleared way; At least three blisters stand off the way, each with a dark shape inside and a tagged stake; Masts read tall and scattered, the nearest cut by the top of the frame; The way is bare plate; the field round it is ice and snow.
