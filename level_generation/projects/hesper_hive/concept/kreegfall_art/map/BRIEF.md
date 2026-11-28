# Kreegfall concept art: the illustrated overhead map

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
(4) the arrival painting: the mood and palette of the land
(5) the LAYOUT: a flat diagram of the map. Its positions are binding

Generate 1 image with your built-in image generation tool, square 1024x1024. Save each as PNG to
`level_generation/projects/hesper_hive/concept/kreegfall_art/map/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `level_generation/projects/hesper_hive/concept/kreegfall_art/map/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.

This one image is an exception to the eye-height rule: it is a straight top-down view.

## Never

A blue sky or blue daylight; cheerful light; white sunbeams; people, figures, creatures or monsters (unless an image
asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a watermark or a signature; a plain box,
cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood, planks, rope, cloth tents, metal hoops,
brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could model; clutter covering the ground;
volumetric fog or mist hiding the ground; floating or unsupported structures.

## kreegfall_atlas

An illustrated overhead map of Kreegfall, the Kreegan beachhead on Hesper, painted straight top-down like a page of a
fantasy atlas in the Might and Magic manner, but with NO text, labels, legend, compass rose, frame or border. Paint
the land itself, seen from high above, with the same dark palette and uplight as the eye-level paintings.

The composition is the attached LAYOUT (image 5), north up. Keep every feature where the layout puts it, at the same
size; translate each flat colour into painted terrain:
- Bottom band (orange): the EMBER SEA, a sea of lava from the shore to the bottom edge, crusted with black floating
  slabs, glowing bright.
- Left band (near black): the GLASS WALL, sheer black obsidian cliffs rising into glass peaks, glossy facets.
- Top band (dark plum): the CREEP RIDGE, steep ribbed ridges under red living creep, bone showing through.
- Right band (black): THE RIFT, a deep chasm, sheer walls, a thin lava river far down at its floor.
- Top-right corner (olive band): the BRIMSTONE GAP, a narrow canyon with sulphur-yellow crusts, the only way out;
  the square of pale lines at its mouth is the GAP FORT: a wall of chitin plates across the canyon with four horn towers.
- Lower half (charcoal): the Cinder lowlands, dark charcoal ash and cracked basalt with thin lava seams.
- Upper half (dark red): the Creepmire, ground covered with red veined flesh-creep.
- Orange lines: rivers of lava; grey lines: roads of packed ash; light grey squares on them: bridges.
- Bottom-left grey square with a white ring: GATE MESA, a high basalt table above the lava sea with a pale ring
  (the Ancient gate) on top, a road ramping down from it.
- Dark circle with orange centre: the FALLEN POD, a hive pod cracked open and glowing in its crater.
- Ring of pale dots with red ovals: ASHGATE, a war camp walled by a ring of bone tusks round four rib-and-flesh brood
  domes and a smoking crucible chimney.
- Dark field of violet triangles (left): GLASSFALL, a forest of black glass spikes under the cliffs.
- Dark circles by the shore (bottom right): the STRIKE FIELD, old meteor craters.
- White arrow shape on the right edge: THE DERELICT, a pale broken starship hull hanging over the Rift's lip.
- Violet L in the centre: the HALL OF SINS, a great L-shaped temple of chitin with horn spires, its roof seen from above.
- Pale arcs (top left): the RIB FOREST, giant bone ribs standing out of the creep; the ringed dot in it is the Gullet,
  a fleshy throat-mouth in the ground.
- Magenta shape (top centre): the ICHOR MERE, a lake of glowing violet-red hive ichor (not lava, not water).
- Pale spine with ribs and a skull: the LEVIATHAN FOSSIL, a skeleton half a kilometre long lying along the ridge foot,
  its skull at the east end.
- Red dot field (top right): the CLUTCH FIELDS, hundreds of red egg pods on the creep.
- Small orange dots: glowing spawning pods; magenta triangles: small wells (tiny glowing pits); ringed orange dots:
  dungeon mouths (dark openings).

Painted, readable at a glance, the regions clearly distinct, the edges clearly impassable. Light from the lava and
ichor; dark violet shadows cast by cliffs and spires; ash haze very thin. Square, the land filling the whole image.
