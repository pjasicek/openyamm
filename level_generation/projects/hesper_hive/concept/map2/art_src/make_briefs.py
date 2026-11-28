#!/usr/bin/env python3
"""Write the Codex image briefs for Vharakesh's concept art (lane K2b, map 2) and print each batch's run command.

    python3 make_briefs.py            writes <batch>/BRIEF.md for every batch
    python3 make_briefs.py --cmd X    prints the codex command for batch X (refs attached in brief order)

Same method as map 1's concept/kreegfall_art/make_briefs.py (lane K2). Places come from concept/map2/design.py;
the look from DECISIONS.md H-68..H-71.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
REL = HERE.relative_to(REPO)
HH = REL.parents[2]                         # level_generation/projects/hesper_hive
RAW = HH / 'concept/art/raw'
TWO = HH / 'concept/two_maps'
KF = HH / 'concept/kreegfall_art'

R_HIVE = (HH / 'concept/art/ref_mm6_hive.png', 'the Might and Magic VI Hive, the MATERIAL reference: purple-black '
          'chitin plates tessellated in triangles, red flesh membrane veined with violet, bone ribs')
R_KIT = (RAW / 's02_kit.png', 'the Hesper kit sheet: the building parts everything is made of (horn spire, bone cage, '
         'egg pods, chimney, rib-and-flesh jaw gate, chitin plate wall, membrane banner, horn brazier, crashed pod), '
         'with their finish')


def raw(name, what):
    return (RAW / f'{name}.png', what)


def kf(path, what):
    return (KF / path, f'an approved painting of map 1, Kreegfall: {what}. Match its finish, scale of shapes and '
            f'buildability; this map is the same planet')


COMMON = """Read `level_generation/projects/hesper_hive/concept/art/STYLE.md` and apply it to every image.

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
"""

NEVER = """## Never

A blue sky or blue daylight (blue only in the Ruins' lamps); cheerful light; white sunbeams; people, figures,
creatures or monsters (unless an image asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a
watermark or a signature; a plain box, cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood,
planks, rope, cloth tents, metal hoops, brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could
model; clutter covering the ground; volumetric fog or mist hiding the ground; floating or unsupported structures.
"""


def header(batch, title, refs, count, size, extra=''):
    ref_lines = '\n'.join(f'({i}) {what}' for i, (_, what) in enumerate(refs, 1))
    return f"""# Vharakesh concept art: {title}

{COMMON}
The attached images, in order:
{ref_lines}

Generate {count} image{'s' if count > 1 else ''} with your built-in image generation tool, {size}. Save each as PNG to
`{REL}/{batch}/<id>.png`. Do not read or change any other file in the repository. Regenerate an image once (no more)
only if it breaks a rule in "Never". When done, write `{REL}/{batch}/DONE.md` listing each id, its file, one line on
what it shows, and whether it was regenerated and why.
{extra}
{NEVER}"""


BATCHES = {}
IMAGES = {}


def batch(name, title, refs, size, images, extra=''):
    IMAGES.update({iid: text for iid, text in images})
    BATCHES[name] = (refs, header(name, title, refs, len(images), size, extra) +
                     ''.join(f'\n## {iid}\n\n{text.strip()}\n' for iid, text in images))


# ---------------------------------------------------------------------------------------------------------- the map
batch('map', 'the illustrated overhead map', [
    R_HIVE, R_KIT,
    (KF / 'map/kreegfall_atlas.png', 'the approved atlas of map 1, Kreegfall: paint this one in the SAME manner, '
     'finish and scale of features'),
    raw('o03_brimstone_shelf', 'the Brimstone Shelf painting: sulphur terraces, lava sea, the storm'),
    raw('o04_crown_caldera', 'the Crown caldera painting: the hive city round the crashed ship'),
    (HERE / 'map/layout_render.png', 'the LAYOUT: a flat diagram of the map. Its positions are binding'),
], 'square 1024x1024', [('vharakesh_atlas', """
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
""")], extra="""
This one image is an exception to the eye-height rule: it is a straight top-down view.
""")

# The one regeneration of the atlas (2026-11-25): the first painting dropped the Brimstone Gap's canyon through the
# Glass Teeth (the arrival) and tilted the land into an oblique diorama with cliff sides.
ATLAS_REFS, ATLAS_TEXT = BATCHES['map']
batch('map_v2', 'the illustrated overhead map (second attempt)', ATLAS_REFS + [
    (HERE / 'map/vharakesh_atlas.png', 'the FIRST attempt: keep its painting, materials and the look of each '
     'feature, but fix what the text below says'),
], 'square 1024x1024', [('vharakesh_atlas', ATLAS_TEXT.split('## vharakesh_atlas\n', 1)[1])], extra="""
This one image is an exception to the eye-height rule: it is a straight top-down view.

SECOND ATTEMPT. The first attempt (image 7) is good but (a) it LOST THE BRIMSTONE GAP: on the left edge at the height
of the Gap mouth (about 80 % of the way down the image) a narrow canyon with a sulphur-olive floor must cut through the
black Glass Teeth cliffs from the image's left edge into the Shelf, and the road starts at its mouth; (b) it is
tilted like a diorama with cliff sides showing: paint it STRAIGHT DOWN, the map plane filling the square, no
perspective, no visible sides of the land; (c) keep the Shelf's south edge as the dark Sulphur Scarp with lava below
only in the bottom band, as the layout has it.
""")

# --------------------------------------------------------------------------------------------------------- landmarks
SHELF = raw('o03_brimstone_shelf', 'the Brimstone Shelf painting: sulphur terraces, lava falls, the storm with '
            'green lightning; keep its colours, simplify its shapes')

batch('shelf_a', 'landmarks of the Brimstone Shelf, west and north (1 of 3)', [
    R_HIVE, R_KIT,
    kf('landmarks_c/l10_gap_fort.png', 'the Brimstone Gap fort, the canyon the party leaves map 1 by'),
    SHELF,
    raw('d08_hellforge', 'the Hellforge interior: its language of forge, anvil horns and molten metal'),
    raw('d09_hellwyrm_roost', 'the Hellwyrm Roost: the demon dragon with black scales, lava cracks and bone horns'),
], 'landscape 1536x1024', [
    ('l01_gap_mouth', """
THE BRIMSTONE SHELF. The arrival: the party has just walked out of the Brimstone Gap's canyon (image 3 shows its far
end on map 1) and stands at its mouth, looking north-east across the whole Shelf. Left and right foreground, cut by
the frame: the last sheer walls of the canyon, black volcanic glass in big glossy vertical facets. Ahead the ground
opens: a road of packed ash runs down over sulphur-yellow crusted terraces, each terrace a broad flat step with a short
dark cliff edge. Middle right, small: an empty Kreegan relay post (two small chitin huts like the kit's chimney and a
horn brazier) beside a glowing well. Far right in the distance: pale grey-white towers with tiny cold blue windows
(the Ruins of the Eaten), small. ON THE FAR HORIZON, centred: THE CROWN, a dark caldera rim of cliffs topped by horn
spires, covered by a huge translucent RED DOME of energy, glowing faintly; above it, the black eclipsed sun with a
thin ember corona. The sky: a purple-black storm, cloud undersides lit orange from below, one fork of green-white
lightning striking the terraces. Sulphur-yellow ground glows faintly where lava seams cross it.
"""),
    ('l02_sulphur_terraces', """
THE BRIMSTONE SHELF. The sulphur terraces and the GEYSER FIELD, seen from a road on a terrace edge, looking north.
The ground is a staircase of broad flat terraces, each a few metres above the last, their tops crusted bright
sulphur-yellow over black rock, their front edges short dark cliffs with yellow streaks. On the terraces ahead: five
or six GEYSER VENTS, round raised cones of sulphur crust about 3 m across with dark mouths; two of them are bursting
with tall columns of fire and orange sparks, the others smoke faintly. A clear lane of crust winds between the vents.
A low natural bridge of black basalt crosses a narrow gorge on the right. Left in the distance on a cliff: the dark
mass of the Hellforge, small, with fire at its chimneys. Purple-black storm overhead, lit from below by the fire
columns, green-white lightning in the clouds.
"""),
    ('l03_hellforge', """
THE BRIMSTONE SHELF. THE HELLFORGE on its cliff, seen from a basalt bridge across the gorge below, looking west. A
sheer cliff of black basalt rises across the frame; on its top stands the Hellforge, a Kreegan war-forge: a broad hall
of purple-black triangular chitin plates with a roof of bone ribs, three squat flared chimney towers (the kit's
chimney) belching fire, and a great jaw gate facing a ramp road that climbs the cliff face on the left. From a spout
of chitin under the hall, MOLTEN METAL pours down the cliff face in a bright yellow-orange fall into the gorge below,
where it runs as a glowing river under the bridge toward the viewer. The bridge deck in the foreground (flat basalt
slabs) is walkable. The molten fall is the brightest thing in the frame and uplights the cliff. Purple-black storm.
"""),
    ('l04_wyrm_cliffs', """
THE BRIMSTONE SHELF. The WYRM CLIFFS under the Ashen Heights, seen from the upper sulphur terraces, looking
north-west. Ahead a wall of jagged black obsidian ridges and ledges rises in three big steps toward grey-black
highlands; at its foot, a large dark cave mouth in the cliff with a red glow inside (the Hellwyrm Roost). On the
nearest high ridge, right of centre, a HELLWYRM has landed: a demon dragon about 20 m long (as in image 6), black
scales with glowing lava cracks, a crown of bone horns, membranous wings half spread, standing in profile on the
ridge, clear silhouette against the sky. In the foreground, on the flat terrace: two scorched LIGHTNING CIRCLES, round
black burn marks about 6 m across with a glassy rim, one faintly glowing green-white. Purple-black storm, a fork of
green-white lightning behind the ridge. The dragon is the only creature.
"""),
])

batch('shelf_b', 'landmarks of the Brimstone Shelf, east and south (2 of 3)', [
    R_HIVE, R_KIT,
    kf('landmarks_b/l06_derelict.png', 'the Derelict, the pale Ancient hull overgrown with Kreegan flesh'),
    raw('d03_derelict', 'the Derelict interior: the pale Ancient alloy, panels and the cold blue lamps; the RUINS are '
        'made of this, with red flesh and violet arteries climbing it'),
    SHELF,
    raw('d10_storm_spire', 'the Storm Spire interior: an Ancient conductor taken over by the hive, green lightning'),
], 'landscape 1536x1024', [
    ('l05_ruins_approach', """
THE RUINS OF THE EATEN, the approach. Standing on the road where it enters the ruins, looking south-east. The ground
changes from sulphur crust to big buried pale hull plates (flat grey-white alloy panels set in the ground, cracked,
creep in the joints). Ahead, a cluster of five Ancient towers of different heights: each a tall slender block with
chamfered corners and large flat pale alloy panels, horizontal bands of rectangular windows glowing COLD BLUE, some
windows dark. Red flesh-creep with dark violet arteries climbs every tower from the ground, thick at the base,
thinning upward; purple-black chitin plates grow in the cracks. Between them, a broken low hull wall with a doorway.
Behind them all, taller than the rest: the ARCHIVE SPIRE, a round pale tower with a glowing blue top. A river of
molten metal glows across the far left. The storm sky above stays purple-black; blue light only in the windows.
"""),
    ('l06_archive_spire', """
THE RUINS OF THE EATEN, the ARCHIVE SPIRE half swallowed. Standing in a small plaza of pale buried hull plates at
its foot, looking up slightly (horizon low in the frame). The spire is a tall round tower of pale grey-white alloy
panels in clean horizontal bands, a ring of cold blue lamps every few storeys, a sealed round vault door at its base
glowing blue at the seams. The lower half is being swallowed: a great mass of red flesh membrane and violet arteries
has grown up its left side, wrapped by Kreegan bone ribs like a hand closing on it, with chitin plates bolted over
the flesh; the blue lamps there are dark or flickering through the flesh. The right side is still clean pale alloy.
Blue light against red: the two lights meet on the plaza floor. Purple-black storm above; a green-white bolt in the
distance. Lower third: the plaza, clear.
"""),
    ('l07_rib_causeway', """
THE BRIMSTONE SHELF, the RIB CAUSEWAY to the STORM SPIRE. Standing at the foot of the causeway on the coast, looking
east across the BURNING SEA, a sea of lava to the horizon, crusted with black floating slabs, bright. A causeway of
giant bone ribs runs straight out over the lava: a flat walkway deck of chitin plates carried by huge bone ribs
arching up on both sides at intervals, like the skeleton of a giant animal lying in the sea. At its far end, on a
black rock island: the STORM SPIRE, a tall Ancient conductor tower (pale grey-white alloy, tapered, with a crown of
metal prongs at the top) overgrown and wrapped by Kreegan chitin plates and horns, a GREEN-WHITE lightning bolt
striking its top, green glow on its prongs. Foreground: the coast, black basalt with a small glowing well. The storm
overhead, clouds lit orange from the sea below.
"""),
    ('l08_gun_ridges', """
THE BRIMSTONE SHELF, the GUN RIDGES shelling the road. Standing on the road on the Shelf, looking north at the
caldera's south rim. Across the middle distance runs a low ridge of black rock; along its crest stand four squat
Kreegan SIEGE TURRETS, each a hunched mound of purple-black chitin plates with a single thick horn barrel pointing
over the road, glowing at the muzzle; two of them are firing, each throwing a fireball that arcs over in a trail of
sparks. On the road in the foreground, two fresh impact craters burn. Behind the ridge rise the Crown's caldera
cliffs with horn spires on top, under a huge translucent RED DOME of energy; above it the black eclipsed sun with an
ember corona. The storm darkens the rest of the sky.
"""),
])

batch('crown', 'landmarks of the Crown (3 of 3)', [
    R_HIVE, R_KIT,
    kf('landmarks_b/l07_hall_of_sins.png', 'the Hall of Sins, the Kreegan temple'),
    raw('o04_crown_caldera', 'the Crown caldera painting: the hive city round the crashed ship under the eclipse'),
    (TWO / 'art/city_garrisoned.png', 'the approved Hornholt street painting: its city language and eclipse sky'),
    raw('d11_demon_gate', 'the Demon Gate interior: the Kreegan portal'),
    raw('d12_forsaken_palace', 'the Forsaken Palace interior: the nobles\' court'),
    raw('d14_brood_throne', 'the Brood Throne: the hive queen\'s seat'),
], 'landscape 1536x1024', [
    ('l09_crown_from_pass', """
THE CROWN, seen from inside the SOUTH PASS just after the shield has fallen. The party stands where the pass opens
into the caldera, on a broad paved road of black resin slabs with lava gutters along both sides; a dark Kreegan beacon
(a horn-framed pillar) stands at the left. Below and ahead the caldera opens: HORNHOLT, a dense hive city of
chitin-plated halls with bone-rib roofs and horn spires, lit by lava gutters, its six tall BROOD SPIRES standing out
above it. In the middle of the city, in a crater, the crashed HIVE-SHIP: a huge meteor-like hull of purple-black
chitin plates, its top split open, glowing orange inside. Beyond, the far caldera wall. No dome: the shield is gone,
only a few fading red embers in the air where it was. Sky: no storm; a crimson-and-charcoal sky with the BLACK
ECLIPSED SUN high over the city, a ring of ember corona round it.
"""),
    ('l10_demon_gate', """
THE CROWN, the DEMON GATE yard. A wide square yard of black resin paving inside the caldera, walled by chitin-plate
walls with horn braziers. At its far end stands the DEMON GATE: a colossal upright ring framed by two great curved
horns meeting at the top, its frame of purple-black chitin plates and bone, filled with a swirling portal of dark
SICKLY GREEN energy (the one reactor-green accent), edged with ember red. A broad ramp of steps leads up to it. Lava
gutters run along the yard edges toward it. No creatures. The black eclipsed sun with its ember corona above, crimson
and charcoal sky, the caldera's cliffs behind.
"""),
    ('l11_forsaken_palace', """
THE CROWN, the FORSAKEN PALACE on the caldera's north rim. Seen from the caldera floor below, looking north up at it.
A sheer caldera cliff of black basalt rises across the frame; on its rim stands the palace: the nobles' court, a tall
narrow Kreegan castle of purple-black chitin plates in a few big masses: a central keep crowned by a ring of tall
horns, two flanking horn towers, a great jaw gate in the middle facing a long switchback ramp that climbs the cliff.
Flesh-membrane banners hang flat between bone ribs on its walls. Lava falls from gutters at the cliff top in thin
bright lines. The black eclipsed sun with its ember corona hangs just above the keep. The road at the foot of the
cliff in the foreground, clear.
"""),
    ('l12_brood_throne_descent', """
THE CROWN, the BROOD THRONE descent in the north-east of the caldera. Standing on the paving at its edge, looking
north-east and down: a huge round pit in the ground about 60 m across, its walls ribbed with bone and lined with
chitin plates; a broad spiral ramp of resin slabs winds down its wall into a deep red glow at the bottom. At the near
side, framing the start of the ramp: two colossal curved horns rising out of the ground and meeting overhead like a
gate, with a massive round iris of chitin plates rolled open between them. Egg pods cluster on ledges down the pit
walls, glowing orange. The eclipsed sun with its ember corona in a crimson sky; the city's spires dark against it.
"""),
])

# The one regeneration of two landmarks (2026-11-25): l02 came out far too bright (mean 63, the sulphur filled the
# frame) and l07's causeway deck rose into a peaked hump that no one could walk on.
batch('fix_a', 'two landmarks of the Shelf (second attempt)', [
    R_HIVE, R_KIT,
    kf('landmarks_c/l10_gap_fort.png', 'the Brimstone Gap fort'),
    SHELF,
    raw('d10_storm_spire', 'the Storm Spire interior: an Ancient conductor taken over by the hive, green lightning'),
    (HERE / 'shelf_a/l02_sulphur_terraces.png', 'the FIRST attempt at l02: keep its layout, fix its light'),
    (HERE / 'shelf_b/l07_rib_causeway.png', 'the FIRST attempt at l07: keep its idea, fix the deck'),
], 'landscape 1536x1024', [
    ('l02_sulphur_terraces', IMAGES['l02_sulphur_terraces'].rstrip() + '\n' + """
SECOND ATTEMPT (image 6 was the first). It was far too bright: the sulphur filled the frame like daylight. This time
the sulphur crust is a DULL ochre-mustard, darkened by ash, bright yellow only in small patches near the vents and
where the fire columns light it; the terrace cliffs and the far ground are near-black rock; the sky is darker. Most of
the frame is dark; the fire columns and the vents are the bright parts.
"""),
    ('l07_rib_causeway', IMAGES['l07_rib_causeway'].rstrip() + '\n' + """
SECOND ATTEMPT (image 7 was the first). Its deck rose into a peaked hump like a roof. This time the camera stands ON
the start of the causeway: the deck is a FLAT, LEVEL walkway about 6 m wide of chitin plates, running straight away
from the viewer to the island, with a low edge on each side; the bone ribs rise from the lava on both sides of the deck
and arch up over it in pairs, getting smaller with distance. The Storm Spire at the end is large and clear, a third of
the frame's height.
"""),
])

# --------------------------------------------------------------------------------------------------------------- sky
batch('sky', 'the three sky stages of one view', [
    R_HIVE, R_KIT,
    kf('landmarks_c/l10_gap_fort.png', 'the Brimstone Gap fort'),
    SHELF,
    raw('o04_crown_caldera', 'the Crown under the eclipse: the black sun and ember corona of stage 2'),
    raw('o06_cleansed', 'the cleansed planet: the sky of stage 3 (dusk violet and amber, first stars, the hive dead)'),
], 'landscape 1536x1024', [
    ('s1_storm', """
STAGE 1, THE STORM (the map as the party finds it). The view from the middle of the Brimstone Shelf, standing on a
broad sulphur terrace, looking north-east toward the Crown. Foreground: the flat terrace top of sulphur-yellow crust
over black rock, a road of packed ash crossing it, the terrace's short cliff edge dropping on the right toward a lava
channel. Middle distance: a second and third terrace stepping up, a Kreegan pod glowing on one. Far distance: the
CROWN's dark caldera rim with horn spires on top, under a huge translucent RED DOME of energy; above it a black
eclipsed sun with a thin ember corona. Sky: a churning purple-black storm filling the sky, cloud undersides lit orange
from the lava below, two forks of green-white lightning, one striking the far terraces. Keep the sky in the top 45 %
of the frame and the horizon at the same height as in stages 2 and 3.
"""),
    ('s2_eclipse', """
STAGE 2, THE ECLIPSE (after the Third Ward falls). EXACTLY THE SAME VIEW as s1: same camera, same terraces, road,
pod, caldera rim and spires in the same places. What changes: the storm is gone: no lightning, no churning clouds.
The whole sky is now the Crown's: a crimson-to-charcoal sky with thin dark cloud bands, and the BLACK ECLIPSED SUN
larger and higher over the Crown with a bright ember corona and long faint corona streamers. The red dome is gone
(the shield has fallen); a few red embers drift where it was. The ground is lit by the lava and a dull crimson light.
"""),
    ('s3_cleansed', """
STAGE 3, CLEANSED (after the Hive Queen dies). EXACTLY THE SAME VIEW as s1 and s2. What changes: the sky clears to a
calm dusk as in image 6: deep violet above fading to a band of amber and dull orange at the horizon, the first stars
showing, a few thin dark clouds; no eclipse, no dome, no lightning. A dim orange sun low at the horizon behind the
Crown. The hive below is dead and cold: the pod is grey and dark, the spires unlit, the lava channels crusted over
dull red. The light is soft and low; still no blue daylight. The sky's top may be deep blue-violet like image 6.
"""),
], extra="""
The three images are ONE VIEW at three times. Generate s1_storm first. Then look at it with your image viewing tool
and generate s2_eclipse and s3_cleansed as EDITS of s1 (s1 as the input image), changing only the sky, the light, the
dome and what the text says changes; the terrain, road, pod and buildings stay in exactly the same places. If an edit
drifts, redo it once from s1.
""")

# --------------------------------------------------------------------------------------------------------- materials
batch('materials', 'ground material board', [
    R_HIVE, R_KIT,
    (KF / 'materials/m01_terrain_board.png', 'the approved terrain board of map 1: paint this board in the same manner'),
    SHELF,
    raw('d03_derelict', 'the Derelict interior: the pale Ancient alloy and hull panels'),
], 'landscape 1536x1024', [
    ('m01_new_ground', """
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
""")])


# ------------------------------------------------------------------------------------- dungeon key rooms (from K3b)
ROOM = """
Every room here is an indoor dungeon room built from flat faces: walls of flat chitin plates in triangles framed by
chitin girders (thick angular beams of purple-black chitin), flesh membrane panels stretched flat inside girder
frames, ceilings of bone ribs over flat panels, floors of large triangle-tiled basalt or flesh. Channels of lava or
glowing ichor run in straight or gently curved troughs. Rooms have clear floor area to fight in, clear doorways
(iris or jaw doors, rib arches) and readable heights (ceiling 4-12 m). No sky. Camera at eye height. Every face
carries its material texture; the light comes ONLY from the channels, braziers, lamps and pods named, it pools round
them and the upper walls and corners fall to near black.
"""


OPEN_SKY = """
Exception: rooms marked OPEN TO THE SKY have no ceiling; above their walls is the Crown's sky (black eclipsed sun with
an ember corona, crimson and charcoal clouds), and only their walls and the lava and fires light them.
"""
KF_ROOM = kf('d04/d04_b_spawning_hall.png', 'a key room of a map-1 dungeon: the finish and light of every room')

batch('d11', 'D11 the Demon Gate, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d11_demon_gate', 'the first Demon Gate painting (the concept): keep its idea, make it buildable'),
    (HERE / 'crown/l10_demon_gate.png', 'the approved outdoor view of the Demon Gate: the same horn-crowned ring'),
], 'landscape 1536x1024', [
    ('d11_a_gate_yard', """
THE GATE YARD, OPEN TO THE SKY. Standing in the mouth of the passage from the gatehouse, looking north across a walled
court about 35 m wide and 30 m deep. Its walls, 12 m high, are bays of purple-black chitin plates between chitin piers
on a dark basalt foot, horn spines along the wall top. The floor: paths of dark obsidian slabs between beds of
lava-cracked plates; four narrow lava runnels run straight north between the paths. Left: two ranks of SPAWNING
CRADLES (each a ribbed bone cradle about 4 m long, a flesh sling inside), with horn fire bowls at the ranks' ends.
Right middle: a Kreegan siege engine (a squat chitin catapult with a horn arm). At the far end a broad stair of twelve
steps rises to the DEMON GATE on its dais: a colossal ring of horn and chitin with a horn crown, filled with a slowly
turning FIRE VORTEX (orange and red) in whose centre another world shows: a green sky over dark hills. The eclipsed
sun above the gate. No creatures.
"""),
    ('d11_b_anchor', """
THE SOUTH-WEST ANCHOR, a bastion room about 12 m square and 10 m high with a ceiling of chitin panels between bone
ribs. Seen from its doorway, looking west. In the centre, in a round sunken SOCKET ringed with glowing lava and a raised
bone lip, stands the ANCHOR HORN: a single huge curved horn about 2 m thick and 9 m tall, its surface veined with
glowing orange-red lines. From its tip a thick chitin cable runs up and out through a slot high in the far right
corner of the wall. Before it stands a PIT LORD, the room's guard: a huge horned demon brute about 4 m tall in
purple-black chitin armour plates with a bone scythe, facing the viewer (the only creature). Walls: chitin plate bays
on a rough basalt foot. The lava ring and the horn's veins are the only light; the corners fall to black.
"""),
    ('d11_c_cradle_hall', """
THE CRADLE HALL, the gate's spawning works under the east side: a hall about 17 m wide and 19 m long, low (4.5 m),
seen from the foot of the stair looking east down its length. Twelve SPAWNING CRADLES in three ranks of four (each a
ribbed bone cradle about 4 m long holding a sling of red flesh, a thick flesh cord rising from it into the ceiling)
with walkways of chitin plates between the ranks over a floor of red flesh. Four of the cradles are live: clusters of
glowing eggs in them. Walls: chitin plate bays with flat red flesh membrane panels in chitin girder frames; ceiling of
stretched skin. Light: sickly green bile glowing in the cradles and four pale-red glow sacs on the walls; the hall's far
end falls to near black.
"""),
    ('d11_d_portal_dais', """
THE PORTAL DAIS, OPEN TO THE SKY. Standing at the top of the twelve-step stair on a broad dais of obsidian slabs, looking
north and up at the DEMON GATE that fills the north wall: a ring of horn and chitin about 15 m across, its horn crown 20
m high, bone hooks round its rim, its face a slowly turning FIRE VORTEX (orange and red, glowing) with another world in
its centre (a green sky over dark hills). Four thick chitin cables run from the ring's quarters out to the left and
right walls. Horn fire bowls at the dais corners. The eclipsed sun above. No creatures.
"""),
], extra=ROOM + OPEN_SKY)


# The one regeneration of two D11 rooms (2026-11-25): d11_a's siege engine came out as a wooden catapult on spoked
# wheels; d11_c was too dark to read (mean 21 against the indoor 26-46).
batch('d11_v2', 'D11 the Demon Gate, two key rooms (second attempt)', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d11_demon_gate', 'the first Demon Gate painting (the concept): keep its idea, make it buildable'),
    (HERE / 'd11/d11_a_gate_yard.png', 'the FIRST attempt at d11_a: keep everything but the siege engine'),
    (HERE / 'd11/d11_c_cradle_hall.png', 'the FIRST attempt at d11_c: keep its layout, fix its light'),
], 'landscape 1536x1024', [
    ('d11_a_gate_yard', IMAGES['d11_a_gate_yard'].rstrip() + '\n' + """
SECOND ATTEMPT (image 5 was the first). Its siege engine was a wooden catapult on spoked cart wheels: never wood,
never wheels. This time the siege engine is GROWN, not built: a squat hunched mound of purple-black chitin plates
resting directly on the ground on four short claw feet, with a single long curved horn arm folded back over it and a
bone cup at the arm's end. Everything else as in image 5.
"""),
    ('d11_c_cradle_hall', IMAGES['d11_c_cradle_hall'].rstrip() + '\n' + """
SECOND ATTEMPT (image 6 was the first). It was so dark the room could not be read. This time the glow sacs and the
green bile light the walls and the floor near them clearly, the walkways and the nearer cradles are readable, the
flesh ceiling catches some red light; only the far end and the corners fall to black.
"""),
], extra=ROOM)

batch('d10', 'D10 the Storm Spire, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d10_storm_spire', 'the first Storm Spire painting (the concept): keep its idea, make it buildable'),
    raw('d03_derelict', 'the Derelict interior: the pale Ancient alloy, panels and the cold blue lamps (the lower '
        'spire is made of this)'),
    (HERE / 'shelf_b/l06_archive_spire.png', 'the approved Ruins painting: Ancient alloy being swallowed by the hive'),
], 'landscape 1536x1024', [
    ('d10_a_coil_well', """
THE COIL WELL, from its floor, looking up (this one image tilts the camera up about 30 degrees). A square shaft about
15 m wide and 35 m tall. In its centre rises the CONDUCTOR COIL: an octagonal column about 4.5 m across, built of
stacked drums, tall drums of pale grey-white Ancient alloy alternating with thin drums whose strips glow, from the
floor to far above; round its lower half a winding of flat floating ring-platforms; higher up, Kreegan horn struts
bolted onto it. The walls of the shaft show the spiral climbing round it: wide balcony windows with low parapets at
four heights, one above the other. The walls change with height: pale Ancient alloy panels with cold blue lamps at the
bottom, alloy overgrown by red flesh and violet veins in the middle, purple-black chitin and horns at the top. Light:
GREEN-WHITE glow from the coil, flaring; four glowing grates in the floor at the coil's foot. Floor: alloy deck ringing
the coil's base.
"""),
    ('d10_b_relay_room', """
THE RELAY ROOM, an octagonal Ancient relay chamber about 13 m across and 8 m high, seen from its door. Walls of pale
grey-white Ancient alloy panels in large clean sections with a glowing cold-blue trim strip running round the room at
waist height and four rectangular lamp panels on alternate walls (cold blue). Floor of alloy deck plates. On the far
(east) side: a big Ancient CONSOLE, a sloped pale desk with a glowing cold-blue screen. Two CORRUPTED SENTINELS flank
it, as dressing: tall dead Ancient guard machines (pale alloy bodies, one dark eye each) with red flesh grown into
their joints. No other creatures. Cold blue light pools round the console and lamps; the ceiling is dark.
"""),
    ('d10_c_chitin_ramp', """
THE CHITIN RAMP near the top of the spire (the concept's view). A ramp about 5 m wide climbing away from the viewer and
turning a corner to the right, its floor of purple-black chitin plates sloping up. Left: the outer wall of chitin plates
with tall narrow SLIT WINDOWS every few metres, through which the purple-black storm and green-white lightning flash
over the lava sea far below. Right: a low parapet topped with horn spikes, and over it a wide balcony opening onto the
COIL WELL: the conductor coil (pale alloy drums with Kreegan horn struts, glowing green-white) rises past the opening
a few metres away. Ceiling of chitin panels sloping with the ramp, bone ribs every few metres. Two horn fire bowls at
the corner. Light: the coil's green-white glow, the fire bowls and the lightning at the slits.
"""),
    ('d10_d_storm_crown', """
THE STORM CROWN, the top of the spire, OPEN TO THE STORM (no ceiling). A broad round platform of dark obsidian and
chitin plates about 25 m across, its rim a parapet of chitin with horn spikes; beyond the rim, only the storm. Out of
the platform's centre rises the TIP OF THE CONDUCTOR COIL (pale alloy drums with horn struts), carrying at its top
WARD HEART III: a large glowing red faceted crystal shaped like a real heart organ, held in a cage of bone ribs; a
column of red-white light rises from it into the clouds. On the far side a low stepped dais of chitin. Four horn
pedestals on the rim. Eight round strike plates set in the floor, two of them glowing. Sky: a churning purple-black
storm, lit from below orange by the lava sea, green-white lightning striking the coil. No creatures.
"""),
], extra=ROOM + """
Exception: The Storm Crown is OPEN TO THE SKY, and the Chitin Ramp's slit windows show the sky: there the sky is the
STORM (purple-black clouds, green-white lightning, lit orange from the lava below).
""")


batch('d08', 'D08 the Hellforge, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d08_hellforge', 'the first Hellforge painting (the concept): keep its idea, make it buildable'),
    (HERE / 'shelf_a/l03_hellforge.png', 'the approved outdoor view of the Hellforge'),
], 'landscape 1536x1024', [
    ('d08_a_smelting_floor', """
THE SMELTING FLOOR (the concept's view), from the foot of the slag ramp looking south along the hall, about 18 m wide,
21 m long and 9 m high. Down the middle runs a raised walkway of triangle-tiled chitin plates, straight away from the
viewer; on each side of it a sunken channel of bright molten metal. On the side floors, two pairs of anvils under DROP
HAMMERS: square iron blocks hanging on heavy chains from the ceiling beams. Over each channel hangs a CRUCIBLE on
chains, one tilted and pouring a bright stream of molten metal into the channel. Walls: bays of red flesh panels framed
by purple-black chitin piers with bone horn tusks on them; horned rib arches span the hall over the walkway. Four green
capacitor lanterns (green glass in chitin cages) on the corner piers. At the far end a stair glows orange. The channels
and the pour are the light; the vault falls to black.
"""),
    ('d08_b_anvil_hall', """
THE ANVIL HALL, the Forgemaster's hall, seen from its jaw door looking south. An octagonal hall about 22 m wide and
18 m deep, 12 m high at its centre under horned rib arches. In the middle a stepped dais of chitin plates with a huge
anvil on top; standing at it, THE FORGEMASTER (the only creature): a hulking Kreegan smith about 4 m tall, red demon
body in purple-black chitin armour, a heavy apron of scorched pale hull plates, a great thunder maul in his hands,
inside a faint green shimmering dome of energy. Four narrow trenches in the floor glowing GREEN under iron grates run
from the side walls into the dais. Behind him in the south wall: the GREAT FORGE, a wide forge mouth behind an iron
grille with a curtain of lava falling behind it, bright. Two drop hammers over anvils at the sides; two squat chitin
siege turrets in the far corners. Walls of scorched iron panels between chitin piers.
"""),
    ('d08_c_capacitor_bay', """
A CAPACITOR BAY, a small square room about 7.5 m across and 4.5 m high under a dome of chitin ribs, seen from its door
looking west. In the centre, on a three-step plinth of iron grating: the CAPACITOR COLUMN, a pillar about 3.5 m tall of
purple-black chitin bands round green glass, crackling inside, GREEN-WHITE electric arcs jumping from it to two curved
horn electrodes set into the side walls. A narrow trench under a grate, glowing green, runs from the plinth out of the
room toward the viewer. Walls: chitin plates over a band of scorched iron panels. The column is the only light: green-
white on everything near it, the corners near black.
"""),
], extra=ROOM)


# The one regeneration of two D10 rooms (2026-11-25): d10_a was lit evenly like daylight (mean 75, saturation 0.29),
# and d10_d's Ward Heart came out as a heart symbol.
batch('d10_v2', 'D10 the Storm Spire, two key rooms (second attempt)', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d10_storm_spire', 'the first Storm Spire painting (the concept): its darkness and green light'),
    (HERE / 'd10/d10_a_coil_well.png', 'the FIRST attempt at d10_a: keep its layout, fix its light'),
    (HERE / 'd10/d10_d_storm_crown.png', 'the FIRST attempt at d10_d: keep its layout, fix the Ward Heart'),
], 'landscape 1536x1024', [
    ('d10_a_coil_well', IMAGES['d10_a_coil_well'].rstrip() + '\n' + """
SECOND ATTEMPT (image 5 was the first). It was lit evenly from everywhere, like daylight, and washed out. This time
the shaft is DARK: the only light is the coil's green-white glow (strong on the coil and the nearest wall faces, fading
with distance), the floor grates, and a few small cold-blue lamps at the bottom; the upper shaft, the far walls and the
corners fall to near black, the flesh and chitin up there only caught by green rim light. Strong colour, deep shadow.
"""),
    ('d10_d_storm_crown', IMAGES['d10_d_storm_crown'].rstrip() + '\n' + """
SECOND ATTEMPT (image 6 was the first). Its Ward Heart was the heart symbol. This time the Ward Heart is a faceted
crystal shaped like a REAL heart organ: an irregular lumpy mass with stubs of thick vessels at its top, never the
symmetric two-lobed symbol. The platform is darker: lit by the heart's red, the coil's green and the lightning only.
"""),
], extra=ROOM + """
Exception: The Storm Crown is OPEN TO THE SKY: there the sky is the STORM (purple-black clouds, green-white lightning,
lit orange from the lava below).
""")

CAVE = """
D09 is a volcanic CAVE, not a hive: its walls are built of three bands of flat faces: a glowing cracked-crust foot,
rough black basalt, and dressed columnar basalt (tall hexagonal columns) above; floors of cracked crust; the only
Kreegan building is a chitin-and-flesh arch on the way in.
"""
batch('d09', 'D09 the Hellwyrm Roost, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d09_hellwyrm_roost', 'the first Hellwyrm Roost painting (the concept): keep its idea, make it buildable'),
    (HERE / 'shelf_a/l04_wyrm_cliffs.png', 'the approved outdoor view of the Wyrm cliffs and a Hellwyrm'),
], 'landscape 1536x1024', [
    ('d09_a_roost', """
THE ROOST (the concept's view), from a gallery opening high on the east side of a huge cavern about 25 m wide, 36 m long
and 18 m high, looking west. Below the gallery: a flat rock shore, then a LAVA LAKE filling the cavern floor. Out of the
lava stand three round flat-topped basalt PERCHES, linked to the shore, to each other and to a long ledge along the far
wall by narrow rock bridges on basalt arches. On the far wall's ledge, asleep, coiled: the CINDER MATRIARCH, a huge
demon dragon (black scales with glowing lava cracks, a broken crown of bone horns, molten belly plates), the only
creature. Lava falls pour down the left and right walls of columnar basalt into the lake. The lava is the light;
the vault is black.
"""),
    ('d09_b_whelp_warrens', """
THE WHELP WARRENS, a low cave about 15 m wide, 10 m deep and 5 m high, seen from the top of a tunnel looking north.
In the floor of cracked crust: three round NEST HOLLOWS ringed with bones, each holding a few large eggs glowing
orange-red from within, and in each a small Hellwyrm WHELP asleep, curled (black scales, lava cracks, small bone
horns, about 3 m long); at the back a bigger drake asleep against the wall. Walls of rough basalt over a glowing crust
foot. The eggs are the only light.
"""),
    ('d09_c_lava_falls_grotto', """
THE LAVA FALLS GROTTO, a long cave about 25 m long and 10 m wide, seen from the foot of a descent looking south across
it. Along the far (south) wall FOUR LAVA FALLS pour from openings high in the columnar basalt into a straight lava
channel running the length of the wall. Four tall hexagonal basalt pillars stand on the cave floor between the viewer
and the falls. In the middle a raised basalt step reached by a short flight of rough steps. Three small glowing cinder
vents (cones of crust) in the floor. The falls and the channel are the light; columns cast long shadows toward the
viewer; the ceiling is black.
"""),
], extra=ROOM + CAVE)

batch('d12', 'D12 the Forsaken Palace, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d12_forsaken_palace', 'the first Forsaken Palace painting (the concept): keep its idea, make it buildable'),
    (HERE / 'crown/l11_forsaken_palace.png', 'the approved outdoor view of the Forsaken Palace'),
], 'landscape 1536x1024', [
    ('d12_a_court_of_horns', """
THE COURT OF HORNS (the concept's view), from inside the great doors looking north down a hall about 24 m wide, 20 m
deep and 12 m high. The floor is mirror-polished black obsidian reflecting the fire; inlaid in it, a large gilded
twelve-pointed STAR (the duelling circle). At the far end a dais of six shallow steps holds THREE HORN THRONES, the
centre one tallest, all empty. Bone-rib vault overhead with a ring of membrane skylight over the star (dark red, no sky
visible). Each side wall has four shallow arched niches where lava falls glow behind bone grilles. Long flat membrane
banners hang between the niches. Gilded bone trim on black chitin. No creatures.
"""),
    ('d12_b_bridge_of_fangs', """
THE BRIDGE OF FANGS, from the portico door looking north. The whole room is a chasm of lava about 12 m wide and 16 m
long, 4 m below the door; across it runs ONE narrow bridge of fused bone about 3 m wide, its edges lined with low
fang spikes, straight to the double doors of the far hall. On the bridge stand two PIT LORDS facing the viewer, one
near and one far (huge horned demon brutes in purple-black chitin armour, bone scythes), the only creatures. Chitin
plate walls rise from the lava. Braziers at each end of the bridge. The lava lights everything from below.
"""),
    ('d12_c_mraals_pit', """
LORD MRAAL'S PIT, a fighting pit under the court: from a doorway on a ledge looking east and down into it. A
rectangular pit about 11 m by 7 m sunk 3 m below a surrounding ledge; its floor of ash-grey sand and ash, its walls of
chitin plates; low bone railings round the ledge; two flights of steps down into the pit at opposite corners. A ring
of small braziers on the pit floor and four fire bowls on the ledge. Bone and chain hooks on the walls. The pit is
empty. Fire is the only light.
"""),
], extra=ROOM)

batch('d13', 'D13 the Hive-Ship, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d13_hive_ship', 'the first Hive-Ship painting (the concept): keep its idea, make it buildable'),
    (HERE / 'crown/l09_crown_from_pass.png', 'the approved view of the Crown with the crashed hive-ship'),
], 'landscape 1536x1024', [
    ('d13_a_reactor_heart', """
THE REACTOR HEART (the concept's view): the ship's core, a square hall about 19 m across and three decks (22 m) tall,
seen from a doorway on its west side looking east along a causeway. The causeway (about 2.5 m wide, low spiked chitin
parapets) crosses pits of glowing red-orange ichor to a central round dais of obsidian. On the dais: the REACTOR, a
molten glowing orb about 6 m across held in a cage of curved horn ribs, and before it an empty high-backed THRONE of
chitin facing the viewer, with two green-glass conduit pylons on either side. The walls rise in three tiers of chitin
arcades with balconies. High in the far corner the shell is torn open, showing the eclipsed sun. The reactor is the
light.
"""),
    ('d13_c_bio_forge', """
THE BIO-FORGE, a hall about 13 m wide and 12 m long, two decks (11 m) tall, seen from its door looking south. In the
centre on a low platform: a flesh ANVIL-ORGAN, a squat red-flesh mass with a chitin top plate, under a huge HORN
HAMMER hanging on thick sinew cables from the ceiling. Narrow channels of glowing red-orange ichor run round the
platform. Along the side walls, racks of chitin girders holding half-grown Kreegan carapaces (empty armoured shells,
purple-black). Walls of flesh panels in chitin girder frames. The channels and the anvil's glow are the light.
"""),
    ('d13_d_hive_corridor', """
THE HIVE CORRIDOR (the Might and Magic VI Hive homage, image 1): a straight corridor about 2.5 m wide and 3 m high,
seen from its west end looking east along it for 20 m. Walls of red flesh membrane panels veined with violet, each set
in a frame of purple-black chitin girders; a bone rib arch crosses the ceiling every 2 m; floor of triangle-tiled
chitin. Glow sacs on the walls give a pale red light; at the far end, the warm light of a great hall. Very close to
image 1's materials and proportions, but built from flat faces.
"""),
    ('d13_e_shell_crack', """
THE SHELL CRACK, where the ship's shell split on impact: a tall hall about 20 m wide and 12 m high, seen from its south
door looking north and slightly up. The roof is torn open in a ragged gap over the far half of the hall, through
which the black eclipsed sun with its ember corona shows in a crimson sky. The walls show the hull in section, in
clear horizontal layers: an outer shell of black basalt, then purple-black chitin, then red flesh. Rubble mounds of
broken chitin plates on the floor. Down the north wall a sheet of glowing red ichor seeps. The sky and the seep are
the light.
"""),
], extra=ROOM + OPEN_SKY)

batch('d14', 'D14 the Brood Throne, key rooms', [
    R_HIVE, R_KIT, KF_ROOM,
    raw('d14_brood_throne', 'the first Brood Throne painting (the concept, with the Hive Queen): keep its idea, make '
        'it buildable'),
    (HERE / 'crown/l12_brood_throne_descent.png', 'the approved outdoor view of the Descent'),
], 'landscape 1536x1024', [
    ('d14_a_brood_throne', """
THE BROOD THRONE (the concept's view), from the west end of a causeway looking east. A round cavern about 27 m across
and 17 m high with a floor of LAVA. A straight causeway lined with bone tusks leads to a round flat platform of cracked
obsidian in the middle; four smaller round niches, each ringed with tusks and holding a pulsing egg sac on a root
stalk, are joined to the platform by narrow rib bridges. On the far side, fused into a wall of red flesh: THE HIVE
QUEEN, the only creature: a colossal Kreegan queen (as in image 4), her swollen glowing abdomen rooted into the wall,
thick roots rising from her into the ceiling, chitin-armoured upper body with many limbs and a horned crown. Four
flesh mouths (brood vents) in the walls. The lava and the Queen's glow are the light.
"""),
    ('d14_b_root_nexus', """
THE ROOT NEXUS, a hall about 22 m wide and 14 m deep, 10 m high, seen from the top of a slope looking north. Six
enormous ROOT COLUMNS, each thick as a tower, come down from the ceiling round the middle and plunge into the floor:
dark red fibrous flesh with violet veins, glowing red ichor seeping down them. The north wall is the ROOT GATE: a knot
of roots as thick as towers twisted shut. Walls and floor of flesh over basalt. Four glow sacs. No creatures.
"""),
    ('d14_c_tar_fens', """
THE TAR FENS, a cavern about 16 m wide and 18 m deep, seen from a passage mouth looking west. Its floor is a lake of
black glossy TAR with a narrow rocky shore. Three narrow root bridges (pale bone and root, flat-topped) cross the tar
to a small round island in the middle, on which ROOT HEART I pulses: a large faceted red organ about 3 m tall, glowing
bright red, roots running from it to the walls. Glow sacs on the roots along the walls. The Heart is the light; the
tar reflects it.
"""),
    ('d14_d_seam_hall', """
THE SEAM HALL in the planet's crust, about 22 m wide and 12 m deep, 4 m high with a higher middle (6 m), seen from the
foot of a long slope looking north. A channel of LAVA crosses the hall left to right; two narrow flat basalt bridges
span it. The walls are raw black basalt with glowing lava seams, braced every 3 m by Kreegan shoring: thick angular
chitin girder frames. At the far side, a dark sinkhole opening in the floor. The lava is the light.
"""),
], extra=ROOM)


def command(name):
    refs, _ = BATCHES[name]
    out = REL / name
    args = ' '.join(f'-i {p}' for p, _ in refs)
    return (f'level_generation/creatures/claude_shared/codex_slot.sh codex exec "Follow the brief in {out}/BRIEF.md '
            f'exactly. The attached images are its references in order. Produce the images with your built-in image '
            f'generation tool and save them as specified." -c model_reasoning_effort=medium -C {REPO} '
            f'-s workspace-write --add-dir /home/pjasicek/.codex/generated_images -o {out}/codex_last_message.md '
            f'{args} < /dev/null > {out}/codex_run.log 2>&1')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--cmd':
        print(command(sys.argv[2]))
    else:
        for name, (refs, text) in BATCHES.items():
            for p, _ in refs:
                assert (REPO / p).exists(), p
            (HERE / name).mkdir(exist_ok=True)
            (HERE / name / 'BRIEF.md').write_text(text)
            print('wrote', REL / name / 'BRIEF.md')
