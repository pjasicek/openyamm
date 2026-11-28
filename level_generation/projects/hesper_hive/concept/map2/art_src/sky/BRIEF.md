# Vharakesh concept art: the three sky stages of one view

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
(3) an approved painting of map 1, Kreegfall: the Brimstone Gap fort. Match its finish, scale of shapes and buildability; this map is the same planet
(4) the Brimstone Shelf painting: sulphur terraces, lava falls, the storm with green lightning; keep its colours, simplify its shapes
(5) the Crown under the eclipse: the black sun and ember corona of stage 2
(6) the cleansed planet: the sky of stage 3 (dusk violet and amber, first stars, the hive dead)

Generate 3 images with your built-in image generation tool, landscape 1536x1024. Save each as PNG to
`level_generation/projects/hesper_hive/concept/map2/art_src/sky/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `level_generation/projects/hesper_hive/concept/map2/art_src/sky/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.

The three images are ONE VIEW at three times. Generate s1_storm first. Then look at it with your image viewing tool
and generate s2_eclipse and s3_cleansed as EDITS of s1 (s1 as the input image), changing only the sky, the light, the
dome and what the text says changes; the terrain, road, pod and buildings stay in exactly the same places. If an edit
drifts, redo it once from s1.

## Never

A blue sky or blue daylight (blue only in the Ruins' lamps); cheerful light; white sunbeams; people, figures,
creatures or monsters (unless an image asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a
watermark or a signature; a plain box, cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood,
planks, rope, cloth tents, metal hoops, brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could
model; clutter covering the ground; volumetric fog or mist hiding the ground; floating or unsupported structures.

## s1_storm

STAGE 1, THE STORM (the map as the party finds it). The view from the middle of the Brimstone Shelf, standing on a
broad sulphur terrace, looking north-east toward the Crown. Foreground: the flat terrace top of sulphur-yellow crust
over black rock, a road of packed ash crossing it, the terrace's short cliff edge dropping on the right toward a lava
channel. Middle distance: a second and third terrace stepping up, a Kreegan pod glowing on one. Far distance: the
CROWN's dark caldera rim with horn spires on top, under a huge translucent RED DOME of energy; above it a black
eclipsed sun with a thin ember corona. Sky: a churning purple-black storm filling the sky, cloud undersides lit orange
from the lava below, two forks of green-white lightning, one striking the far terraces. Keep the sky in the top 45 %
of the frame and the horizon at the same height as in stages 2 and 3.

## s2_eclipse

STAGE 2, THE ECLIPSE (after the Third Ward falls). EXACTLY THE SAME VIEW as s1: same camera, same terraces, road,
pod, caldera rim and spires in the same places. What changes: the storm is gone: no lightning, no churning clouds.
The whole sky is now the Crown's: a crimson-to-charcoal sky with thin dark cloud bands, and the BLACK ECLIPSED SUN
larger and higher over the Crown with a bright ember corona and long faint corona streamers. The red dome is gone
(the shield has fallen); a few red embers drift where it was. The ground is lit by the lava and a dull crimson light.

## s3_cleansed

STAGE 3, CLEANSED (after the Hive Queen dies). EXACTLY THE SAME VIEW as s1 and s2. What changes: the sky clears to a
calm dusk as in image 6: deep violet above fading to a band of amber and dull orange at the horizon, the first stars
showing, a few thin dark clouds; no eclipse, no dome, no lightning. A dim orange sun low at the horizon behind the
Crown. The hive below is dead and cold: the pod is grey and dark, the spires unlit, the lava channels crusted over
dull red. The light is soft and low; still no blue daylight. The sky's top may be deep blue-violet like image 6.
