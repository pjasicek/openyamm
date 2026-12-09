# Kore intended views: D13 The Sun Rail (batch d13)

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
(1) the plan of D13 The Sun Rail, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Sunworks tile set board: the materials of these rooms
(3) the earlier concept painting d13_sun_rail: keep its palette, light and finish
(4) the earlier concept painting m02_atlas_firstleaf: keep its palette, light and finish
(5) the earlier concept painting m03_atlas_lastleaf: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d13/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d13_v1_sky_hatch

Camera 1 on the plan, tilted 12 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted up, standing in a low dark chamber on the back side of the sky, 20 m square and 10 m high, looking across it. The whole ceiling is the back of a sky panel: a vast honeycomb of dark bronze-grey hexagonal cells, thin lines of bright white-gold light leaking through its seams. In its far part a round hatch 10 m across, shut, with a heavy brass hand wheel on the wall below; either side of the hatch a square cover hangs a little loose from the honeycomb on frayed cables, each with a large enamel tag and a cyan lamp under its edge. A ramp 7.7 m wide climbs toward the far wall under the hatch. The floor is perforated pale alloy inlaid with gold; small cyan signal lamps. Dim and cool, with knife lines of warm light. No creatures.

It must show: A honeycomb ceiling with light leaking at the seams fills the upper half; A round shut hatch in the ceiling, its wheel on the wall below; Two loose covers hanging on cables, each with a big hung tag; Dim but readable: no black areas, light only from the seams and small lamps.

## d13_v2_rail_gantries

Camera 2 on the plan, tilted 10 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted down a little, standing on a long gantry deck high above two miniature worlds, looking along it. The deck is 20 m wide and 61 m long, perforated pale alloy inlaid with gold, with a low parapet, open to the sky. Down its middle runs a strip of glass floor panes 10 m wide, and straight below the glass, 13 m down, a long white dividing wall runs ahead like a model. Past the right parapet lies a model of a green spring valley, meadows and orchards in pink and white blossom; past the left parapet a gold autumn plain, grain fields and russet woods. Both run ahead to white hull walls 65 m away. Five tall brass-framed shutters stand in a row on the left, 11.5 m apart, each throwing a strip of shade across the deck toward the viewer. Above, black sky and hard stars. Ahead, low over the far end, the lamp: a small blinding white-gold disc, the only sun. No creatures.

It must show: The glass strip lies over the dividing wall, which runs straight ahead below the deck; A spring valley past the right parapet and an autumn plain past the left, both far below; Shutters in a row on the left, each with a strip of shade on the deck toward the camera; Black starry sky above and the lamp low ahead as the only sun.

## d13_v3_both_decks

Camera 3 on the plan, tilted 25 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, looking down at a steep angle over a low parapet from the corner of a platform high above two miniature worlds. Below and ahead, 14 m down, a miniature spring valley stretches away on the left: green meadows, a lake with a bluff and a small glass dome, orchards in pink and white, its white hull wall just past the parapet. On the right a long gantry walkway 20 m wide runs ahead at the platform's height, perforated gold-inlaid alloy with a strip of glass down its middle and a row of tall brass shutters; through the glass a straight white dividing wall runs away below it, and past the gantry's far side lies a miniature autumn plain of gold fields and russet woods. Both worlds end 66 m away at white hull walls, and beyond is black space with hard stars, below the horizon as well as above. Low hard light from behind throws the shutters' shadows ahead. Vast, still, uncanny. No creatures.

It must show: A spring valley below on the left and an autumn plain past the gantry on the right, both far below; The gantry deck runs ahead over the dividing wall, the wall seen through its glass strip; Both miniatures read as whole landscapes ending at their hull walls; black sky with stars beyond and below; A parapet in the foreground; no mirror machines in frame.

## d13_v4_lamp_approach

Camera 4 on the plan, tilted 4 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the end of a broad open platform 46 m long and 38 m wide, high in a black sky, with the blinding lamp directly behind the viewer. A heavy gold-inlaid rail beam, waist high, runs down the platform's middle away from the viewer; on it, 21 m away, stands the boss, the Lamplighter: a tall slender tending machine 4.2 m tall made of polished mirror plates, one cyan eye, holding a long staff topped with a blazing lamp. Two tall brass-framed shutters stand on the deck, their long shadows stretching away. Past the low parapets there is only black space with stars below. Far ahead and below, beyond the platform's far end, two miniature worlds lie side by side like models on a table, a gold autumn plain on the right and a green spring valley on the left, a straight white dividing wall between them. Hard white-gold light from behind. No people.

It must show: The Lamplighter on the rail beam, mirror-plated with a lamp-topped staff, lit from behind the camera; Shadows of the shutters and the boss pointing away from the camera; Open space with stars under the deck; the two miniatures far ahead and below, autumn right, spring left; Black starry sky above; the far gate and the array's deck beyond.
