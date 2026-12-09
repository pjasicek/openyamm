# Kore intended views: D01 The Lock (batch d01)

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
(1) the plan of D01 The Lock, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Rime Alloy tile set board: the materials of these rooms
(3) the earlier concept painting d01_lock: keep its palette, light and finish
(4) the earlier concept painting b01_gardeners: keep its palette, light and finish
(5) the earlier concept painting f01_terrace: keep its palette, light and finish

Generate 3 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d01/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d01_v1_outer_hatch

Camera 1 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing inside a small frosted airlock 13 m square and 5 m high, close to its open inner door, 5 m wide and 4.5 m high, looking through it into the next room. The near walls and the door frame are rimed with thick frost and short icicles. Beyond the door lies a clean, cold chamber 23 m wide, 18 m deep and 7.7 m high: three thin bars of pale cyan light span it from wall to wall at different depths, sliding slowly, each from a small emitter on the wall. In its low ceiling, two long rectangular drawer panels, 10 m by 8 m, are outlined by a thin frame of cyan light, a small enamel tag hanging under each. In the far wall, 22 m away, a heavy shut gate 7.7 m wide and 6.4 m high. Bone-white alloy panels with inlaid lines and rounded corners, frost, cyan light strips. Quiet, clinical, empty. No people, no creatures, no text.

It must show: The two ceiling drawers' cyan frames and their hanging tags read from this door; Three bars of light span the vestibule; The airlock's frost frames the view; the gate is shut in the far wall.

## d01_v2_pressure_hall

Camera 2 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing in the corner of a square bone-white hall 33 m across and 15 m high, looking diagonally across it. A heavy rail beam runs along the ceiling 13 m up. From each end of it, 26 m apart, a slender verdigris mast hangs straight down to the floor, ending in a rounded bone-white gun pod 2 m tall with twin short barrels and one glowing cyan eye: two turrets, one 13 m away on the left, one 31 m away on the right, a thin thread of cyan light joining them. Squat frosted pressure tanks 2.6 m across stand between them. Six long icicles hang from the ceiling, their points 6 m above the floor, each with a small enamel tag below the tip. A shut round-cornered hatch in the far wall. Bone-white alloy with inlaid lines, frost, cyan strips. No people, no text.

It must show: Both turrets in frame, each a pod at the foot of a mast from the rail, standing on the floor; The rail reads as one beam joining the two masts; Tanks stand between the turrets, off the rail's line; Icicles with tags hang in bow shot over the floor.

## d01_v3_window_gallery

Camera 3 on the plan, tilted 20 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted 20 degrees down, standing right at a window wall of glass 26 m wide, looking out and down over a whole valley in miniature. A long low wall runs across the view 18 m ahead, just below eye level, and past it a green spring valley 145 m across spreads out like a model: a hill with one great tree near the middle 88 m away, meadows, a winding river to a lake on the right, orchards in neat rows and pink blossom on the left, small glasshouses, and at the far side, 150 m off, a high dividing wall. Above the far wall, the built sky: a pale luminous vault with faint panel seams and colossal pale hull ribs rising at the horizon. Bright morning light falls from high ahead. A low sill and the window's alloy frame cross the bottom of the frame; the gallery's bone-white alloy is soft with moss. No people, no creatures, no text.

It must show: Through the pane the miniature's ground is seen below the horizon (fails with a sill above the eye); The First Tree and the Season Lock wall read in the valley; The built sky's vault and the hull ribs show above the far wall; The pane reads as glass in a frame; the gallery is mossy and warm.
