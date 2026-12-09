# Kore intended views: Firstleaf (batch first_1)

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
(2) the earlier concept painting f01_terrace: keep its palette, light and finish
(3) the earlier concept painting s02_sky_firstleaf: keep its palette, light and finish
(4) the earlier concept painting p03_station: keep its palette, light and finish
(5) the earlier concept painting t02_glasshouse: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_first_1/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## first_v1_arrival

Camera 1 on the plan, tilted 8 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly down. It stands on a flagstone terrace 18 m above the floor of a vast walled valley, against its west wall, looking east. Foreground: worn bone-white alloy flagstones with moss, a low rounded balustrade 23 m ahead; at the right edge the curved canopy of a small rail halt. Below: a ramp runs down to open clover lawns with a few broadleaf trees; a shallow river winds across the valley. Left of centre, 300 m away, one colossal tree on a round green hill: a trunk 20 m thick and 41 m tall and a vast crown rising 64 m over the hilltop. Right, far off: willow-lined meadows and the dark lines of a hedge maze. Beyond, the valley dissolves into pale haze, and above the haze colossal pale hull ribs rise into a luminous blue vault with a faint grid of panel seams. The lamp is above the frame, straight ahead: soft morning light from in front, shadows toward the camera. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands ahead, 40 degrees up; you look into the light: the faces you see are mostly in shade with bright rims, and the ground shines toward the lamp; shadows fall toward you, 1.2 times as long as what casts them.

It must show: the terrace and its balustrade in the foreground, 18 m over the valley; the First Tree on its hill left of centre, clear at 60 cells; the Sluice crossing the lawns below; haze and painted ribs where the far wall stands; no lamp in frame, light from ahead.

## first_v2_terrace_from_lawns

Camera 2 on the plan, tilted 5 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing on an open clover lawn and looking west at the wall that closes the garden. Foreground: short clover and meadow flowers, two broadleaf trees. A thin monorail beam on slender white pylons 8 m tall crosses the view. Middle distance, 85 to 110 m away: a broad flagstone shelf 18 m up the foot of the wall, 36 m deep and 110 m long, edged by a rounded white balustrade; a ramp 20 m wide slants down its face to the lawn; on the shelf a small rail halt with a canopy, a low lift house with a door against the wall, and a lamp on a post. Behind it the hull wall fills the width of the frame: smooth bone-white ceramic-metal panels 41 m tall, a shallow rib every 40 m, moss and lichen on the lower third, its top meeting the luminous vault where pale ribs rise. Morning light from behind the camera lights the wall evenly. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands behind you, 40 degrees up; the light is at your back: the faces you see are sunlit; shadows fall away from you, ahead, 1.2 times as long as what casts them.

It must show: the west wall across the frame, lit, with ribs and moss low on it; the terrace shelf 18 m up, its balustrade and ramp; the lift door and the beacon lamp on the terrace; the monorail beam on pylons crossing the lawn; no land seen over the wall's top.

## first_v3_glasshouse

Camera 3 on the plan, tilted 2 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing between rows of young saplings and looking north across a plant nursery. Foreground: straight rows of knee-to-shoulder-high saplings 10 m apart on dark loam and moss, low clipped hedgerows between blocks, the rows a little overgrown. 80 m ahead, slightly right: a large propagation glasshouse of white iron ribs and clear glass with a vaulted roof and an arched door. Left, 100 m away: two smaller glasshouses, 31 m long and 15 m wide; one is clear, the other fogged white inside with dark shapes pressed to its panes. Right, 55 m away: a small rail halt with a canopy, and beside it a round planting bed with a folded bronze arm and a small white lamp, and a second bed with a brass plate. Behind everything the white hull wall rises 41 m, the ground climbing gently to its foot. Morning light from the right.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: the large glasshouse ahead with its door, two smaller houses left, one fogged; sapling rows running away from the camera; the Glasshouse halt with a Cradle and a type bed at the right; the north wall behind, the ground rising to it.

## first_v4_aqueduct

Camera 4 on the plan, tilted 4 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing in a flower meadow and looking north at the hull wall. Foreground: meadow grass with white and yellow flowers and patches of pale river gravel, the ground rising gently ahead. A shallow river 15 m wide runs from the fall toward the left edge. 90 m ahead: the white hull wall, 41 m tall, across the whole frame; 15 m up it a square mouth pours a ribbon of water straight down into a pool wrapped in low white spray. Along the wall's foot runs an aqueduct of pale ceramic arches carrying a walkway; one pier just right of centre is cracked and leaning. Moss and lichen on the lower wall, ivy on the arches. Above the wall pale ribs rise into the luminous vault with its faint grid of panel seams. Morning light from the right, slanting across the wall. Petals drift.

The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull ribs still show). Light: the deck's lamp stands on your right, 40 degrees up; faces turned to the right are sunlit, faces turned to the left in shade; shadows fall to your left, 1.2 times as long as what casts them.

It must show: the waterfall from a mouth in the north wall, spray at its foot; the aqueduct's arches along the wall, one pier cracked; the river leaving toward the left; the wall across the frame, ribs and vault above.
