# Kore intended views: Lastleaf (batch last_2)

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
(3) the earlier concept painting d12_threshing_hall: keep its palette, light and finish
(4) the earlier concept painting p03_station: keep its palette, light and finish
(5) the earlier concept painting l06_tillers: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_last_2/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## last_v5_combine_halt

Camera 1 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a mown stubble swath between fields of standing gold grain and looking east-north-east. Ahead and right, 75 m away: a colossal harvesting machine stopped at the end of the swath, 36 m tall and 61 m long, bone-white ceramic with rounded edges and verdigris bronze, its huge reel of curved bronze blades facing the camera, a tall door set in the middle of the reel. Left, 60 m away: a small rail halt with a curved canopy, a cyan signal lamp and a handcar; beside it a round planting bed with a folded bronze arm and a lamp. A thin rail beam on slender pylons leaves the halt and runs away over the grain toward a ring of silos far off in the haze. Low warm light from behind the camera, long shadows stretching away. Amber vault and pale ribs above. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: the Combine's reel facing the swath with a door in it; the halt with handcar and signal lamp, a Cradle beside it; the rail leaving on pylons over the grain; grain below the eye, stubble in the swath.

## last_v6_gold_fields

Camera 2 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a field of standing gold grain and looking south across it. The grain is waist high, just below the eye: a wide sea of gold ears. Left and right of centre, 120 to 140 m away, two slim white sensor posts with a single cyan eye each, each standing in a bare strip of stubble 15 m wide that cuts across the grain. In the middle distance a straight row of tall narrow poplars crosses the field, its shadow a long dark band on the grain. Far off, 180 m away, the edge of a dense red and gold forest; at its edge, right of centre, a long low grassy mound with a sealed gate, and left of centre a small rail halt. Above the trees, in haze, the top of a white hull wall. Low warm light from the right, every shadow pointing left. Amber vault and pale ribs. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 30 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.7 times as long as what casts them.

It must show: grain below the eye across the whole foreground; two sensor posts in bare lanes; a poplar windbreak row with a long shadow; the forest's edge with the Byre's mound and a halt.

## last_v7_midden

Camera 3 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the foot of a field of steaming compost mounds and looking east. Foreground: dark wet compost and mud, a small black glossy pool. Ahead: rounded mounds of dark brown compost up to 6 m high, white steam rising slowly from vents; a few giant pale mushrooms 8 to 15 m tall stand among them. 60 m ahead, a little left, a round bone-white ceramic hatch rimmed with verdigris bronze is set into the side of the nearest mound, shut. On the right a patch of cracked crust on the compost heaves and leaks steam. At the left edge, a round planting bed. Behind it all, 110 m away, the far hull wall, 41 m tall, glows warm gold in full light, with one huge sealed loading door. Low warm light from behind the camera. Amber vault above. Leaves drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: the round hatch in the nearest mound; steam rising from vents among the mounds; a crust that heaves and steams at the right; the stern wall lit gold behind, with a loading door.

## last_v8_old_share

Camera 4 on the plan, tilted 6 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the edge of a wide yard of worn alloy plate and looking east toward the hull wall. Ahead lies a clear open floor 51 m across, marked with faded lines. In its middle, 35 m away, stands a huge old ploughing machine, 8 m wide and 5 m tall: a squat bone-white ceramic hull rusted green with verdigris, a broad bronze plough-share prow lowered toward the camera, one dim cyan eye; it is still, as if parked. Four squat fuel cells with cyan bands stand round the floor. Left and right, rows of parking bays 10 m wide: in the left row six smaller ploughing machines parked nose out, in the others dead rusted hulks, some tipped. Behind, 87 m away, the white hull wall 41 m tall with a huge sealed loading door, glowing in full gold light. Long shadows point toward the wall.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 30 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.7 times as long as what casts them.

It must show: a clear floor with Old Share in its middle; fuel cells round the floor; bays with parked Tillers and dead hulks on both sides; the stern wall lit, with a loading door.
