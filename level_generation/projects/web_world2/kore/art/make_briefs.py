#!/usr/bin/env python3
"""Kore concept art: writes one BRIEF.md per batch and prints the Codex command for it.

    python3 make_briefs.py            writes batch_*/BRIEF.md
    python3 make_briefs.py --cmd rind prints the codex exec command for one batch
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path('/home/pjasicek/github/OpenYAMM')
REL = HERE.relative_to(REPO)

HEAD = """# Kore concept batch: {name}

Read `{rel}/STYLE.md` and apply it to every image.{refs}

For each item below, generate ONE image with your built-in image generation tool, {size}, using the shared style plus
the item text. Copy the result as PNG to `{rel}/raw/<id>.png`.
Regenerate an item once (no more) only if it shows people, text, a frame, a candy or anime look, or misses the main
subject of the item. Do not read or change any other file in the repository. Work through the items in order and do
not stop early. When done, write `{rel}/batch_{name}/done.md` listing each id, its file and one line on what it shows.
"""

L32 = 'landscape 3:2 (1536x1024)'
SQ = 'square (1024x1024)'

BATCHES = {}

BATCHES['rind'] = (L32, [], [
    ('k01_look_down', """
The key image of the whole world. Night on the outer hull of a frozen moon, first-person at eye height. You stand on
the rim of an enormous circular skylight, about a kilometre across: a lens of clear, cracked glass framed by pale
bone-white alloy ribs, set flush in a plain of blue ice. Through the glass, far BELOW your boots as if from an
aircraft window, lies a sunlit spring valley: green meadows, a silver river, grids of blossom orchards, one enormous
tree on a hill, small clouds drifting under the glass. Warm daylight pours UP out of the skylight and lights the
undersides of the ice ridges and the thin plumes of escaping air that fall back as snow. Above: a pure black sky of
hard stars and one band of green aurora. A dead frozen moon above, a spring morning below your feet."""),
    ('r01_dock', """
The arrival view. A tall ring gate of cracked bone-white alloy, humming with cold blue-white light, stands in a
docking cradle of curved hull ribs half buried in ice. A dark heated service track, clear of ice, runs from the gate
north across a blue-white ice plain between wind-carved ridges. On the horizon a dome of warm golden light rises from
the ice like a false sunrise (the skylight, not yet seen). Black sky, hard stars, a low green aurora."""),
    ('r02_spill', """
The Spill. A thousand years ago a hull breach blew a river out into the cold, and it froze in mid-arc: a colossal
plume of blue-white ice leaping out of a torn alloy plate, curving two hundred metres up and over like a breaking
wave that never falls, fringed with frozen spray. Inside the clear ice hang dark silhouettes: fish, a long
serpent-like water beast, reeds, a small tree torn from a bank. A walkable ice tunnel opens at its foot, lit faintly
from inside. Black sky, stars, the plume backlit by the green aurora."""),
    ('r03_rimeworks', """
The Rimeworks. A row of radiator fins like sails two hundred metres tall, thin blades of bone-white alloy glazed with
ice, standing out of the hull in a receding line. Their edges glow faintly and bleed a curtain of green and violet
aurora straight up into the black sky. At the foot of the nearest fin a small round hatch with a cyan light, and a
catwalk. Snow of frozen air drifts sideways in a hard wind."""),
    ('r04_drift', """
The Drift. A field of ejected cargo canisters, each the size of a wagon: rounded bone-white capsules half buried in
blue ice at odd angles, some cracked open and empty, one in the foreground thawing, its lid lifting, warm steam and
a dim amber light spilling out, a large dark animal shape curled inside. In the middle distance two small flying
shear drones with cyan eyes de-ice a hatch set into the hull. Black sky, stars."""),
    ('r05_antenna', """
The Antenna Field. A forest of slender bone-white masts and dish petals rising from the ice, many snapped, hung with
long icicles, one great dish still turning to face the stars. Between them a pressure hatch in a low alloy blister,
its door ringed in cyan light: the Lock, the way in. Hard blue shadows from the warm glow on the horizon behind the
viewer. Black sky."""),
])

BATCHES['firstleaf'] = (L32, [], [
    ('f01_terrace', """
The first view of the inside. From a terrace high on the west hull wall, looking east down the whole length of a
spring valley. Lawn and flower meadow, a river winding to a lake, orchard grids in pink and white blossom, a formal
garden of clipped hedge rings gone shaggy, a raised monorail on pale arches. On a hill in the centre stands one tree
three hundred metres tall, its crown in cloud. Far away the valley ends in a cliff-high pale wall with a great sluice
gate, and the lamp-sun hangs low just above that wall on its thin bright rail, shining toward the viewer: it is
always morning here. The vault overhead is pale blue with a faint grid of panel seams; pale hull ribs rise on both
sides where hills would hide a horizon."""),
    ('f02_river_meads', """
Eye height in the river meadows. Knee-deep grass with scattered wildflowers, a clear shallow river with stepping
stones, a raised monorail track on pale mossy arches crossing the scene. In the foreground right a round planting bed
ten metres across, rimmed in bone-white alloy with a folded watering arm and one cyan light, empty dark soil inside
(a Cradle). On the monorail a tending machine glides past: a rounded bone-white shell with folded verdigris shears.
The great tree on its hill in the distance, backlit by the low morning lamp. Panel seams faint in the sky."""),
    ('f03_the_fall', """
The Fall. One panel of the built sky has broken: a jagged black hole high overhead with stars showing through it,
and from it a thin column of snow falls a kilometre straight down onto the meadow. Where it lands the grass is white
with frost in a perfect circle, a mound of blue snow at the centre, frozen wildflowers at the edge, green meadow
again a few steps away. Cold blue light inside the circle, warm morning light outside it. A frozen stag-like animal
stands at the rim like a statue."""),
    ('f04_apiary', """
The Apiary. Among orchard rows in heavy blossom rise a dozen comb spires: tapering towers thirty to sixty metres tall
built of pale golden wax in hexagonal cells over bone-white alloy frames, their tops translucent and glowing amber
where the morning lamp shines through. Dark slit entrances at their feet, honey running slowly down one flank into a
tiled channel. Bees the size of dogs are small dark shapes around the tops (keep them distant). Petals on the grass."""),
    ('f05_lilymere', """
The Lilymere. A wide still lake covered with giant lily pads and white lotus, reeds at the margin. On a cliff above
the far shore stands a dome of white iron and glass like a great birdcage (the Aviary), vines hanging from it. In the
middle of the lake a low green island with a few small trees on it is actually the mossy shell of an enormous turtle,
its head just breaking the surface. Soft river mist on the water, morning lamp low on the left."""),
    ('f06_season_lock', """
The Season Lock, the east end of the spring deck. A dividing wall of bone-white alloy four hundred metres high
closes the valley from side to side, streaked with moss and waterfalls of leaking irrigation. At its foot a colossal
sluice gate of verdigris bronze, shut, with the river running under it through a grille. Directly above the wall,
close and huge, the lamp-sun sits motionless on its rail: a white-gold disc in a cradle of gimbals, too perfect to be
a sun. Beside the gate a slender tower climbs the wall and vanishes into the vault. Long morning shadows fall toward
the viewer across wet meadow."""),
    ('f07_parterre', """
The Parterre. A formal garden laid out by machines: concentric rings and radiating paths of clipped hedge, now grown
to twice a person's height and bursting out of line, the gravel paths between them half swallowed by clover. At the
centre, glimpsed down a straight hedge avenue, a round alloy planting bed with a young tree in it. A white unicorn
with a tall spiral horn and a mane dyed in bands like a show ribbon grazes in the avenue, far off, unaware. Morning
light, long hedge shadows."""),
])

BATCHES['lastleaf'] = (L32, [], [
    ('l01_gold_fields', """
The first view of the autumn deck, looking east with the lamp behind the viewer: everything ahead is lit warm gold
with long shadows pointing away. A plain of chest-high ripe grain to the horizon. In the middle distance a harvesting
machine the size of a cathedral stands stalled at the end of the single straight swath it mowed a thousand years ago:
bone-white hull, a reel of verdigris blades taller than a tower, grain grown up around its tracks. Slim sensor posts
with cyan lights stand in the grain like scarecrows. A russet forest on the right. Amber vault with panel seams, pale
hull ribs on the horizon."""),
    ('l02_russetwood', """
The Russetwood. An orchard-forest of huge old trees planted in a perfect grid, now red, copper and gold, a deep
litter of leaves on the ground, leaves falling. Low amber light slants between the trunks. In a clearing a gold
dragon lies asleep, curled like a cat, half drifted over with leaves, its scales the same colour as the forest: the
first of its kind. Windfall fruit on the ground. Quiet, heavy, late afternoon."""),
    ('l03_granary', """
The Granary. Seven seed silos in a ring, each a hundred metres tall: fluted cream ceramic towers banded in brass with
conical caps, one cracked and spilling a frozen-looking fan of golden seed down its side onto the ground. Chutes and
a raised monorail link them. Beyond them low dark hills of compost steam in the cool air (the Midden). Crows wheel
above. Amber light from the left, long shadows."""),
    ('l04_sunken_terraces', """
The Sunken Terraces. Stepped paddies descend a gentle slope like an amphitheatre: curved ceramic-rimmed terraces full
of still water, pink lotus and tall reeds, small sluice gates and tiled channels between them, water spilling from
step to step. Several terraces have collapsed inward, showing dark flooded cisterns beneath. In one pool the water
bulges over something large with several necks, mostly submerged. Evening mist beginning to gather, amber light."""),
    ('l05_sun_rail_tower', """
Looking back west at the dividing wall from the autumn side. The wall is a pale cliff four hundred metres high, and
above it, enormous and close, the lamp-sun hangs on its rail, flooding the deck with low amber light and haloed by
dust. A slender bone-white tower climbs the wall beside the shut sluice gate and passes through the sky itself,
through a dark open panel. Along the rail near the lamp several mirror wheels glint: rings of polished plates, turning
slowly. Stubble field and scattered red leaves in the foreground."""),
    ('l06_tillers', """
Tillers at work. A column of four plough machines crosses a field of grain in a dead straight line, each a low
bone-white wedge the size of a hay wagon with verdigris plough blades at the front and one cyan eye, turning
everything in their path into dark furrows: grain, a hedge, a small tree. Behind them the furrows run ruler-straight
to the horizon. In the sky above, a circle of ground ahead of them is lit unnaturally bright by a narrow shaft of
light from the lamp-sun: the lamp is looking at something. Long amber shadows."""),
    ('l07_midden', """
The Midden. Hills of dark compost and leaf mould, terraced by machines and steaming in the cool air, with drifts of
pale mushrooms, some as tall as a person and faintly glowing blue-green in the hollows. A round hatch stands open in
the side of the largest heap, warm vapour pouring out, mycelium threads spreading from it across the ground like
frost. Bare black trees. Misshapen animal bones and half-formed antlers poke from the compost. Amber sky above, damp
blue shadow below."""),
])

BATCHES['dungeons1'] = (L32, [], [
    ('d01_lock', """
Dungeon interior: the Lock. A circular lift shaft through the ship's hull, seen from a round platform descending it.
The upper walls are bone-white alloy furred with frost and icicles under cold blue strip lights; halfway down the
frost gives way to wet moss, ferns and hanging roots, and warm golden daylight rises from below through a great round
window in the shaft floor that shows green meadow far beneath. Two ceiling gun turrets on a rail, cyan eyes."""),
    ('d02_cold_stacks', """
Dungeon interior: the Cold Stacks, a seed vault. A tall narrow hall whose walls are frozen drawers from floor to
ceiling, thousands of them, each with a small dim cyan light, frost breathing off them. Down the middle stands a row
of glass specimen tubes three metres tall, lit from below: in each hangs the dark silhouette of a creature in frozen
fluid, a griffin, a many-headed serpent, a stag with huge antlers. One tube is cracked and thawing, water on the
floor. A many-armed filing machine hangs from a ceiling rail in the gloom at the far end."""),
    ('d03_rimeworks', """
Dungeon interior: the Rimeworks, inside a radiator fin. A tall, thin, wedge-shaped hall whose walls are translucent
ice-glazed alloy with green aurora light moving behind them. Narrow catwalks and ladders cross above channels of
softly glowing blue-green coolant. Great slow impeller wheels turn in housings in the wall. At the top the fin is open
to the black sky and stars. Cold, clean, vertical."""),
    ('d04_glasshouse', """
Dungeon interior: the Glasshouse. A long nave of white-painted iron ribs and glass, like a Victorian palm house built
for giants, the real pale-blue vault sky visible through the roof. Raised ceramic planting beds overflow with ferns,
palms and huge orchids; tiled water channels run down the middle; a fine mist hangs at knee height. Among a bank of
identical white orchids, one cluster of petals is subtly a large pale mantis, perfectly still. Hanging spray pipes
with verdigris nozzles."""),
    ('d05_apiary', """
Dungeon interior: the Apiary. A curving gallery inside a comb spire. Walls, floor and vault are hexagonal wax cells,
pale gold, translucent, glowing amber where daylight comes through from outside; some cells are capped and dark with
shapes inside. A slow channel of honey runs along the floor between raised wax walkways. Dark propolis arches. Far
down the gallery, the silhouettes of two wasp-like creatures the size of a man."""),
    ('d06_heartwood', """
Dungeon interior: Heartwood, inside the great tree. A vast vertical hollow in living wood, seen from a gallery
partway up: spiralling ramps of root and shelf fungus used as steps, ladders, bark walls, windows of clear amber sap
letting in honey-coloured light. Far above, the hollow opens to leaves and sky. A slender tending machine with long
pruning arms hangs on a cable in the middle of the shaft. Warm browns and ambers, green light from the top."""),
    ('d07_aviary', """
Dungeon interior: the Aviary. One tall dome of white iron wire and glass, seen from the floor looking up: spiralling
perches, hanging baskets of flowers, ladders and narrow gantries climbing round the inside, the vault sky beyond the
glass. Near the top, on a nest of gold wire, sits a large bird with long flame-coloured tail plumes, glowing like a
coal. Feathers drifting down in shafts of light. Sprinkler pipes ring the dome."""),
])

BATCHES['dungeons2'] = (L32, [], [
    ('d08_granary', """
Dungeon interior: the Granary. The floor of a seed silo: a round hall of cream ceramic and brass, a ring of hoppers
and chutes overhead, two great millstone wheels turning slowly on a brass axle in the centre. A drift of golden seed
has poured from a chute and half buried a doorway. Flour dust hangs in a shaft of amber light from a high slot.
Autumn leaves blown in across the threshing floor."""),
    ('d09_sunken_terraces', """
Dungeon interior: the Sunken Terraces. A flooded cistern hall under the paddies: rows of ceramic columns standing in
clear green water, lotus roots hanging from the ceiling like chandeliers, shafts of light falling through grates
above and dancing on the walls. A raised tiled walkway with a large verdigris valve wheel. Under the water at the far
end, the coiled pale shape of a hydra with several crested heads, one head just rising."""),
    ('d10_rot', """
Dungeon interior: the Rot. A warm tunnel under the compost: walls of dark loam bound by white mycelium, veils of
fungus hanging like curtains, giant mushroom caps glowing soft blue-green, fat spore sacs on the walls. The tunnel
opens into a cavern like a cathedral of mushroom stems. In the floor, half-composted, lie misshapen skeletons of
animals that were never finished: too many legs, antlers fused. Steam. The only dark place on Kore, but the glow is
gentle, not horrific."""),
    ('d11_byre', """
Dungeon interior: the Byre. A long low hall of breeding stalls for heavy stock: cream ceramic walls, brass rails and
gates bent outward by something strong, deep straw and fallen leaves, feed chutes from the ceiling. At the far end a
round pen, and in it the dark bulk of an armoured bull with plated hide and lowered horns, steam at its nostrils.
Amber light through high slots."""),
    ('d12_threshing_hall', """
Dungeon interior: the Threshing Hall, inside the giant harvester. A machine hall of bone-white alloy and verdigris: a
threshing drum the size of a house lies across the middle, its curved blades still, conveyor belts running away into
the dark, grated sieve decks underfoot with chaff pits below. Rows of dormant plough machines are parked along one
wall, cyan eyes dark, one of them lit. Dust and golden chaff in the light from a row of cab windows high up."""),
    ('d13_sun_rail', """
Dungeon interior: the Sun Rail, above the sky. Open gantries of bone-white alloy run along a massive bright rail on
the back side of the vault. Below, through clear panels in the floor of the sky, both decks are visible at once: the
green spring valley on one side of a dividing wall, the gold autumn plain on the other. Ahead on the rail the
lamp-sun is a blinding white-gold sphere in a gimbal cradle, with mirror wheels turning slowly round it. Above
everything, the dark inner face of the ice hull and a few stars through cracks."""),
    ('d14_midsummer', """
Dungeon interior: Midsummer, the ship's bridge. A round command hall of bone-white alloy with a ring of tall windows
onto black space and stars. A tree has grown up through the floor and through the central console, its roots wrapped
over the dark control desks, its crown pressed against the ceiling and flowering. Fused into the trunk is a colossal
tending machine: a bone-white torso with many long pruning arms folded like a praying figure, one cyan eye lit. A
great brass orrery of four rings stands before it. Golden light from below, starlight from the windows."""),
])

BATCHES['skies'] = (L32, [], [
    ('s01_sky_rind', """
A sky study with a thin strip of ground at the bottom. The outer hull at night: pure black sky, sharp hard stars, a
dense band of the galaxy, and curtains of green and faint violet aurora rising from behind a line of tall thin
radiator fins on the horizon. Blue ice plain in the bottom tenth. No moon, no sun."""),
    ('s02_sky_firstleaf', """
A sky study with a thin strip of meadow at the bottom. The spring deck's built sky in permanent morning: a pale blue
luminous vault with a faint regular grid of huge panel seams, soft small clouds below the panels, colossal pale hull
ribs curving up at left and right, a thin bright rail crossing low, and the lamp-sun as a small hard white-gold disc
sitting on the rail just above a distant wall. One panel far up is broken and black."""),
    ('s03_sky_lastleaf', """
A sky study with a thin strip of grain at the bottom. The autumn deck's built sky in permanent late afternoon: an
amber and pale gold vault with a faint grid of panel seams, long thin clouds lit from underneath, pale hull ribs at
the sides, the lamp-sun low and large on its rail above a distant wall, a shaft of dusty light. Crows as specks."""),
    ('s04_night_garden', """
After the ending: the first night inside the ship for a thousand years, in the spring valley. The sky panels have
gone clear: through them the stars and the cracked blue underside of the ice hull, and directly overhead the great
skylight as a pale round disc like a moon. The meadow glows faintly: night flowers open with soft blue-white light,
fireflies over the river, the giant tree a dark mass with a few lit sap windows. The lamp-sun is a dim ember far down
its rail. Deep blue, calm, earned."""),
    ('s05_high_summer', """
After the ending: the spring valley turned to high summer at noon. The same valley as a spring painting would show,
but the blossom is gone, the orchards are heavy dark green, the meadow tall and gold-tipped, the river low and
bright, a thunderhead building under the vault with a curtain of real rain in the distance. The lamp-sun is high
overhead on its rail and moving. A tending machine clips a hedge peacefully."""),
    ('s06_first_snow', """
After the ending: the first snow on the autumn deck. The stubble fields and the stalled harvester are dusted white,
the russet forest half bare, snow falling softly from a pale grey-white vault with its panel seams visible, the
lamp-sun a low pale disc. Tending machines stand parked in a row, snow settling on their shells, cyan eyes dim. The
feeling of a garden put to bed for winter."""),
])

BATCHES['bestiary'] = (L32, [], [
    ('b01_gardeners', """
A creature design line-up on plain pale ground with a soft shadow under each, side by side, evenly spaced, with a
grey human silhouette at far left for scale. The Gardeners, tending machines of bone-white rounded ceramic-metal
with verdigris bronze tools and one cyan eye each: (1) Pruner, a flying shear drone the size of a dog with two long
scissor blades; (2) Sower, a squat tripod mortar with a hopper of seeds; (3) Mister, a floating round sprayer with
hanging nozzles; (4) Arborist, a tall slender biped twice a man's height with a long pole-saw arm and a hook arm;
(5) Tiller, a low plough tank the size of a wagon with a bladed prow; (6) Heliostat, a floating wheel of polished
mirror plates around a cyan core. Calm and tidy, not military."""),
    ('b02_spring_stock', """
A creature design line-up on plain pale ground with a soft shadow under each, a grey human silhouette at far left
for scale. Primal stock of the spring deck, each animal in show colours like a prize breed: (1) Bloomstag, a great
stag whose antlers are branches in pink blossom; (2) Snapdragon, a rooted plant with a toothed flower head on a
thick stalk; (3) an orchid mantis, white and pale pink, man-high; (4) a giant bee-wasp with banded gold fur;
(5) a tree-creature (treant) covered in white blossom; (6) a white unicorn with a ribbon-banded mane; (7) a griffin
with four wings and pheasant colouring; (8) a seed-pod spawner: a waist-high alloy bank of glass cells with a young
animal curled in each."""),
    ('b03_autumn_stock', """
A creature design line-up on plain pale ground with a soft shadow under each, a grey human silhouette at far left
for scale. Primal stock of the autumn deck and the ice hull: (1) a hydra with peacock-crested heads and iridescent
blue-green scales; (2) a tree-creature in red and copper leaves; (3) the First Bull, an armoured bull with plated
bronze hide; (4) a heavy long-necked grazing lizard with a ridge like a ploughed furrow; (5) a walking mushroom
creature with a glowing blue-green cap; (6) a russet wolf with a mane of leaves; (7) a crystalline ice walker,
humanoid, of blue rime; (8) a white-furred yeti."""),
    ('b04_wardens', """
A boss design line-up on plain pale ground, a grey human silhouette at far left for scale. Three Season Wardens, tall
slender tending machines three times a man's height, bone-white with verdigris tools and one cyan eye, each dressed
by its season: (1) Winter Warden, rimed with ice, a long frost-lance, radiator fins on its back; (2) Spring Warden,
wreathed in living blossom branches, long pruning shears; (3) Harvest Warden, hung with sheaves and brass, a great
scythe-reel arm. Then (4) the Archivist, a ceiling-rail machine with eight thin filing arms holding glass tubes; and
(5) the Lamplighter, a figure of polished mirror plates carrying a long pole with a blinding lamp."""),
    ('b05_husbandman', """
A single boss design: the Husbandman, the ship's tending mind. A colossal machine fused with a tree: a bone-white
ceramic torso and a calm mask-like face with one cyan eye, grown through by a living trunk, roots for legs, a crown
of flowering branches, and six long thin arms ending in shears, a watering rose, a seed hand, a grafting knife, a
hook and a lantern. Seen full figure in a round hall with stars in tall windows behind, a human silhouette at its
feet for scale. Gentle, patient and terrifying."""),
])

BATCHES['tiles'] = (L32, [], [
    ('t01_rime_alloy', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Rime Alloy": (1) bone-white ceramic-metal wall panel with thin inlaid
lines and a hairline crack; (2) the same panel furred with frost and small icicles; (3) translucent blue ice over
alloy; (4) a dark floor grating with cyan light beneath; (5) a wall of frozen specimen drawers with tiny cyan
lights; (6) a pipe wall with glowing blue-green coolant behind glass."""),
    ('t02_glasshouse', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Glasshouse": (1) white-painted iron ribs with glass panes, sky behind;
(2) enamelled white-and-green ceramic wall tiles, some cracked; (3) a raised planting-bed wall with moss and ferns
spilling over; (4) a tiled water channel floor with clear shallow water; (5) wet flagstone floor with moss in the
joints; (6) glass panes fogged with condensation and algae."""),
    ('t03_heartwood', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Heartwood": (1) deep-ridged living bark; (2) smooth pale sapwood with
growth rings; (3) a lattice of woven roots with dark gaps; (4) a window of clear amber sap glowing with light behind;
(5) shelf-fungus steps on bark; (6) a floor of worn heartwood planks grown in one piece, with moss."""),
    ('t04_comb', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Comb": (1) open hexagonal wax cells, pale gold; (2) capped cells,
translucent, backlit amber with dark shapes inside; (3) dark brown propolis arch stone; (4) a floor of flattened wax
with footprints of wear; (5) slow glossy honey surface; (6) wax over bone-white alloy frame with one cyan light."""),
    ('t05_granary', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Granary": (1) warm cream fluted ceramic wall; (2) riveted brass band
with verdigris; (3) a threshing floor of worn pale tiles strewn with chaff; (4) a drift of golden seed; (5) a
conveyor belt of woven bronze links; (6) a slatted vent with autumn leaves caught in it."""),
    ('t06_rot', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Rot": (1) dark loam wall bound with white mycelium threads; (2) a veil
of pale fungus like hanging cloth; (3) a cluster of glowing blue-green mushroom caps; (4) wet dark stone with
moss; (5) compost floor of leaf mould and small bones; (6) a wall of fat translucent spore sacs."""),
    ('t07_sunworks', """
A material board for a game tile set: a 3 by 2 grid of six square texture swatches seen flat-on, evenly lit, thin
dark gaps between them, no perspective. Set "Sunworks": (1) bone-white alloy inlaid with gold lines; (2) polished
mirror plates in a brass frame; (3) the back of a sky panel: dark honeycomb with thin light leaks; (4) a heat-blued
metal grille; (5) a gantry floor of pale perforated plate; (6) brass orrery rings and gear teeth."""),
])

BATCHES['props'] = (L32, [], [
    ('p01_cradle', """
A prop study in four stages, side by side on plain pale ground, same camera: the Cradle, a round planting bed three
metres across with a rim of bone-white alloy, a folded watering arm and one cyan light. (1) empty dark soil;
(2) a knee-high sapling, the arm watering it; (3) a young tree in leaf bearing a single large glowing fruit;
(4) the grown tree after harvest, taller, the bed's light gone soft green. A grey human silhouette for scale."""),
    ('p02_seeds_fruit', """
An item sheet on a plain dark-green felt background, evenly lit, like a collector's tray: two rows of seven objects.
Top row, seven different large seeds, each palm-sized and distinct: a red-brown acorn-like nut, a blue winged seed, a
white pearl-like seed, a ridged black stone, a golden grain head, a spiral green pod, a four-lobed silver seed.
Bottom row, the seven fruits they grow into, matching colours: a heavy red pome, a blue plum, a white pear, a dark
fig, a golden ear-shaped fruit, a green spiral fruit, a silver four-lobed fruit. Painted, slightly stylised, no text."""),
    ('p03_station', """
A monorail halt in the meadow: a small raised platform of bone-white alloy on two mossy arches with a spiral ramp, a
control post with a cyan light, and at the platform an open flat handcar big enough for four people, with a brass
lever. The rail runs away across the valley on arches. Morning light, the great tree far off."""),
    ('p04_decanting_bank', """
A wild Cradle bank: a curved waist-high wall of bone-white alloy holding two rows of glass cells the size of
barrels, lit warm from inside, standing overgrown in tall grass. Several cells are open and wet; from one a young
wolf-like animal is climbing out, steaming. Roots have cracked the casing. A cyan light blinks on a small mast. This
is the thing that keeps making monsters."""),
    ('p05_kit', """
A prop kit sheet on plain pale ground, objects side by side with soft shadows, a grey human silhouette for scale:
(1) a glass specimen tube three metres tall on an alloy base; (2) a slim sensor post with a cyan light and two
spread arms like a scarecrow; (3) a honey tap: a brass spout in a wax pillar with a small basin; (4) a dew basin: a
shallow alloy bowl on a stem, full of clear water; (5) a bed marker: a low alloy plinth with a blank enamel plate;
(6) a cargo canister, rounded, wagon-sized, lid ajar; (7) a hanging signal lamp on a curved pole."""),
    ('p06_loot', """
An item sheet on a plain dark-green felt background, evenly lit, like a collector's tray: Gardener tools turned into
weapons and armour. A long two-handed shear blade of verdigris bronze; a pole-pruner glaive; a plough-share axe; a
slim lance with a glass water reservoir and a nozzle; a round shield made from a mirror plate; a cuirass of
overlapping bark plates; a helm like a seed husk; a cloak of pressed petals; a pair of boots sealed in pale wax.
Painted, slightly stylised, no text."""),
])

BATCHES['icons'] = (SQ, [], [
    ('i01_signal', """
A star-map icon on pure black: a small frozen moon seen from space, centred with margin, entirely in frame. Pale
blue-white ice, craters softened by frost, long straight ridges that are a little too regular. Unlit and anonymous.
No stars, no text."""),
    ('i02_kore', """
A star-map icon on pure black: the same frozen moon seen from space, centred with margin, entirely in frame, but now
it betrays itself: one large perfectly round window on its face glows warm green-gold like an iris, with a hint of
landscape inside; faint straight seams divide the ice into plates; a row of tiny fins on one limb sheds a thin green
aurora; a faint wake of frost trails behind it. No stars, no text."""),
    ('i03_fallow', """
A star-map icon on pure black: the same frozen moon with one large round window on its face, centred with margin,
entirely in frame. The window now shows a soft dark blue night with a few tiny warm points of light, like a town
seen from orbit, and a thin crescent of daylight at one edge of the window. No aurora. Calm. No stars, no text."""),
])

R = 'level_generation/projects/web_world2/kore/art'
BATCHES['atlas'] = (SQ, [(f'{R}/layout_rind.png', 'Three layout diagrams are attached, in order: (1) the Rind, '
                         '(2) Firstleaf, (3) Lastleaf. Each is a top-down plan, north up. Coloured dots mark sites and '
                         'must NOT appear in the painting.'),
                        (f'{R}/layout_first.png', ''), (f'{R}/layout_last.png', '')], [
    ('m01_atlas_rind', """
A top-down hand-painted game map of the Rind, north up, following attached diagram 1 feature for feature and position
for position, filling the whole square. A dark blue-white ice plain at night. In the centre a great perfectly round
window glowing warm, with a tiny green valley visible inside it; a dark ring track round it and dark service tracks
running where the diagram's dark lines run: south to a ring gate in a cradle (small cyan glow), west to a field of
tiny antenna masts and a hatch, east to a field of scattered pale canisters and a hatch, north to a row of long thin
fins with a green aurora glow above them, north-west to a pale frozen plume shaped like a splash, bursting from a torn
plate. Long white ice ridges where the diagram shows pale lines. Black beyond the edges. No text, no icons, no dots,
no border, no compass."""),
    ('m02_atlas_firstleaf', """
A top-down hand-painted game map of Firstleaf, the spring deck, north up, following attached diagram 2 feature for
feature and position for position, filling the whole square. Green meadow valley enclosed by pale alloy walls on all
four sides. A river falls in at the north wall and winds to a lily lake in the south-east, then out through a great
gate in the middle of the east wall. On the round hill at the centre, one enormous tree seen from above. North-west:
glasshouses among ruler-straight nursery rows. North-east: orchard grids in pink blossom with small golden comb
spires. South of the river: a formal garden of concentric hedge rings. South-west: one small perfect circle of white
frost and snow. West wall: a terrace. A thin pale monorail loop where the diagram's white line runs. No text, no
icons, no dots, no border, no compass."""),
    ('m03_atlas_lastleaf', """
A top-down hand-painted game map of Lastleaf, the autumn deck, north up, following attached diagram 3 feature for
feature and position for position, filling the whole square. Enclosed by pale alloy walls; a great gate in the middle
of the west wall with a small tower just north of it. North-west: stepped lotus paddies full of water. North centre:
bare dark ploughed earth in ruler-straight furrows. Centre: a wide plain of gold grain with one long straight pale
mown stripe running east from a huge white harvesting machine. South: a dense red and copper forest planted in a
grid. North-east: a ring of seven round silo tops. East: dark steaming compost hills. South-east: a paved yard with
rows of small white machines. A thin pale monorail loop where the diagram's white line runs. Low light from the
west: every shadow falls east. No text, no icons, no dots, no border, no compass."""),
])


def write():
    for name, (size, refs, items) in BATCHES.items():
        out = HERE / f'batch_{name}'
        out.mkdir(exist_ok=True)
        ref_text = ''
        if refs:
            ref_text = ' ' + ' '.join(note for _, note in refs)
        text = HEAD.format(name=name, rel=REL, size=size, refs=ref_text)
        for ident, body in items:
            text += f'\n## {ident}\n{body.strip()}\n'
        (out / 'BRIEF.md').write_text(text)
        print(name, len(items))


def command(name):
    size, refs, _ = BATCHES[name]
    out = REL / f'batch_{name}'
    args = ' '.join(f'-i {p}' for p, _ in refs)
    return (f'level_generation/creatures/claude_shared/codex_slot.sh codex exec "Follow the brief in {out}/BRIEF.md '
            f'exactly. Produce the images with your built-in image generation tool and save them as specified." '
            f'-c model_reasoning_effort=medium -C {REPO} -s workspace-write '
            f'--add-dir /home/pjasicek/.codex/generated_images -o {out}/codex_last_message.md '
            f'{args} < /dev/null > {out}/codex_run.log 2>&1')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--cmd':
        print(command(sys.argv[2]))
    else:
        write()
