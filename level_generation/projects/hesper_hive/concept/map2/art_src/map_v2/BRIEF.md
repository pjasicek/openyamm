# Vharakesh concept art: the illustrated overhead map (second attempt)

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
(3) the approved atlas of map 1, Kreegfall: paint this one in the SAME manner, finish and scale of features
(4) the Brimstone Shelf painting: sulphur terraces, lava sea, the storm
(5) the Crown caldera painting: the hive city round the crashed ship
(6) the LAYOUT: a flat diagram of the map. Its positions are binding
(7) the FIRST attempt: keep its painting, materials and the look of each feature, but fix what the text below says

Generate 1 image with your built-in image generation tool, square 1024x1024. Save each as PNG to
`level_generation/projects/hesper_hive/concept/map2/art_src/map_v2/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `level_generation/projects/hesper_hive/concept/map2/art_src/map_v2/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.

This one image is an exception to the eye-height rule: it is a straight top-down view.

SECOND ATTEMPT. The first attempt (image 7) is good but (a) it LOST THE BRIMSTONE GAP: on the left edge at the height
of the Gap mouth (about 80 % of the way down the image) a narrow canyon with a sulphur-olive floor must cut through the
black Glass Teeth cliffs from the image's left edge into the Shelf, and the road starts at its mouth; (b) it is
tilted like a diorama with cliff sides showing: paint it STRAIGHT DOWN, the map plane filling the square, no
perspective, no visible sides of the land; (c) keep the Shelf's south edge as the dark Sulphur Scarp with lava below
only in the bottom band, as the layout has it.

## Never

A blue sky or blue daylight (blue only in the Ruins' lamps); cheerful light; white sunbeams; people, figures,
creatures or monsters (unless an image asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a
watermark or a signature; a plain box, cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood,
planks, rope, cloth tents, metal hoops, brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could
model; clutter covering the ground; volumetric fog or mist hiding the ground; floating or unsupported structures.

## vharakesh_atlas

An illustrated overhead map of Vharakesh, the hive's heart on Hesper, painted straight top-down like a page of a
fantasy atlas in the Might and Magic manner (exactly as image 3 does for the first map), but with NO text, labels,
legend, compass rose, frame or border. Paint the land itself, seen from high above, with the same dark palette and
uplight as the eye-level paintings. Seen from above the storm is not visible: at most a few thin wisps of dark cloud
at the edges; the ground stays clear.

The composition is the attached LAYOUT (image 6), north up. Keep every feature where the layout puts it, at the same
size; translate each flat colour into painted terrain:
- Left band (near black): the GLASS TEETH, sheer black volcanic-glass cliffs, glossy facets. The olive band cutting
  through them at the lower left is the canyon of the Brimstone Gap arriving from the first map; where it opens is
  the GAP MOUTH (lighter olive patch), sulphur-crusted.
- Top band (dark grey): the ASHEN HEIGHTS, grey-black obsidian highlands with steep ridges; they continue down the
  right side above the sea.
- Bottom band (black over orange): the SULPHUR SCARP, a sulphur-streaked cliff dropping to lava falls and a lava
  plain below.
- Right and bottom right (orange): the BURNING SEA, lava to the edge, crusted with black floating slabs, glowing.
- The large olive-ochre L (west and south): the BRIMSTONE SHELF, dark ground under sulphur-yellow crusts; the
  brighter yellow bands are SULPHUR TERRACES, each a step down with a short cliff on its south edge.
- Top right (black ringed by orange): THE CROWN, a round CALDERA about a third of the map wide, ringed by a sheer cliff
  wall and a moat of lava (the orange ring). Its floor is black resin paving; the dark red blocks are HORNHOLT, a dense
  Kreegan hive city of chitin halls and rib roofs; the yellow triangles are six tall BROOD SPIRES. In its middle a dark
  CRATER holds the crashed HIVE-SHIP (the violet quadrilateral), a long meteor-like hull of chitin plates split open
  and glowing. The thin red circle round it all is the CROWN SHIELD, a faint translucent red dome seen from above as a
  thin glowing red rim (do not cover the city with red). The pale ring inside the city is the Blooding Ring, a round
  arena. Orange squares on the ring: the two PASSES through the caldera wall (south and west), each a gap in the cliff
  with a gate.
- The dark grey strip under the caldera with pale-outlined triangles: the GUN RIDGES, a low ridge with six squat
  chitin siege turrets.
- The pale blue-grey block in the south: the RUINS OF THE EATEN, a dead Ancient facility: pale grey-white alloy
  rooftops and plates in a grid, red flesh-creep spreading over them; the small squares are alloy towers with a
  cold blue light each; the white ring with a blue centre is the ARCHIVE SPIRE, the tallest tower, round, half
  overgrown with red flesh.
- The pale spine with ribs crossing the sea on the right: the RIB CAUSEWAY, a bridge of giant bone ribs out to the
  STORM SPIRE (the dark circle with a green rim), a tall pale tower on a rock island in the lava, wrapped in chitin.
- Left middle (dark block with a pale outline): the HELLFORGE on its cliff, a dark forge-hall of chitin with chimneys
  of fire on a basalt cliff; the orange line from it is its MOLTEN RUNOFF, a river of molten metal flowing south-east
  through a gorge, through the ruins and over the scarp.
- The bright yellow block with orange dots: the GEYSER FIELD, sulphur terraces with fire geyser vents.
- Top left (black with grey strokes): the WYRM CLIFFS, black ridges and ledges; the green rings near them are scorched
  LIGHTNING CIRCLES on the ground (dark burnt rings, a faint green-white glow).
- Grey lines: roads of packed ash; light grey squares on them: bridges; the orange line in the south-east from the
  ruins to the sea: a second lava channel. Small orange dots: glowing spawning pods; magenta triangles: small wells
  (tiny glowing pits); ringed orange dots: dungeon mouths (dark openings).

Painted, readable at a glance, the regions clearly distinct, the edges clearly impassable. Light from the lava, the
forge and the city's gutters; dark violet shadows cast by cliffs, spires and towers. Square, the land filling the
whole image.
