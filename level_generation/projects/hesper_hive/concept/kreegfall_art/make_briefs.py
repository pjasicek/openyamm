#!/usr/bin/env python3
"""Write the Codex image briefs for Kreegfall's concept art (lane K2) and print each batch's run command.

    python3 make_briefs.py            writes <batch>/BRIEF.md for every batch
    python3 make_briefs.py --cmd X    prints the codex command for batch X (refs attached in brief order)

The places, wells, dungeons and Hall of Sins wings come from concept/two_maps/design.py (MAP, FONTS, HALL_WINGS).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
REL = HERE.relative_to(REPO)
HH = REL.parents[1]                         # level_generation/projects/hesper_hive
RAW = HH / 'concept/art/raw'
TWO = HH / 'concept/two_maps'

R_HIVE = (HH / 'concept/art/ref_mm6_hive.png', 'the Might and Magic VI Hive, the MATERIAL reference: purple-black '
          'chitin plates tessellated in triangles, red flesh membrane veined with violet, bone ribs')
R_KIT = (RAW / 's02_kit.png', 'the Hesper kit sheet: the building parts everything is made of (horn spire, bone cage, '
         'egg pods, chimney, rib-and-flesh jaw gate, chitin plate wall, membrane banner, horn brazier, crashed pod), '
         'with their finish')
R_CAMP = (TWO / 'art/war_camp.png', 'the approved Ashgate war camp painting: match its palette, light, ground and '
          'finish for consistency')


def raw(name, what):
    return (RAW / f'{name}.png', what)


COMMON = """Read `level_generation/projects/hesper_hive/concept/art/STYLE.md` and apply it to every image.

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
"""

NEVER = """## Never

A blue sky or blue daylight; cheerful light; white sunbeams; people, figures, creatures or monsters (unless an image
asks for one); text, letters, numbers, labels, runes, UI, a frame, a border, a watermark or a signature; a plain box,
cube, barn, shed, Quonset hut, silo or plain cylinder as a building; wood, planks, rope, cloth tents, metal hoops,
brick or cut-stone masonry; fine filigree, lace or tiny ornament no game could model; clutter covering the ground;
volumetric fog or mist hiding the ground; floating or unsupported structures.
"""


def header(batch, title, refs, count, size, extra=''):
    ref_lines = '\n'.join(f'({i}) {what}' for i, (_, what) in enumerate(refs, 1))
    return f"""# Kreegfall concept art: {title}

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


def batch(name, title, refs, size, images, extra=''):
    BATCHES[name] = (refs, header(name, title, refs, len(images), size, extra) +
                     ''.join(f'\n## {iid}\n\n{text.strip()}\n' for iid, text in images))


# ---------------------------------------------------------------------------------------------------------- the map
batch('map', 'the illustrated overhead map', [
    R_HIVE, R_KIT, R_CAMP,
    raw('o00_arrival', 'the arrival painting: the mood and palette of the land'),
    (HERE / 'map/layout_render.png', 'the LAYOUT: a flat diagram of the map. Its positions are binding'),
], 'square 1024x1024', [('kreegfall_atlas', """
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
""")], extra="""
This one image is an exception to the eye-height rule: it is a straight top-down view.
""")

# --------------------------------------------------------------------------------------------------------- landmarks
WELL = (TWO / 'art2/ichor_well.png', 'the approved ichor well design (the Well of Fury and every other well)')
CASKS = (TWO / 'art2/ichor_casks.png', 'the approved ichor stat casks')
FOUNT = (TWO / 'art2/hive_fount.png', 'the approved hive fount design')
POOL = (TWO / 'art2/ichor_pool.png', 'the approved hive ichor: glossy oxblood, glowing violet-red from within')

batch('landmarks_a', 'landmarks of the Cinder lowlands (1 of 3)', [
    R_HIVE, R_KIT, R_CAMP,
    raw('o00_arrival', 'the arrival painting from Gate Mesa: keep its mood, simplify its shapes'),
    raw('o01_cinder_reach', 'the Cinder road painting: the charcoal ash ground'),
    WELL, CASKS,
], 'landscape 1536x1024', [
    ('l01_gate_mesa', """
The view the party sees on arrival, from GATE MESA, looking east-north-east over the Cinder lowlands. The party stands
on the flat top of a high basalt table (about 25 m above the plain), its surface cracked dark basalt slabs with thin
lava seams. Left foreground, cut by the frame: the pale Ancient gate ring, a smooth bone-white ring taller than a
house standing upright on a low round plinth, its energy faded to a faint cold glow (simpler than in image 4: a clean
torus with a few large segments). Right: the mesa's edge drops in a sheer cliff to the EMBER SEA, a lava sea
stretching to the horizon, crusted with black slabs, bright. Ahead: a road of packed ash ramps down the mesa's
side to the plain. Middle distance on the charcoal plain: the FALLEN POD, a cracked hive pod glowing orange in its
crater. Further, slightly left: ASHGATE, a ring of pale bone tusks round red rib domes, the crucible chimney's smoke
rising. On the horizon, small: the horn spires of the Hall of Sins. A meteor trail in the oxblood sky.
"""),
    ('l02_fallen_pod', """
The view from the rim of the FALLEN POD's crater, looking down into it. The crater is about 50 m across, a bowl of
black ash and basalt with a raised rim of thrown-up basalt slabs; a broad ramp of rubble leads down to its floor on
the near side. In the middle lies the pod: a meteor-like hive pod, a long tapered hull of purple-black triangular
chitin plates as big as a two-storey house (the crashed pod in image 2, bigger), split open along its top. Inside,
glowing orange-red flesh chambers and an ember glow that lights the crater walls from below. Lava has pooled in a
ring of cracks round the hull. Beyond the far rim: the dark charcoal plain and the oxblood sky. No creatures.
"""),
    ('l03_ashgate_square', """
A second view of ASHGATE (the camp in image 3), from inside its central square. The square is a wide open space of
packed charcoal ash with thin lava seams. In the middle, the WELL OF FURY: the ichor well of image 6 (chitin rim,
bone ribs closing over it like a hand, one horn dripping ichor, glowing violet-red), larger, about four metres across.
Left: two brood domes of image 3 (bone ribs arching over red flesh membrane, chitin plate seams, a glowing doorway).
Back left: the crucible chimney (the chimney of image 2), a squat flared tower of chitin plates with fire at its top
and a glowing doorway at its foot. Right: the kennel hive, a long bone-cage hall with a jaw door. Along the back: the
camp's palisade of huge curved bone tusks. In front of the right building: the camp's ichor stores, a row of seven
glowing stat casks (image 7). The camp is EMPTY: no demons, no hounds. Fires burn in horn braziers.
"""),
    ('l04_strike_field', """
The view along the STRIKE FIELD, the scorched shore of the Ember Sea, looking east. Left and ahead: a black, cratered
plain; four or five old meteor craters (round bowls 10-25 m across with raised rims, some still glowing in their
centres), two burnt-out pods half buried and cold. One fresh crater smoking. Right: the shore drops a few metres to
the EMBER SEA, bright lava to the horizon; out in it, a single flat-topped rock island with a small chitin hoard chest
on it (the lava-island cache). On the shore in the middle distance, small: the FURNACE WELL, an ichor well (image 6)
glowing orange. In the oxblood sky: two meteor trails falling toward the field, their glow on the ground.
"""),
])

batch('landmarks_b', 'landmarks of the middle and the Creepmire (2 of 3)', [
    R_HIVE, R_KIT, R_CAMP,
    raw('o02_creepmire', 'the Creepmire painting: the flesh-creep ground and the ridge'),
    raw('d03_derelict', 'the Derelict interior: the pale Ancient starship material'),
    raw('d05_hall_of_sins', 'the Hall of Sins interior: horn pillars, braziers, the temple\'s language'),
    FOUNT, POOL,
], 'landscape 1536x1024', [
    ('l05_glassfall', """
The view into GLASSFALL from its southern edge, looking north. A forest of black volcanic glass: tall faceted shards
of glossy obsidian standing out of the ground like trees, 6-15 m tall, each a simple prism of a few large flat facets
with sharp edges, leaning slightly, spaced wide enough to walk between (a clear path of charcoal ash winds into it).
Behind the forest, filling the left and the background: the GLASS WALL, a sheer black obsidian cliff rising far above
the shards, its face made of huge glossy vertical facets. At the forest's far end, at the cliff foot: a dark cave
mouth in the glass (Ashjaw's den), faint red glow inside. Lava cracks at the shards' feet uplight their facets with
orange; the facets reflect violet-red. Ashkites (small) are not shown.
"""),
    ('l06_derelict', """
The view of THE DERELICT from the approach road on the plain. Ahead and right, the ground ends at THE RIFT: a sheer
chasm whose far wall rises on the right, a thin lava river glowing deep below. Over the Rift's lip lies the Derelict,
an Ancient starship hull about 80 m long: smooth pale grey-white plates in large clean panels, a long tapered body
with a broken stern, its bow hanging out over the chasm, the near side torn open showing dark decks. Kreegan red
flesh-creep and violet veins have grown over its stern and down into the ground. A small Kreegan camp at its foot:
two glowing stat casks and a horn brazier. The road leads to a gap in the hull. The pale hull is the brightest
shape in the frame, uplit orange from the rift, cold violet on top.
"""),
    ('l07_hall_of_sins', """
The HALL OF SINS seen from its forecourt, the road arriving from the south. A Kreegan temple the size of a cathedral,
L-shaped in plan: the long nave runs away from the viewer on the left, its roof a ridge of huge bone ribs vaulting
over walls of purple-black triangular chitin plates; the shorter wing turns off to the right at the far end. At the
front, facing the viewer: a high gable wall of chitin plates framed by two great curved horns, and in it a jaw door
(a tall arched opening lined with bone teeth), glowing red inside, reached by a broad flight of steps. Four horn
spires rise at the corners, the tallest over the crossing. A row of horn braziers lines the forecourt; a shallow lava
moat crossed by a rib bridge in front of the steps. Big masses only: it must read as one modelled building.
"""),
    ('l08_ichor_mere', """
The view across the ICHOR MERE from its south shore. A lake of hive ichor (image 8: glossy dark oxblood, glowing
violet-red from within, not lava, not water) fills the middle of the frame, its shore of red flesh-creep and black
basalt. A low sinew bridge (thick pale cables and bone struts, a walkable deck) crosses it from near left toward the
far shore. Behind the mere, filling the background along the foot of the steep flesh-and-bone CREEP RIDGE: the
LEVIATHAN FOSSIL, a colossal skeleton lying on its side, a spine with huge ribs arching up like a row of cathedral
vaults, receding to the right where its enormous skull lies; the skull's eye socket is a dark doorway with a red
glow (the Ossuary). On the far shore, small: the hive fount of image 7 glowing ember-orange.
"""),
])

batch('landmarks_c', 'landmarks of the Creepmire and the east (3 of 3)', [
    R_HIVE, R_KIT, R_CAMP,
    raw('o02_creepmire', 'the Creepmire painting: flesh-creep ground, egg pods'),
    raw('o03_brimstone_shelf', 'the Brimstone shelf painting: sulphur crust and the Rift\'s lava'),
    raw('d03_derelict', 'the Derelict interior: the pale Ancient starship material'),
    WELL,
], 'landscape 1536x1024', [
    ('l09_clutch_fields', """
The view across the CLUTCH FIELDS. Red flesh-creep ground veined with dark violet arteries, gently rolling. Clusters
of egg pods (the egg pods of image 2: large red translucent eggs veined with violet, each 1.5-3 m, three to eight per
cluster) stand in rows across the field with clear walkable lanes of creep between them; their insides glow
faintly orange. Middle distance: a low mound of chitin plates with a round iris door sunk in its face, glowing red
at the seam (the way down into the Spawning Pits). Left, small: the Brood Well (image 7) glowing violet. Background:
the creep-covered ridge. Most light comes from the pods.
"""),
    ('l10_gap_fort', """
The BRIMSTONE GAP, seen from the approach road. A canyon about 60 m wide: on the left the CREEP RIDGE ends in a steep
wall of flesh-creep over bone; on the right the far wall of the Rift, sheer black basalt. The canyon floor is cracked
basalt crusted with sulphur-yellow deposits. Across the canyon, filling it wall to wall: the GAP FORT, a high
curtain wall of purple-black triangular chitin plates with bone ribs as buttresses, two squat horn-crowned towers
flanking a great jaw gate (an arched opening framed by curved bone fangs, a red glow behind its closed iris). Horn
braziers burn on the wall top. Beyond the wall a sulphur-yellow haze glows on the horizon. Strong silhouette.
"""),
    ('l11_rift_edge', """
Standing at the very EDGE OF THE RIFT, looking across and down. The foreground is the lip: cracked dark basalt slabs
with thin lava seams, ending in a sharp edge. Beyond it, the chasm drops sheer for hundreds of metres to a river of
lava at its floor, whose glow lights the chasm walls from below in orange fading into violet darkness. The far wall
rises opposite as a sheer cliff of black basalt in big vertical bands, its top level with the viewer, with a broken
skyline beyond. Left along the near lip, in the distance, small: the pale broken hull of the Derelict hanging over
the edge. A thick sinew cable sags across the chasm, snapped. Oxblood sky, ash falling into the void.
"""),
])

# ---------------------------------------------------------------------------------------------------------- dungeons
ROOM = """
Every room here is an indoor dungeon room built from flat faces: walls of flat chitin plates in triangles framed by
chitin girders (thick angular beams of purple-black chitin), flesh membrane panels stretched flat inside girder
frames, ceilings of bone ribs over flat panels, floors of large triangle-tiled basalt or flesh. Channels of lava or
glowing ichor run in straight or gently curved troughs. Rooms have clear floor area to fight in, clear doorways
(iris or jaw doors, rib arches) and readable heights (ceiling 4-12 m). No sky. Camera at eye height.
"""

batch('d04', 'D04 the Spawning Pits, key rooms', [
    R_HIVE, R_KIT, R_CAMP,
    raw('d04_spawning_pits', 'the first Spawning Pits painting: keep its idea, make it more buildable'),
    POOL,
], 'landscape 1536x1024', [
    ('d04_a_descent', """
The way down from the Clutch Fields: a straight ramped passage descending away from the viewer, about 5 m wide and
6 m high. Walls of chitin girders with flesh membrane panels between them; in the panels, recessed niches hold single
glowing red egg pods. Ceiling of bone ribs every few metres. Floor of triangle basalt tiles running down as a ramp;
a narrow trough of glowing orange fluid along one wall. At the bottom, a round iris door half open, warm light behind.
"""),
    ('d04_b_spawning_hall', """
The spawning hall: a large square hall about 30 m across and 10 m high. The floor holds four sunken spawning pits,
each an octagonal pool with a raised rim of chitin plates, filled with glowing orange birthing fluid in which clusters
of egg pods sit. Walkways of triangle basalt tiles run between the pits in a cross. Bone rib arches span the ceiling;
membrane panels between them. Chitin girder columns at the corners of each pit. A gallery ledge with a bone railing
along the far wall, reached by a stair. The pits light the room from below; the ceiling and corners are dark.
"""),
    ('d04_c_brood_nest', """
The Brood Mother's nest, the deepest chamber: a round room about 25 m across under a ribbed dome (bone ribs meeting
at the top over flesh membrane panels). In the centre, a large round birthing pool with a raised chitin rim, glowing
violet-red ichor, ringed by a low wall of bone tusks with gaps to walk through. Hanging from the ribs: egg sacs on
cords of sinew. A raised dais of chitin plates at the back. The Brood Mother is not shown: the nest is empty.
"""),
], extra=ROOM)

batch('d06', 'D06 the Gullet, key rooms', [
    R_HIVE, R_KIT, R_CAMP,
    raw('d06_gullet', 'the first Gullet painting: a living throat; keep the idea, make it buildable from flat faces'),
    POOL,
], 'landscape 1536x1024', [
    ('d06_a_throat', """
The throat: a long passage of the Gullet, a living throat that breathes. Its cross-section is an octagon about 6 m
wide (flat faces, not a smooth tube): flat flesh panels in deep red with violet veins, framed by chitin girders, and
every three metres a bone rib arch closes round the passage like cartilage rings. The floor is wet flesh with a raised
walkway of chitin plates down the middle; a shallow trough of sulphur-yellow bile runs along one side. Far ahead the
passage turns; a round sphincter door of folded flesh panels closes it.
"""),
    ('d06_b_stomach', """
The stomach: a large hall about 35 m long and 12 m high. Most of the floor is a pool of sulphur-yellow bile, glowing,
steaming lightly. A causeway of chitin plates crosses it, and flat flesh platforms stand out of it at different
heights linked by rib bridges. The walls are flat flesh panels between chitin girders, folding in big angular pleats.
Bone teeth line the pool's rim. The ceiling is a vault of bone ribs. The bile lights everything from below.
"""),
    ('d06_c_maw_chamber', """
The Gullet Maw's chamber: a round room about 25 m across. The far wall is the Maw itself as architecture: a huge
circular ring of bone teeth set in a flat wall of chitin plates, closed in the middle by an iris of overlapping flesh
plates, a red glow at its seams. In the floor before it: a BLACK ICHOR POOL, a round pool with a chitin rim, its
liquid black and glossy with a faint violet-red glow (image 5 in black). Bone ribs arch overhead. Horn braziers at
the pool. The Maw is architecture, not a creature: no eyes, no face.
"""),
], extra=ROOM)

D07_REFS = [
    R_HIVE, R_KIT, R_CAMP,
    raw('d07_ossuary', 'the first Ossuary painting: inside the Leviathan fossil'),
    raw('d05_hall_of_sins', 'the Hall of Sins: its Ward Heart in a rib cage'),
    POOL,
]
D07_IMAGES = [
    ('d07_a_skull_hall', """
The entrance hall inside the Leviathan's skull. The walls and vault are the fossil's own bone: huge flat-faced bone
plates, ivory darkened to brown, curving up into a vault, with two great eye sockets high in the far wall letting in
a dull red glow (the only outside light). The Kreegan have bolted chitin girders and plate floors into it: a level
floor of triangle chitin tiles, a ramp up to a gallery. A narrow channel of violet-red ichor crosses the floor under a
short rib bridge. A jaw door leads on.
"""),
    ('d07_b_ossuary_nave', """
The ossuary nave: a long hall about 40 m long and 10 m high. Both long walls are rows of square niches set in flat
bone-plate walls, three tiers high, each niche holding the skull of an eaten race (large, non-human, horned or beaked,
all different, simple shapes), lit from below by small ichor lamps. Chitin girders frame each tier; a walkway of
plates runs along the upper tier. Down the centre, a straight trough of glowing violet-red ichor. Rib vault overhead.
"""),
    ('d07_c_ward_chamber', """
The Ward chamber, the deepest: a round room about 25 m across. In the centre on a stepped dais: the WARD HEART, a large
glowing red heart-crystal held inside a cage of bone ribs that rise from the dais and close over it (as in image 5).
Behind it, against the wall: the Ossuary Tyrant's throne, built of big bones and chitin plates, empty. To the side: a
BLACK ICHOR POOL, round, chitin-rimmed, glossy black with a faint violet-red glow. Walls of bone niches. Rib vault.
"""),
]
batch('d07', 'D07 the Ossuary of the Eaten, key rooms', D07_REFS, 'landscape 1536x1024', D07_IMAGES, extra=ROOM)
# The one regeneration of D07 (2026-11-25): the first set came out evenly lit like daylight, with untextured
# plastic-looking faces and the Ward Heart drawn as a heart symbol.
batch('d07_v2', 'D07 the Ossuary of the Eaten, key rooms (second attempt)', D07_REFS, 'landscape 1536x1024',
      [(i, t.replace('a large\nglowing red heart-crystal', 'a large glowing red crystal shaped like a real heart '
                     '(a faceted organ with stubs of vessels, never the heart symbol)')) for i, t in D07_IMAGES],
      extra=ROOM + """
SECOND ATTEMPT. The first attempt was lit evenly from everywhere, like daylight, and its faces were smooth untextured
plastic. This time: (a) the light comes ONLY from the ichor channels, the ichor lamps, the eye sockets and the Ward
Heart; it pools round them and the vault, the upper walls and the corners fall to near black, as in image 4;
(b) every face carries its material texture: weathered porous bone with cracks and stains, purple-black chitin plates
with a dull sheen, veined flesh; (c) the Ward Heart is a faceted crystal organ, never the heart symbol.
""")

HALL_REFS = [
    R_HIVE, R_KIT, R_CAMP,
    raw('d05_hall_of_sins', 'the Hall of Sins nave as built in slice 1: horn pillars, braziers, the Ward Heart'),
]
batch('hall_a', 'the Hall of Sins, new wings (1 of 2)', HALL_REFS + [POOL], 'landscape 1536x1024', [
    ('h01_gallery_ring', """
The Gallery Ring, seen from the upper gallery: the viewer stands on the upper of two galleries that run round the
nave of the Hall of Sins (image 4), looking across it. The nave is about 20 m wide and 18 m high; across it, the
opposite galleries: two levels of open arcades of curved horn pillars carrying flat chitin-plate floors, low bone
railings, horn braziers at intervals. Below, the nave floor of triangle tiles with a central line of braziers leading
to the altar glow at the far end. Rib vault above. Flat floor of the near gallery in the foreground.
"""),
    ('h02_pyre_chapel', """
One of the four Pyre Chapels: a small square chapel about 10 m across and 8 m high, off the nave, seen from its
doorway. In its centre on a three-step dais of chitin plates: the PYRE, a large horn brazier (image 2's horn bowl,
bigger) holding a column of fire. Behind it, a flat wall of chitin plates with a tall flesh membrane panel framed by
two horns. An empty pedestal stands at each side where the chapel's guardian waits. Rib ceiling, triangle-tile floor.
The pyre is the only light.
"""),
    ('h03_catacombs', """
The Catacombs of the Eaten: the lower level under the nave. A low passage system about 4 m high: corridors of flat
bone-plate walls with three tiers of long burial niches holding bones of eaten races, crossing at a square vault with
a rib ceiling. In that vault, a BLACK ICHOR POOL (round, chitin-rimmed, glossy black, glowing faintly violet-red, as
image 5 but black). Small ichor lamps in the niches. Floor of cracked triangle tiles. Very dark corners.
"""),
], extra=ROOM)

batch('hall_b', 'the Hall of Sins, new wings (2 of 2)', HALL_REFS + [
    raw('d03_derelict', 'the Derelict interior: the pale Ancient technology (for the implant cradles)'),
    raw('s01_creatures', 'the Kreegan creature sheet: the look of Kreegan bodies and armour (for the Sin-Harvester)'),
    raw('o02_creepmire', 'the Creepmire painting: egg pods and the red sky'),
], 'landscape 1536x1024', [
    ('h04_brood_cloister', """
The Brood Cloister: a square court about 25 m across inside the temple, OPEN TO THE SKY. Round it, a covered arcade
of bone rib arches on chitin-plate piers, the viewer standing under it at the edge of the court. The court floor is
red flesh-creep in which a garden of egg pods grows in neat beds (image 2's pods, 1-2 m), with paths of triangle
tiles between them and a small horn brazier at the centre. Above the court's walls: the oxblood overcast sky with a
dim red sun and falling ash. The pods glow orange; the arcade is in violet shadow.
"""),
    ('h05_sanctum', """
The Sanctum, with its master, the SIN-HARVESTER: a round chamber about 20 m across under a tall rib dome. In the
centre a slab altar of black chitin with bone clamps, lit from below by a ring of glowing red channels. Behind it
stands the Sin-Harvester, the only creature in this set: a tall Kreegan noble-priest about 4 m tall, red demon body
in heavy purple-black triangular chitin armour as in image 6, a high crown of horns, a long chitin mantle hanging
straight like a stiff cape, four arms, two ending in long surgical blades. Facing the viewer across the altar, full
figure visible. Behind him, a sealed iris door in the wall (the way to the Archive). Strong, simple silhouette.
"""),
    ('h06_archive', """
The Archive of the Eaten, behind the Sanctum: a long hall about 30 m long and 9 m high. Along both walls, Kreegan racks
of chitin girders hold ANCIENT IMPLANT CRADLES stolen from the eaten worlds: upright pale grey-white capsules (the
smooth Ancient starship material of image 5), each about 2.5 m tall, open at the front, a body-shaped hollow inside
and small dead blue lights; some have faint cold light left. The contrast is the point: clean pale Ancient technology
held in dark organic Kreegan racks. A central aisle of triangle tiles with a glowing violet-red ichor channel leads to
a raised plinth at the end with one cradle still lit. Rib vault. No figures.
"""),
], extra=ROOM)

# --------------------------------------------------------------------------------------------------------- materials
batch('materials', 'material boards', [
    R_HIVE, R_KIT, R_CAMP,
    raw('o00_arrival', 'the arrival painting: basalt, ember crust'),
    raw('o02_creepmire', 'the Creepmire painting: flesh-creep ground'),
    raw('d05_hall_of_sins', 'the Hall of Sins interior: dungeon faces in use'),
    POOL,
], 'landscape 1536x1024', [
    ('m01_terrain_board', """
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
"""),
    ('m02_dungeon_wall', """
The Kreegan dungeon face materials in use on one wall: a straight-on elevation of a dungeon wall about 8 m wide and
6 m high, the camera facing it squarely (orthographic feel, no strong perspective), with a strip of floor in front.
From left to right the wall shows each face type in large clear areas: a bay of purple-black chitin plates in
triangles; a chitin girder frame (thick angular beams) holding a flat red flesh membrane panel veined with violet; a
bone rib pilaster rising into a rib that curves into the ceiling edge; a bay of bone-plate wall with three square
niches; an iris door of overlapping chitin plates. Along the wall's foot, a straight lava channel in a chitin trough
lights it from below. The floor is triangle-tiled basalt. Above, the edge of a rib ceiling. Dark at the top.
"""),
])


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
