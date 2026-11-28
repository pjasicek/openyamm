# Vharakesh concept art: ground material board

Read `level_generation/projects/hesper_hive/concept/art/STYLE.md` and apply it to every image.

The images are TARGETS that a level builder will reproduce in a low-poly first-person RPG engine in the manner of
Might and Magic VI-VIII: buildings are hand-modelled meshes with flat faces (BModels), the outdoor ground is a
heightmap terrain with tiled ground textures and sheer cliffs, props are simple models, dungeons are rooms of flat
textured walls, floors and ceilings. So every image must be BUILDABLE:

- Camera at the eye height of a person standing on the ground (about 1.7 m), horizon level, no tilt, no fisheye,
  unless the image says otherwise. The lower third of the frame is clear, walkable ground the party could step onto.
- Big, clear, readable shapes with strong silhouettes. At most three landmarks per view. Each Kreegan building is a
  few large masses: walls of flat triangular chitin plates (every plate a flat face with a crisp edge), bone ribs and
  horns as simple tapered curves, flesh membrane panels stretched flat between ribs, iris or jaw doors. They must read
  as modelled buildings, never as boxes.
- Terrain as smooth slopes, flat plains, stepped terraces, sheer cliff faces and clear ledges. Ground materials as
  large readable areas.
- Light (binding): the light comes from BELOW: lava seas and rivers, lava cracks, glowing ichor, fire in horn
  braziers, glowing pods. Warm uplight against cold violet shadow. Most of the frame is dark; the lit parts glow.
  Indoors there is no sky: only the channels, braziers and pods light the room, and the corners fall to near black.
- Clear air: a little distant haze on the horizon at most. No volumetric fog, mist banks, god rays or light shafts.

This is map 2 of the planet, VHARAKESH, the hive's heart. Its three looks (binding, use the one each image names):
- THE BRIMSTONE SHELF: sulphur-yellow crusted terraces stepping down to black volcanic-glass cliffs and a sea of lava.
  The sky is a permanent low STORM: churning purple-black clouds, their undersides lit orange-red from the lava below,
  forked GREEN-WHITE lightning. Where the Crown is in view, a black eclipsed sun with a thin ember corona hangs over it.
- THE RUINS OF THE EATEN: a dead Ancient facility (a starfaring people the hive ate) being digested: pale grey-white
  alloy towers and hull plates in large clean panels, rectangular windows and strips glowing COLD BLUE emergency light,
  with red flesh-creep and dark violet arteries climbing them and purple-black chitin plates growing in the cracks.
  The only blue on the planet is in those lamps; the sky above stays the storm.
- THE CROWN: pure Kreegan. A caldera of black resin paving and lava gutters, horn spires, rib bridges and a crashed
  hive-ship, under a black eclipsed sun with an ember corona in a crimson-and-charcoal sky.

The attached images, in order:
(1) the Might and Magic VI Hive, the MATERIAL reference: purple-black chitin plates tessellated in triangles, red flesh membrane veined with violet, bone ribs
(2) the Hesper kit sheet: the building parts everything is made of (horn spire, bone cage, egg pods, chimney, rib-and-flesh jaw gate, chitin plate wall, membrane banner, horn brazier, crashed pod), with their finish
(3) the approved terrain board of map 1: paint this board in the same manner
(4) the Brimstone Shelf painting: sulphur terraces, lava falls, the storm with green lightning; keep its colours, simplify its shapes
(5) the Derelict interior: the pale Ancient alloy and hull panels

Generate 1 image with your built-in image generation tool, landscape 1536x1024. Save each as PNG to
`level_generation/projects/hesper_hive/concept/map2/art_src/materials/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `level_generation/projects/hesper_hive/concept/map2/art_src/materials/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.

## Never

A blue sky or blue daylight (blue only in the Ruins' lamps); cheerful light; white sunbeams; people, figures,
creatures or monsters (unless an image asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a
watermark or a signature; a plain box, cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood,
planks, rope, cloth tents, metal hoops, brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could
model; clutter covering the ground; volumetric fog or mist hiding the ground; floating or unsupported structures.

## m01_new_ground

A material board of Vharakesh's three NEW ground materials, painted as THREE large flat square swatches side by side
in one row, each seen straight from above (orthographic, no perspective, evenly lit from above with a little warm
light from its own glow), separated by thin dark gaps on a near-black background. No labels. Each swatch reads as a
game terrain tile that could repeat, its detail at a scale where one swatch is about 4 m of ground:
1. left: SULPHUR CRUST, a hard crust of bright sulphur-yellow and ochre over black rock, crazed into plates with dark
   cracks, a few small vents with orange glow, yellow powder drifted in the hollows.
2. middle: GLASSY CLIFF, black volcanic glass (obsidian) in big flat facets with sharp edges and conchoidal fractures,
   glossy, catching violet and red reflections; meant for the steep cliff faces.
3. right: BURIED HULL PLATES, large flat pale grey-white Ancient alloy panels set in dark ash, seams and rivet lines,
   cracked and dented, one dead blue light strip, red flesh-creep with violet veins spreading in from one edge and
   filling the joints.
