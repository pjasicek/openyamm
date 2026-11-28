# Kreegfall concept art: material boards

Read `level_generation/projects/hesper_hive/concept/art/STYLE.md` and apply it to every image.

The images are TARGETS that a level builder will reproduce in a low-poly first-person RPG engine in the manner of
Might and Magic VI-VIII: buildings are hand-modelled meshes with flat faces (BModels), the outdoor ground is a
heightmap terrain with tiled ground textures and sheer cliffs, props are simple models, dungeons are rooms of flat
textured walls, floors and ceilings. An earlier round of beautiful but vague paintings did not tell the builders what
to build. So every image must be BUILDABLE:

- Camera at the eye height of a person standing on the ground (about 1.7 m), horizon level, no tilt, no fisheye,
  unless the image says otherwise. The lower third of the frame is clear, walkable ground the party could step onto.
- Big, clear, readable shapes with strong silhouettes. At most three landmarks per view. Each building is a few large
  masses: walls of flat triangular chitin plates (every plate a flat face with a crisp edge), bone ribs and horns as
  simple tapered curves, flesh membrane panels stretched flat between ribs, iris or jaw doors. They must read as
  modelled buildings, never as boxes.
- Terrain as smooth slopes, flat plains, sheer cliff faces and clear ledges. Ground materials as large readable areas.
- Light (binding): low heavy overcast from oxblood to charcoal, a swollen dim red sun low or hidden; ash and embers
  falling. The light comes from BELOW: lava cracks, lava rivers, glowing ichor, fire in horn braziers, glowing pods.
  Warm uplight against cold violet shadow. Most of the frame is dark; the lit parts glow. Indoors there is no sky:
  only the channels, braziers and pods light the room, and the corners fall to near black.
- Clear air: a little distant haze on the horizon at most. No volumetric fog, mist banks, god rays or light shafts.

The attached images, in order:
(1) the Might and Magic VI Hive, the MATERIAL reference: purple-black chitin plates tessellated in triangles, red flesh membrane veined with violet, bone ribs
(2) the Hesper kit sheet: the building parts everything is made of (horn spire, bone cage, egg pods, chimney, rib-and-flesh jaw gate, chitin plate wall, membrane banner, horn brazier, crashed pod), with their finish
(3) the approved Ashgate war camp painting: match its palette, light, ground and finish for consistency
(4) the arrival painting: basalt, ember crust
(5) the Creepmire painting: flesh-creep ground
(6) the Hall of Sins interior: dungeon faces in use
(7) the approved hive ichor: glossy oxblood, glowing violet-red from within

Generate 2 images with your built-in image generation tool, landscape 1536x1024. Save each as PNG to
`level_generation/projects/hesper_hive/concept/kreegfall_art/materials/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `level_generation/projects/hesper_hive/concept/kreegfall_art/materials/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.

## Never

A blue sky or blue daylight; cheerful light; white sunbeams; people, figures, creatures or monsters (unless an image
asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a watermark or a signature; a plain box,
cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood, planks, rope, cloth tents, metal hoops,
brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could model; clutter covering the ground;
volumetric fog or mist hiding the ground; floating or unsupported structures.

## m01_terrain_board

A material board of Kreegfall's six ground materials, painted as SIX flat square swatches in a grid of three columns
and two rows, each swatch seen straight from above (orthographic, no perspective, evenly lit from above with a little
warm light from its own glow), separated by thin dark gaps on a near-black background. No labels. Each swatch reads
as a game terrain tile, its detail at a scale where one swatch is about 4 m of ground:
1. top left: CHARCOAL ASH, fine dark grey ash with soft drifts and a few small cinders.
2. top middle: BASALT, cracked black-violet basalt slabs in big polygonal plates with dark gaps.
3. top right: EMBER CRUST, dark crusted rock with a network of glowing orange-yellow lava cracks.
4. bottom left: CREEP, red living flesh ground veined with dark violet arteries, wet sheen.
5. bottom middle: ICHOR SHORE, black basalt grit meeting glossy violet-red glowing ichor along a wavy line.
6. bottom right: GLASS SHARDS, black obsidian shards and splinters on dark ash, glossy facets catching red light.

## m02_dungeon_wall

The Kreegan dungeon face materials in use on one wall: a straight-on elevation of a dungeon wall about 8 m wide and
6 m high, the camera facing it squarely (orthographic feel, no strong perspective), with a strip of floor in front.
From left to right the wall shows each face type in large clear areas: a bay of purple-black chitin plates in
triangles; a chitin girder frame (thick angular beams) holding a flat red flesh membrane panel veined with violet; a
bone rib pilaster rising into a rib that curves into the ceiling edge; a bay of bone-plate wall with three square
niches; an iris door of overlapping chitin plates. Along the wall's foot, a straight lava channel in a chitin trough
lights it from below. The floor is triangle-tiled basalt. Above, the edge of a rib ceiling. Dark at the top.
