# Kore intended views: D09 The Sunken Terraces (batch d09)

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
(1) the plan of D09 The Sunken Terraces, north up: a diagram, not a picture. Pale shapes are rooms with their numbers; blue outlines are views nobody enters. Each red numbered dot with its pale red wedge is the camera of the item with that number and what it sees. Nothing of the diagram may appear in the paintings
(2) the Glasshouse tile set board: the materials of these rooms
(3) the earlier concept painting d09_sunken_terraces: keep its palette, light and finish
(4) the earlier concept painting l04_sunken_terraces: keep its palette, light and finish
(5) the earlier concept painting b03_autumn_stock: keep its palette, light and finish

Generate 4 images with your built-in image generation tool, landscape 1536x1024, one per item below, in order. Save each as PNG to `level_generation/projects/web_world2/kore/views/raw/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule in "Never" or misses the item's main subject. When done, write `level_generation/projects/web_world2/kore/views/batch_d09/DONE.md` listing each id, its file, one line on what it shows, and whether it was regenerated and why.

## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.

## d09_v1_sluice_stair

Camera 1 on the plan, tilted 10 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, tilted down a little, standing at the head of a wide stone stair that descends 8 m toward a flooded cistern. The stair hall is 15 m wide and 20 m long, walled in white and green enamel tile softened by algae, its ceiling a grid of white iron grates that let in green-gold daylight from the rice paddies above and throw rippling light on the walls. Left of the steps a tiled sluice channel 5 m wide runs down beside the stair, spilling from one round pool to the next: two pools 8 m across on the landings, clear green water with lotus pads. The wet flagstone steps go straight down to an arch 8 m wide at the foot, 19 m away, where the last steps run into still, clear green water; beyond the arch, pale columns stand in water. Warm green-gold, mid-key. No creatures.

It must show: The stair falls away from the camera to an arch about 19 m off, its last steps running into clear water; Two round landing pools on the left, joined by a tiled channel, water spilling between them; A ceiling of grates with rippling green-gold light on white and green enamel tile; No fish, serpent or creature in the pools.

## d09_v2_first_cistern

Camera 2 on the plan, tilted 5 degrees down.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing on the top step of a stair at one side of a flooded cistern hall and looking across it. The hall is 41 m wide and 31 m deep with a low flat ceiling of white iron grates 5 m overhead; green-gold daylight comes through the grates from the paddies above and ripples on the water and the tiled walls. The whole floor is clear green water 4.5 m deep, still as glass: pale ceramic columns 2.5 m thick stand in it in rows 10 m apart, their feet visible through the water. On the bed a chest and a few clay jars. In the far wall, 30 m away and under the water, two square grates with streams of bubbles rising to the surface. White and green enamel tile with algae, white iron, wet flagstones on the stair. Calm, bright, mid-key. No creatures.

It must show: Clear water over the whole floor, the bed with its chest and jars visible through it; Columns in rows standing in the water, receding about 30 m to the far wall; Two submerged grates in the far wall with bubbles rising from them; A low grated ceiling with rippling green-gold light; enamel tile walls.

## d09_v3_siphon_floods

Camera 3 on the plan.

First-person game camera at human eye height, 60-degree vertical field of view, level, standing at the top of a long sloping cistern passage and looking down it as it floods. The passage is 31 m long and 18 m wide; its floor of wet flagstones falls 5 m toward a great gate at the far end, and its flat ceiling of white tile and iron grates is hung thickly with pale lotus roots. Clear green water is rising fast from a floor grate at the low end: it already fills the far half of the passage, waist to head deep, swirling and frothing, water dripping from the ceiling, the far gate half drowned. Three koi serpents, long and sinuous with ornate fins and orange, white and gold koi markings, come in with the water, their heads and backs breaking the surface. Near the viewer the floor is still dry. Green-gold light through the grates. Enamel tile, iron, algae. Urgent, not dark. No people.

It must show: Water rising from the low end, the far half of the passage flooded, the near floor still dry; Three koi serpents breaking the surface as they come in; Lotus roots hanging from a flat ceiling, trailing into the water; The far gate half under water; the passage reads 31 m long.

## d09_v4_deep_cistern

Camera 4 on the plan, tilted 8 degrees up.

First-person game camera at human eye height, 60-degree vertical field of view, tilted slightly up, standing ankle-deep on a broad stone shelf at the edge of a vast round cistern, 41 m across and 18 m high, looking across it. The shelf, 10 m wide, runs round the wall under a film of water; inside it the floor drops away into a round well 20 m across of deep clear green water, a chest glinting on its bed. In the well rises the boss, the Seven-Crowned: a great hydra with iridescent blue-green scales, five long necks with peacock-crested heads swaying 5 m above the water, and two old blackened stumps. On the well's rim stand four iron braziers heaped with glowing coals; three broken ceramic columns rise from the far shelf at different heights. Walls of white and green enamel tile under algae, a high ceiling of iron grates letting down rippling green-gold light. No people.

It must show: The hydra in the well: five crested heads up and two stumps, the room's largest thing but small against it; A broad shelf under a thin sheet of water round a deeper central well with a clear edge; At least three lit braziers on the well's rim; The room reads round and 41 m across; columns broken off at different heights.
