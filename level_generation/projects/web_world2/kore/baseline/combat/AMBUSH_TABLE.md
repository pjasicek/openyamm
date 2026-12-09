# Kore: the ambush table (K-14)

Written by `tools/derive.py`; do not edit. It joins three files: the space, trigger and tell from lane W's `world/breakables.yml`; who waits from `placement.yml` (groups with `ambush:`); what the player sees and hears, why it is fair and how a Studio map scripts it from `ambushes.yml`. The rules common to all are at the end. A star marks the ones meant to be remembered.

| Map | Ambushes | By kind | Bodies that wait | Share of the map's fighting monsters |
| --- | --- | --- | --- | --- |
| The Rind | 2 | 1 thaw, 1 dome | 18 | 13 % |
| The Lock | 1 | 1 drop | 6 | 23 % |
| The Cold Stacks | 3 | 1 drop, 1 thaw, 1 burst | 17 | 38 % |
| The Rimeworks | 2 | 1 hatch, 1 burst | 14 | 25 % |
| The Glasshouse | 2 | 1 drop, 1 burst | 12 | 24 % |
| The Apiary | 2 | 1 drop, 1 burst | 16 | 18 % |
| Heartwood | 3 | 2 cells, 1 drop | 6 | 8 % |
| The Aviary | 1 | 1 drop | 4 | 8 % |
| The Granary | 2 | 1 reveal, 1 drop | 9 | 12 % |
| The Sunken Terraces | 3 | 1 cells, 1 flood, 1 reveal | 9 | 22 % |
| The Rot | 3 | 1 hatch, 1 drop, 1 reveal | 16 | 29 % |
| The Byre | 1 | 1 cells | 4 | 17 % |
| The Threshing Hall | 3 | 1 drop, 1 hatch, 1 burst | 20 | 20 % |
| The Sun Rail | 2 | 1 drop, 1 hatch | 4 | 8 % |
| Midsummer | 3 | 1 burst, 1 drop, 1 cells | 6 | 11 % |
| Firstleaf | 4 | 2 burst, 1 thaw, 1 reveal | 22 | 8 % |
| Lastleaf | 4 | 2 hatch, 1 burst, 1 reveal | 28 | 10 % |
| **All** | **41** | | **211** | |

## The Rind

### R-1 Thawing canisters

- **Kind and place:** thaw; The Drift.
- **Trigger (lane W):** the party steps within 640 of the canister (a ring of floor plates), once each. **Tell:** A lit seam and meltwater or mist.
- **Who waits:** 4 Yeti, 2 Rime Sentry, 4 Rime Weaver, 1 Rime Colossus, 1 Silverback Yeti.
- **The player sees and hears:** Six of the Drift's fourteen canisters steam. As the party comes within 640 a seam lights round the lid, meltwater runs for two seconds with a hiss and a crack of ice, the lid drops and what waited a thousand years steps out: two Yetis, or two Rime Sentries, or four Rime Weavers, or one Rime Colossus, or a Silverback.
- **Why it is fair:** Only steaming canisters are trapped; the eight loot canisters never steam. Each opens once, alone, with open ice on every side, and the ring that wakes it can be walked round. The way back: open ice on every side.
- **In Studio:** thaw. One plate ring and one group a canister (groups 61 to 66).

### R-2 Shapes under the ice

- **Kind and place:** dome; Antenna Field; 6 domes of clear ice on the floor, each 768 across and 320 high, tagged, 100 hit points. No pit: the walker stands on the court's own floor and walks out when its dome breaks.
- **Trigger (lane W):** a step on the ice beside a blister, off the cleared way between the track and the hatch. **Tell:** a dark shape inside clear ice
- **Who waits:** 4 Rime Walker, 2 Rime Sentry.
- **The player sees and hears:** Beside the cleared way across the Antenna Field are six blisters of clear ice, each with a dark shape curled in it and a fault tag on a stake beside it. The ice ticks. A step on the ice beside one, or a blow that breaks it, and it shatters upward: a Rime Walker stands up out of the shards (two of the six are Rime Sentries).
- **Why it is fair:** The cleared way between the track and the hatch is never trapped. Every blister shows its shape from 2,000 units, and each wakes alone. A blister has 100 hit points: two arrows from the way break one and its walker stands for three seconds (two turns) before it comes. The party that never leaves the way meets none of them. The way back: the cleared way is never trapped.
- **In Studio:** dome. Each blister is a destructible dome of 100 hit points on the court's floor over its own plate, with no pit under it (lane W's R-2, a floor-level dome). The occupant stands hidden at floor level inside it. One plate, one destructible and one group a blister.


## The Lock

### D01-1 The ceiling drawers

- **Kind and place:** drop; Decon vestibule; 2 slabs 1024 x 768, recess 448.
- **Trigger (lane W):** a scan bar passes over the party (a floor plate under each bar's path), once. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 6 Pruner.
- **The player sees and hears:** Two long drawers in the vestibule's ceiling are framed in cyan light. Three scan bars slide down the room. When a bar crosses the party the frames flash, the ship's voice says "This specimen is out of its bed", the drawers tip open and three Pruners unfold from each.
- **Why it is fair:** The first ambush on Kore and the gentlest: six light bodies (140 hit points), the frames lit from the door, the west door open behind. Shoot out the three scan emitters (60 each) and the drawers never open. The way back: the west door stays open.
- **In Studio:** drop. A plate under each bar's path; the event checks that an emitter still stands.
- **If the slab drop fails its proof (K-19):** second form: the same flyers wait hidden in the air against the vestibule's north wall, over the lockers, and are moved under the slab as it breaks. Last resort (lane W): burst: two wall drawers 1,024 wide in the south wall, each a locker 1,280 by 1,024.


## The Cold Stacks

### D02-1 Filed overhead ★

- **Kind and place:** drop; Index hall; 3 slabs 768 x 1024, recess 448.
- **Trigger (lane W):** a click on the index console at the hall's east end. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 4 Rime Walker, 2 Rime Sentry.
- **The player sees and hears:** The index console at the hall's east end shows three tags lit, and three ceiling drawers are framed in the same cyan. Click the console: the frames flash for two seconds, the drawers tip, and six frozen bodies come down in a shower of frost and stand up: four Rime Walkers, two Rime Sentries. The hall's crew turns on them.
- **Why it is fair:** It is the party's own click, on a console that also lights the hall's loot drawers. What falls is stock, so the Gardener crew in the hall (six Pruners and an Arborist) fights it: the player has ordered a three-way. The way back: they land in the hall's middle; both doors stay open.
- **In Studio:** drop on `click`. Three slabs, one group (67).
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden on the floor behind the north row of index towers, against the drawer wall, and is moved under the slab as it breaks (needs W-12). Last resort (lane W): burst: three drawer bays in the north wall, each 1,280 by 1,024.

### D02-2 The five tubes

- **Kind and place:** thaw; Tube gallery.
- **Trigger (lane W):** breaking any tube, or a step past the gallery's middle: the five crack one after another, 2 s apart. **Tell:** A lit seam and meltwater or mist.
- **Who waits:** 1 Glass Widow, 2 Yeti, 2 Rime Sentry.
- **The player sees and hears:** Of the gallery's twelve tubes five are lit from below and what floats in them is whole. Break any tube, or walk past the middle, and a crack runs up the first with a note like a wet finger on glass; then the next, two seconds apart: a Glass Widow, two Yetis, two Rime Sentries.
- **Why it is fair:** They can be counted from the door, they come one at a time, and the gallery's patrol (two Arborists, six Pruners) goes for them. Breaking a lit tube early starts the same chain: there is no quiet way, only the party's choice of when. The way back: open.
- **In Studio:** thaw. Five tube destructibles, five timers 2 s apart, one group each (68 to 72).

### D02-3 Unscheduled reader ★

- **Kind and place:** burst; Manifest console; 1 x 1536 x 1280.
- **Trigger (lane W):** the party reads the manifest (a click). **Tell:** A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through.
- **Who waits:** 2 Arborist, 4 Hedge Pruner.
- **The player sees and hears:** Beside the manifest console one wall panel is free of frost and scratched from the inside; something hums behind it. The party clicks the console and the Lantern begins to read: "Destination: Enroth. Bed status: cleared, assumed. Planting on arrival." The ship's voice cuts in, "Unscheduled reader", the panel bulges for two seconds and bursts: two Arborists and four Hedge Pruners file out.
- **Why it is fair:** The panel is in view from the door and has 300 hit points: break it first and the detail is met before the reading, with three free seconds. The Directive completes on the click either way. The door to the Thaw bay stays open. The way back: the door to the Thaw bay stays open.
- **In Studio:** burst on `click`. The Lantern's line is queued first (evt.PlayVoiceLine); the burst is a 3 s timer after it.


## The Rimeworks

### D03-1 The coolant grates

- **Kind and place:** hatch; Coolant gallery; 2 plates 1024 x 1024, pit 512.
- **Trigger (lane W):** a step onto the first bridge. **Tell:** A plate that differs from the floor round it, with a lamp, steam or a rattle.
- **Who waits:** 6 Hedge Pruner, 6 Pruner.
- **The player sees and hears:** Two grates lie in the gallery floor over the coolant, each with a blinking service lamp, steam and a rattle. A step onto the first bridge: the lamps go steady, the grates drop into the channel and a flight of six Pruners rises through the steam from each, into the weavers' webs.
- **Why it is fair:** Flyers only, and light. The bridges stay. The webs' six Rime Weavers are stock: twelve Pruners arrive in the middle of them. The way back: the bridges stay.
- **In Studio:** hatch. Two plates, groups 73 and 74; flyers rise by themselves.

### D03-2 The shape in the fin

- **Kind and place:** burst; Vane stair; 1 x 1280 x 1024.
- **Trigger (lane W):** a step onto the second landing. **Tell:** a giant's shape frozen in the ice panel of the west wall
- **Who waits:** 1 Rime Colossus, 1 Rime Sentry.
- **The player sees and hears:** In a panel of clear ice in the west wall beside the second landing a giant stands frozen with one fist raised, lit by the aurora moving in the east wall's ice across the shaft. As the party steps onto the landing the panel cracks outward from the fist for two seconds. A Rime Colossus and a Rime Sentry step out.
- **Why it is fair:** It is seen from the first landing. The panel has 200 hit points: break it from below with arrows and they stumble out with three free seconds. The ramp down stays open. The way back: the ramp down stays open.
- **In Studio:** burst. The vault is at the landing's height (z 1,536).


## The Glasshouse

### D04-1 The hanging baskets

- **Kind and place:** drop; Palm house; 3 slabs 768 x 768, recess 448.
- **Trigger (lane W):** the first mist after the party has passed the nave's middle. **Tell:** hanging baskets sway and shed petals for the 2 s the pipes hiss
- **Who waits:** 4 Orchid Mantis, 2 Petal Mantis.
- **The player sees and hears:** Three great baskets of white orchids hang over the nave. The pipes hiss for two seconds before each mist; in those two seconds the baskets sway and shed petals. On the first mist after the party has passed the middle the baskets tip and two orchid mantises drop from each.
- **Why it is fair:** The sway is the tell and comes two seconds ahead. Break the spray valve (80) and no mist ever rises: the baskets never tip, and the mantises in the beds lose their cover too. The nave is open both ways. The way back: open nave.
- **In Studio:** drop. The mist's own timer event runs it once a map variable says the party passed the middle plate.
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden among the palms on the raised beds of the nave's south side, and is moved under the slab as it breaks (needs W-12). Last resort (lane W): hatch: three planters sunk in the raised beds, covers 768 by 768.

### D04-2 The cold frame ★

- **Kind and place:** burst; Fern house; 1 x 1536 x 1024.
- **Trigger (lane W):** a step past the Fern house's middle. **Tell:** a fogged pane with shapes behind it
- **Who waits:** 1 Sower, 1 Mister, 4 Snap Pod.
- **The player sees and hears:** One pane of the Fern house's glass wall is fogged from inside and shapes move behind it. Past the room's middle the ship's voice says "This bed is overdue", the pane bursts, and a Sower rolls out with its Mister over it and four Snap Pods already rooted in the frame behind. It begins to weed: its first pods go at the snapdragons that were spitting at the party.
- **Why it is fair:** Gardeners burst out into a room of stock, so the ambush starts a three-way that favours whoever stands back. The pane has 30 hit points: one blow opens it early. Both ends of the Fern house stay open; the rooted pods never leave the frame. The way back: both ends of the Fern house stay open.
- **In Studio:** burst. Its own group; the Snap Pods are placed rooted in the vault and shown with the rest.


## The Apiary

### D05-1 Honey rain

- **Kind and place:** drop; Brood comb; 2 slabs 1024 x 1024, recess 448.
- **Trigger (lane W):** a step past the Brood comb's middle. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 8 Brood Pollinator.
- **The player sees and hears:** Two caps in the brood comb's ceiling are ringed with slow threads of honey, and the comb's hum rises as the party nears the middle. The caps tear and four brood pollinators fall from each in a rain of honey.
- **Why it is fair:** Brood are the weakest bodies in the hive (170 hit points). Both arches stay open. The threads show from the arch. The way back: both arches stay open.
- **In Studio:** drop. Two slabs, one group (78).
- **If the slab drop fails its proof (K-19):** second form: the same flyers wait hidden in the air inside the open cells of the comb's two side walls, and are moved under the slab as it breaks. Last resort (lane W): burst: two capped brood cells in the comb's walls, each 1,280 by 1,024.

### D05-2 Honey has a price

- **Kind and place:** burst; Wax works; 1 x 1280 x 1280.
- **Trigger (lane W):** a click on the honey tap or the chest. **Tell:** a wax wall that glows and buzzes
- **Who waits:** 6 Forager, 2 Soldier Pollinator.
- **The player sees and hears:** One wall of the Wax works glows from behind and shapes crawl on it; the buzz grows when the honey tap runs. A click on the tap or on the chest: the wall splits and six Foragers and two Soldiers pour out.
- **Why it is fair:** It is a click, and the room is optional. The wall has 150 hit points: break it first for three free seconds. Both doors of the Wax works stay open. The way back: both doors of the Wax works stay open.
- **In Studio:** burst on `click` (the tap and the chest call the same event, once).


## Heartwood

### D06-1 The wall opens its eyes ★

- **Kind and place:** cells; The Hollow; 1 x 1024 x 768.
- **Trigger (lane W):** a step onto the first landing. **Tell:** a knot in the bark with two amber eyes that light
- **Who waits:** 1 Old Blossom Treant.
- **The player sees and hears:** Across the Hollow, beside the first landing, there is a knot in the bark the size of a door. As the party steps onto the landing two amber eyes light in it, the bark swings open like shutters and a blossom treant stands rooted in the cell behind, already swinging. It does not come out. It throws root shards across the Hollow at the ladders.
- **Why it is fair:** The eyes light the moment a foot is on the landing and the first slam takes two seconds to fall. The ramp passes 1,024 from the knot and the slam reaches about 400: the outer rail is out of its reach, though not out of its shards. The ramp is open both ways. The way back: the ledge ramp stays open both ways.
- **In Studio:** cells. The treant is rooted (anchored) and hidden behind shut bark doors (only its eyes show, so it stays `hidden`, not `dormant`); the event `opens` the doors and `show_actors`.

### D06-2 The second knot

- **Kind and place:** cells; The Hollow; 1 x 1024 x 768.
- **Trigger (lane W):** a step onto the third landing. **Tell:** a knot in the bark with two amber eyes that light
- **Who waits:** 1 Old Blossom Treant.
- **The player sees and hears:** The same knot at the third landing, 1,536 higher. The player who met the first sees the eyes and knows.
- **Why it is fair:** The same tell, the same reach. By now the party can shoot it before stepping onto the landing: its eyes are lit, its bark is shut, and a shut knot takes no damage, so there is nothing to gain but the knowledge. The way back: the ledge ramp stays open both ways.
- **In Studio:** cells, as D06-1.

### D06-3 Cables

- **Kind and place:** drop; Bough hall; 2 slabs 1024 x 1024, recess 640.
- **Trigger (lane W):** a step past the Bough hall's middle. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 3 Senior Arborist, 1 Head Arborist.
- **The player sees and hears:** Two seams in the Bough hall's ceiling have cables hanging slack from them. Past the middle the ship's voice says "Clearing", the seams open and four Arborists come down on the cables, two a side, landing either side of the party. The garrison's Sowers and Misters are already in the hall.
- **Why it is fair:** Slack cables are this map's tell and the Spring Warden's: the party that learns it here reads her fight. The seams shake for two seconds before they give. Both ends of the hall stay open. The way back: both ends stay open.
- **In Studio:** drop. Recess 640. The cables are dressing: the Arborists fall with the slab and take no harm.
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden on the floor behind the piers of the amber windows, two a side, and is moved under the slab as it breaks (needs W-12). Last resort (lane W): burst: two knots in the hall's north wall, each 1,280 by 1,024, 640 high.


## The Aviary

### D07-1 The nest baskets

- **Kind and place:** drop; Hanging gardens; 2 slabs 768 x 768, recess 448.
- **Trigger (lane W):** a step onto the first garden deck. **Tell:** nest baskets rock and shed feathers
- **Who waits:** 4 Butcher Shrike.
- **The player sees and hears:** Two nest baskets over the first garden deck rock and shed feathers. A step onto the deck and two Butcher Shrikes burst from each.
- **Why it is fair:** Four light flyers; the ramp down stays open; the rocking shows from the ramp. The way back: the ramp down stays open.
- **In Studio:** drop. Flyers: the baskets open, nothing falls.
- **If the slab drop fails its proof (K-19):** second form: the same flyers wait hidden in the air under the ring gantry, against the wall, and are moved under the slab as it breaks. Last resort (lane W): hatch: two nest boxes sunk in the garden decks, covers 768 by 768.


## The Granary

### D08-1 The drift ★

- **Kind and place:** reveal; Silo floor.
- **Trigger (lane W):** the party pulls the gate lever and the drift sinks. **Tell:** A mound that moves.
- **Who waits:** 1 Tiller.
- **The player sees and hears:** The gate lever drains the seed drift that buries the silo's east door. As the seed sinks a mound stays behind, and moves. Seed pours off a prow; an eye opens cyan; an engine coughs twice. A Tiller that was buried here a thousand years ago starts, and charges the nearest thing in a straight line.
- **Why it is fair:** The party pulled the lever and stands at it, across the silo from the drift. The mound shows for the 3 s the seed takes to sink and the charge has its 1.2 s wind-up. The west door stays open, and the silo's crew is between the Tiller and the lever. The way back: the west door stays open.
- **In Studio:** reveal. The lever's event lowers the drift (a lift floor) and starts a 3 s timer: `show_actors` 79.

### D08-2 The chutes

- **Kind and place:** drop; Chute hall; 3 slabs 768 x 768, recess 640.
- **Trigger (lane W):** a step on a marked plate between the columns, one plate a chute. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 6 Chaff Light, 2 Mycoid.
- **The player sees and hears:** Seed and chaff sift from three chute mouths in the ceiling, each over a worn brass plate between the columns. A step on a plate: its chute coughs and dumps its load. Two chutes hold three Chaff Lights each, glowing in the dust; the third drops two Mycoids that puff where they land.
- **Why it is fair:** One plate a chute, each plain to see, and the lanes between the columns stay open: the party that steps on none meets none. The way back: the lanes stay open.
- **In Studio:** drop. Three plates, three groups (80 to 82).
- **If the slab drop fails its proof (K-19):** second form: the same flyers wait hidden in the air over the heads of the chute columns, and are moved under the slab as it breaks. Last resort (lane W): hatch: three chute mouths in the floor between the columns, covers 768 by 768, flyers only.


## The Sunken Terraces

### D09-1 The sluice grates

- **Kind and place:** cells; First cistern; 2 x 1024 x 768.
- **Trigger (lane W):** the first valve is turned. **Tell:** bubbles from two sluice grates under the water
- **Who waits:** 2 Garden Basilisk, 2 Hedge Basilisk.
- **The player sees and hears:** Swimming the First cistern the party passes two sluice grates under the water in the south wall, and bubbles rise from both. Nothing comes out. When the first valve is turned in the gallery above, the water falls, the grates swing down and four basilisks walk out along the bed and up the ramp.
- **Why it is fair:** The bubbles are seen on the swim, a room before the valve. The basilisks walk under water at half speed and the party stands on the gallery above them with bows: the water that hid them is the party's advantage. The way back: the stair out of the water is 1,024 away.
- **In Studio:** cells. The valve's event `opens` both grates and `show_actors` 83; the cells are flooded with the cistern.

### D09-2 The siphon floods ★

- **Kind and place:** flood; Root siphon.
- **Trigger (lane W):** a step at the siphon's low point, once. **Tell:** Dripping from above and a gurgle from the floor grate for 3 s.
- **Who waits:** 3 Paddy Serpent.
- **The player sees and hears:** The Root siphon slopes down under hanging lotus roots, dry. At its lowest point water drips from above and the floor grate gurgles for three seconds. Then the water comes up, knee, waist, over the head, 448 in twelve seconds, and three koi serpents come in with it. The drain wheel is at the high end, between two russet treants that have been rooted there all along.
- **Why it is fair:** Both doors stay open and 576 of air stays under the ceiling, so nobody is shut in or drowned. The koi are slower than a swimmer (360 against 384). The wheel drains the room in twelve seconds, and a koi whose water is gone dies where it lies (no XP for that, section 9 of abilities.md): the party may fight in the water or empty it. The way back: both doors stay open and 576 of air stays under the ceiling; the boss gate, half under the flood, opens at any level (the siphon's water ends at its plane); a wheel at the high end drains it in 12 s.
- **In Studio:** flood: the water volume rises with its mover (lane W's W-7, in by K-20); a 12 s timer shows the koi.

### D09-3 What waits below

- **Kind and place:** reveal; Second cistern.
- **Trigger (lane W):** the second valve is turned and the water falls. **Tell:** seen from the gallery through clear water
- **Who waits:** 2 Peacock Hydra.
- **The player sees and hears:** From the gallery the party looks down through 640 of clear water at the Second cistern's bed, where two Peacock Hydras stand among clay jars, ten heads turning to follow it. Turn the second valve and the water falls off them.
- **Why it is fair:** Nothing is hidden: it is an ambush the party springs on itself. Before the valve the hydras are slow (a walker under water moves at half speed) and can be shot from the surface or the gallery, and they spit back. The gallery's stair is the way out. The way back: the gallery's stair.
- **In Studio:** reveal without hiding: the two are placed on the bed; the valve only lowers the water.


## The Rot

### D10-1 The crust breathes

- **Kind and place:** hatch; First warm cellar; 2 plates 1024 x 1024, pit 384.
- **Trigger (lane W):** a step past the cellar's middle. **Tell:** a crust that breathes and steams
- **Who waits:** 2 Cull.
- **The player sees and hears:** Two patches of crust in the first cellar's floor rise and fall and leak steam. Past the middle each breaks and a Cull drags itself up the pit's slope.
- **Why it is fair:** The breathing is slow and plain. A Cull is slow (170) and climbs for two seconds. Both arches stay open. This room's lesson is used again outdoors on the Midden (L-2). The way back: both arches stay open.
- **In Studio:** hatch. Sloped pits, so the walkers climb; groups 86 and 87.

### D10-2 Under the great caps

- **Kind and place:** drop; Spore hall; 2 slabs 1024 x 1024, recess 448.
- **Trigger (lane W):** the first spore sac to burst in the hall, or a step past its middle. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 6 Puffcap.
- **The player sees and hears:** Two giant caps overhang the Spore hall and spores drift from their gills. The first spore sac the party bursts in the hall (or its step past the middle) shakes them: three Puffcaps let go of each and float down.
- **Why it is fair:** The party's own shot starts it, and the chain of sacs was always going to make noise. Puffcaps are slow (170). Three ways out stay open. The way back: three ways out stay open.
- **In Studio:** drop. The sacs' shared `on_destroyed` calls it once; flyers.
- **If the slab drop fails its proof (K-19):** second form: the same flyers wait hidden in the air behind the stems of the two great caps, and are moved under the slab as it breaks. Last resort (lane W): hatch: two more crust pits, as D10-1.

### D10-3 The Cull pit

- **Kind and place:** reveal; The Cull pit.
- **Trigger (lane W):** the party reaches the pit's floor. **Tell:** A mound that moves.
- **Who waits:** 4 Cull, 3 Wingless Cull, 1 Great Cull.
- **The player sees and hears:** The pit's floor is compost with mounds in it. On the ledge at the rim, two Arborists and a Sower tip a load down the wall. When the party reaches the floor the mounds move: eight Culls stand up, and the first of them goes up the ledge for the crew.
- **Why it is fair:** A mound that moves is the tell. The ledge up and the door to the cathedral stay open. The crew above is the Culls' enemy as much as the party is. The way back: the ledge up, and the door to the cathedral.
- **In Studio:** reveal. One group (88), shown in three waves 2 s apart.


## The Byre

### D11-1 The stalls

- **Kind and place:** cells; Stall rows; 4 x 896 x 640.
- **Trigger (lane W):** a click on the release lever at the east end, or a step past the aisle's middle. **Tell:** The occupants are seen behind the bars.
- **Who waits:** 4 Bronze Bull.
- **The player sees and hears:** Four Bronze Bulls stand behind brass gates, two each side of the aisle, watching. Three wranglers work the far end. The release lever is beside them. Pull it, or walk past the middle, and all four gates drop.
- **Why it is fair:** Everything is in view from the yard gate. Each gate has 200 hit points: break one and take its bull alone, four times. Or pull the lever from the door's side with a missile and let the bulls meet the wranglers first. The way back: the yard gate stays open.
- **In Studio:** cells. Four gate destructibles (200, tagged) and one lever; the bulls are `dormant: true` and the event wakes them.


## The Threshing Hall

### D12-1 The hoppers

- **Kind and place:** drop; Belt hall; 2 slabs 1024 x 1024, recess 640.
- **Trigger (lane W):** a step past the Belt hall's middle. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 2 Orchard Arborist, 4 Reaper Pruner.
- **The player sees and hears:** Chaff sifts from two hoppers in the Belt hall's roof. Past the middle one opens and two Arborists drop out; the other spills four Pruners.
- **Why it is fair:** The sifting shows from the arch; both arches stay open; the rest of the crew was in view already. The way back: both arches stay open.
- **In Studio:** drop. Recess 640 for the Arborists.
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden the two Arborists on the floor between the first belt and the south wall, the four Pruners in the air over the belts (flyers; only the Arborists need W-12), and is moved under the slab as it breaks (needs W-12). Last resort (lane W): burst: two hopper doors in the south wall, each bay 1,280 by 1,024, 640 high.

### D12-2 The rattling grates

- **Kind and place:** hatch; Sieve decks; 2 plates 1024 x 1024, pit 512.
- **Trigger (lane W):** a step onto the second deck. **Tell:** a grate that rattles
- **Who waits:** 8 Ember Seedlight, 4 Mycoid.
- **The player sees and hears:** Two grates in the sieve decks rattle over the chaff. A step onto the second deck and they fly up: eight Ember Seedlights and four Mycoids rise out of the nest below, into the Pruner flight that hunts them.
- **Why it is fair:** Flyers only, slow ones. The decks stay. It is a three-way from its first second. The way back: the decks stay.
- **In Studio:** hatch. Flyers; its own group.

### D12-3 The governor

- **Kind and place:** burst; Engine room; 1 x 1280 x 1024.
- **Trigger (lane W):** the party pulls the start lever. **Tell:** A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through.
- **Who waits:** 2 Harvest Arborist.
- **The player sees and hears:** Beside the start lever a wall panel is dented outward. Pull the lever: the engine turns over, the ship's voice says "Unscheduled start", the panel flies off and two Harvest Arborists step out of the governor bay.
- **Why it is fair:** The dent is the tell and the panel has 300 hit points. The door to the drum stays open. Two bodies, the room's own tier. The way back: the door to the drum stays open.
- **In Studio:** burst on the lever's event.


## The Sun Rail

### D13-1 The covers

- **Kind and place:** drop; Sky hatch; 2 slabs 1024 x 768, recess 640.
- **Trigger (lane W):** a click on the hatch's wheel. **Tell:** A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks).
- **Who waits:** 2 Heliostat.
- **The player sees and hears:** Two covers in the Sky hatch's ceiling hang on loose seams with cables. Turn the hatch's wheel: daylight comes in, and a Heliostat is lowered out of each cover, turning to face the party.
- **Why it is fair:** A Heliostat's beam has its two-second tell and its mirror dome is down while it is lowered. The lift stays. The way back: the lift stays.
- **In Studio:** drop. Recess 640; one Heliostat a cover.
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden on the floor in the hall's two east corners, behind the honeycomb ribs, and is moved under the slab as it breaks (needs W-12). Last resort (lane W): burst: two cover plates in the east wall, each bay 1,280 by 1,024, 640 high.

### D13-2 Under the glass

- **Kind and place:** hatch; Rail gantries; 2 plates 1024 x 1024, pit 448.
- **Trigger (lane W):** the second flare after the party steps onto the gantries. **Tell:** seen through the glass: the plate is a pane and the thing waits under it
- **Who waits:** 2 Burning Glass.
- **The player sees and hears:** Two of the gantries' floor panes show a mirror wheel folded in a cradle below. On the second flare after the party steps out, the panes slide and the two Burning Glasses are lifted into the light.
- **Why it is fair:** They are seen through the floor from the first step, and the flare that raises them is the one the party is already timing. The shutters stay. The way back: the shutters stay.
- **In Studio:** hatch by lift (`opens`), on the flare loop's second pass.


## Midsummer

### D14-1 The cold cell

- **Kind and place:** burst; Winter ring; 1 x 1280 x 1024.
- **Trigger (lane W):** a step past the Winter ring's middle. **Tell:** the shape frozen in the ice wall
- **Who waits:** 2 Rime Colossus.
- **The player sees and hears:** A giant shape frozen in the Winter ring's ice wall, as in the Rimeworks. Past the middle it cracks: two Rime Colossi.
- **Why it is fair:** The player has seen this exact wall in D03 and can break it first (200) for three free seconds. The arch stays open. The way back: the arch to the Calendar hall stays open.
- **In Studio:** burst.

### D14-2 The last baskets

- **Kind and place:** drop; Spring ring; 3 slabs 768 x 768, recess 448.
- **Trigger (lane W):** a step past the Spring ring's middle. **Tell:** hanging baskets sway and shed petals
- **Who waits:** 3 Ghost Mantis.
- **The player sees and hears:** Three hanging baskets sway and shed petals, as in the Glasshouse. Past the middle a Ghost Mantis drops from each.
- **Why it is fair:** The Glasshouse taught it. The arch stays open. The way back: the arch stays open.
- **In Studio:** drop.
- **If the slab drop fails its proof (K-19):** second form: the same group waits hidden in the blossom of the ring's raised beds, and is moved under the slab as it breaks (needs W-12). Last resort (lane W): hatch: three planters sunk in the floor, covers 768 by 768.

### D14-3 The Deep Tiller

- **Kind and place:** cells; Harvest ring; 1 x 2048 x 1536.
- **Trigger (lane W):** a step past the Harvest ring's middle. **Tell:** The occupants are seen behind the bars.
- **Who waits:** 1 Deep Tiller.
- **The player sees and hears:** Behind bars at the west side of the Harvest ring a Deep Tiller sits with its eye dark. Past the middle the eye lights, the bars drop and it charges.
- **Why it is fair:** It is seen from the arch and its charge has the Tiller's 1.2 s wind-up and straight line. The arch stays open. The way back: the arch stays open.
- **In Studio:** cells; opening 1,024 x 768 for a body 168 x 246.


## Firstleaf

### F-1 The fogged house

- **Kind and place:** burst; Nursery Rows (Nursery Rows, the second glasshouse); the house itself, 3,072 by 1,536.
- **Trigger (lane W):** the party walks between the two houses. **Tell:** fogged panes with shapes behind them
- **Who waits:** 5 Orchid Mantis, 3 Petal Mantis.
- **The player sees and hears:** Of the two glasshouses in the Nursery Rows one is clear and one is fogged white inside, with shapes pressed to the glass and a ticking on the panes. Walk between the houses and eight panes burst outward at once: five Orchid Mantises and three Petal Mantises.
- **Why it is fair:** The fogged house is plain from sixty paces. One arrow through a pane lets them out early, through that one hole, in a file. Open ground all round; fourteen cells from the Glasshouse halt. The way back: open ground.
- **In Studio:** burst outdoors: the eighteen panes are structures, each with the tag (outdoor destructibles with W-9; the Glasshouse Pane stand-in row in slice 1). A broken pane, or the deck clock (Kore.partyNear, the gap between the houses), shows its group.

### F-2 The shears come close ★

- **Kind and place:** burst; The Parterre (The Parterre, second ring); a hedge room 1,536 square behind a thin panel.
- **Trigger (lane W):** the party passes the panel. **Tell:** the snip of shears grows louder and the hedge shakes
- **Who waits:** 1 Senior Arborist, 1 Broadcast Sower, 6 Hedge Pruner.
- **The player sees and hears:** The whole deck has a distant snip of shears under the wind. In the Parterre's second ring it grows loud, and a stretch of hedge with brown leaves shakes. As the party passes, the hedge falls outward and a pruning crew steps through: an Arborist, a Sower and six Pruners, a thousand years behind on this maze.
- **Why it is fair:** The sound and the brown leaves. The panel has 120 hit points: cut it first and the crew is caught at work, three seconds late. The walk runs on both ways, and the maze's mantises are stock: they are waiting for the crew, not only for the party. The way back: the walk runs on both ways.
- **In Studio:** burst outdoors: the thin hedge panel is a structure (W-9; the Thin Hedge Panel stand-in row until then). Its breaking, or the deck clock (Kore.partyNear), shows its group.

### F-3 The Fall's ice

- **Kind and place:** thaw; The Fall (The Fall); the frost circle.
- **Trigger (lane W):** the ice block is broken, or the party stands by it for 10 s. **Tell:** A lit seam and meltwater or mist.
- **Who waits:** 2 Silverback Yeti.
- **The player sees and hears:** A block of ice in the frost circle with a lit seam and meltwater round it, and two big shapes inside. Break it for the canister under it, or stand by it ten seconds: two Silverback Yetis.
- **Why it is fair:** The shapes are seen. The party chooses when, and the ten seconds are a warning, not a trap. Open ground. The Rime Walkers under the snow stand up at the yetis' roar, the Fall's second beat. The way back: open ground.
- **In Studio:** thaw outdoors: the ice block is a structure (W-9; a stand-in row until then). Its breaking, or ten seconds of Kore.partyNear, shows its group.

### F-4 Rings on the water

- **Kind and place:** reveal; The Lilymere (The Lilymere's west reeds); a reed bed 4 cells across.
- **Trigger (lane W):** the party wades in. **Tell:** rings on the water
- **Who waits:** 3 Brocade Serpent, 1 Dragon Koi.
- **The player sees and hears:** In the Lilymere's west reeds rings spread on still water. Wade in and four koi serpents rise.
- **Why it is fair:** The shore is two cells behind and koi never leave the water. A party that reads the rings shoots from the bank. The way back: the shore is two cells behind.
- **In Studio:** reveal outdoors: the deck clock (Kore.partyNear, the reed bed); its own group; leashed by koi.lua.


## Lastleaf

### L-1 The field bays

- **Kind and place:** hatch; Gold Fields (Gold Fields, south of the swath); two field hatches 1,536 by 2,048 over bays 512 deep with a ramp.
- **Trigger (lane W):** the party crosses the bare rectangle. **Tell:** a bare rectangle in the stubble with four warning posts
- **Who waits:** 2 Harrow Tiller.
- **The player sees and hears:** South of the swath lies a bare rectangle of stubble with four warning posts. Cross it and two hatches lift: a Harrow Tiller drives up the ramp out of each.
- **Why it is fair:** Four posts and bare ground in a field of grain. The Tillers climb a ramp for three seconds before they can charge. Open field. The way back: open field.
- **In Studio:** hatch outdoors: the hatches are faces hidden by the deck clock's event (Kore.partyNear, the bare rectangle); the bays have ramps. Its own group.

### L-2 The Midden breathes

- **Kind and place:** hatch; The Midden (The Midden); three pits 1,024 across and 384 deep under crust plates.
- **Trigger (lane W):** the party steps on a crust, or breaks it. **Tell:** a crust that breathes and steams
- **Who waits:** 1 Cull, 1 Wingless Cull, 1 Great Cull.
- **The player sees and hears:** Six crusts on the Midden rise and fall and steam. Three hold loot. Under the other three a Cull waits: a Great Cull under one.
- **Why it is fair:** The Rot's first cellar taught it. Each crust is a fixture of 100 hit points: break it from a distance and the Cull climbs out toward a party that is ready. Open ground. The way back: open ground.
- **In Studio:** hatch outdoors: the crust plate is a structure (W-9; a stand-in row until then). Its breaking, or Kore.partyNear on the crust, shows that pit's group.

### L-3 The cracked silo

- **Kind and place:** burst; The Granary (The Granary, the cracked silo); the silo's inside, 1,536 across.
- **Trigger (lane W):** the wall is broken, or the party stands under the crack for 10 s. **Tell:** seed trickling from a crack
- **Who waits:** 6 Rook Gleaner, 2 Carrion Gleaner.
- **The player sees and hears:** Seed trickles from a crack in one silo's wall. Break the wall for the ramp of seed it makes, or stand under the crack ten seconds: the wall gives and a flock of eight gleaners boils out with the seed.
- **Why it is fair:** Gleaners go for the party only while it carries a seed and Lastleaf has an empty Cradle; otherwise they scatter over its head, and the Granary's Pruners chase them. The trickle is the tell. The way back: open plinth.
- **In Studio:** burst outdoors: the cracked silo wall is a structure (W-9; a stand-in row until then). Its breaking, or ten seconds of Kore.partyNear under the crack, shows its group.

### L-4 The leaf drifts

- **Kind and place:** reveal; The Russetwood (The Russetwood, three leaf drifts); clearings 4 cells across.
- **Trigger (lane W):** the party comes within 768 of a drift. **Tell:** a drift whose leaves turn in a slow swirl
- **Who waits:** 3 Leafmane Alpha, 12 Greenwolf.
- **The player sees and hears:** In three clearings of the Russetwood a drift of leaves turns in a slow swirl with no wind. Within 768 the drift explodes: a Leafmane Alpha and four Greenwolves.
- **Why it is fair:** A swirl with no wind, seen down the ride. The rides run on both ways, and a pod hung over two of the three drifts can be shot down on the pack first. Fleet Foot outruns them. The way back: the rides run on both ways.
- **In Studio:** reveal outdoors: the deck clock (Kore.partyNear, 768 from the drift); one group a drift (101 to 103).

## Rules common to all

- **Three free seconds.** Everything an ambush hides behind carries the fault tag and has hit points (K-25): a wall or pane lane W's number, a ceiling slab 150, a floor plate or an ice blister 100. The party may break it first. Then the occupants are shown at once but turn hostile three seconds later (the breakable's `on_destroyed` calls an event that does `show_actors` and starts a 3 s `timer` whose `lua` effect is evt.SetMonGroupBit(group, Hostile, 1)). Breaking in first buys three seconds of free blows: two free turns in turn-based mode. The same on every map, so it is learned once. Bars (cells) have no tag and do not break; the Byre's stall gates do (200).
- **One voice.** Where Gardeners are the occupants the ship's voice speaks one calm line as the space opens ("This bed is overdue." "Unscheduled reader." "Clearing."). Where stock is, there is no voice: only the thing itself.
- **Never.** No ambush in a map's first room, within six cells of a halt, Cradle, type bed or beacon (lane W's check), on the way back out of a boss room, or twice in one room. No occupant has a missile it can fire in the first second. Nothing an ambush releases is stronger than the room's own tier.
- **Xp and loot.** Occupants are ordinary placed monsters: they pay XP and loot when the party kills them, are counted in TOTALS.md, and come back with a map refill (the slab, wall or pane is rebuilt by the refill too).
- **Secrets.** Lane W's six secret vaults (D01-S, D06-S, D07-S, D08-S, D10-S, D13-S) hold a chest and nobody. A secret is a reward for breaking the right panel, and the player must be able to trust that.

## How each kind is scripted in a Studio map

- **Drop.** First form: the occupants stand hidden on a hanging platform that closes a ceiling recess. Event (`step` on a plate or `click`, `once`): `destroy` the platform's destructible, `show_actors` the group. They fall with the rubble and land where the slab was. Flyers (Pruners, pollinators, seedlights, mycoids, shrikes) unfold in the air instead. Second form (K-19, if the first fails proof P4): the slab hangs empty and the same group waits hidden in the room (`fallback.waits`); the event first moves each member to the slab's place at the recess's height (evt.SetMapActorPosition in a `lua` effect), then `destroy`, then `show_actors`, all in one event, so the fall looks the same. Never a summon: the bodies are the room's own, counted, paid and saved as placed. A walker in the air needs lane W's W-12; a flyer does not. Last resort: lane W's `last_resort` for that room. The slab has 150 hit points and the tag: an arrow at it springs the drop from the door.
- **Burst.** The occupants stand hidden in a sealed vault behind a door leaf that is a destructible. Event: `destroy` the leaf, `show_actors`. They come out through one opening, so they arrive in a file, not as a ring.
- **Cells.** The occupants are seen behind bars from the start: placed with `dormant: true` (K-20, lane W's W-10), in the open, neither hidden nor hostile. Event: `opens` the bars and wakes the group (evt.WakeGroup).
- **Hatch.** The occupants wait hidden under a breakable plate (100 hit points, tagged on a stake). Event: `destroy` the plate, `show_actors`. Flyers rise; walkers walk up a sloped side or a ramp, or (the Heliostats) are lifted on a platform (`opens` a lift).
- **Dome.** The occupant stands hidden at floor level inside a dome of clear ice on the floor (a destructible decoration of 100 hit points, tagged on a stake), over a plate of its own. Event (`step` on the plate, `once`): `destroy` the dome, `show_actors`. No pit: the walker stands up out of the shards on the court's own floor and walks out.
- **Thaw.** The occupant stands hidden inside a tube or canister decoration. Event: the lid or glass plays its clip (`evt.PlayDecorationClip` through `lua`) or is destroyed, a mist puff, then `show_actors` 2 s later (a timer).
- **Flood.** A water volume tied to a mover rises (lane W's W-7, in by K-20, before slice 3). The swimmers are hidden at the grate and shown when the water is up (a 12 s timer).
- **Reveal.** The occupants are hidden in plain sight under seed, compost, leaves or water. Event: `show_actors` with a burst effect. Outdoors the trigger is an event somebody set off (a broken structure; with W-9 a trigger volume) or the deck's one-second clock asking Kore.partyNear (K-30, PLAN.md 10.8), never a test of the host's place.

## In turn-based mode (K-24)

- **Clock.** One completed turn is 1.66 s of the map's clock. A timer fires at the end of the first turn that carries the clock past it: a 2 s tell or a 3 s gurgle is two turns, the ten seconds of standing by a thing (F-3, L-3) seven turns, twelve seconds eight turns.
- **Free three seconds.** Two free turns. The occupants of a thing the party broke first stand in view and do nothing for two completed turns, then join the queue. In real time three seconds are three or four blows a member; two turns are two to four, so the reward is the same. Restated in the rule as "three seconds, or two turns".
- **Tells.** A tell that is a timer keeps its length in turns (above), so it is never shorter than in real time. A tell that is a wind-up (`charge`, `detonate`: the Bull, Old Share, the reel sweep, the stomps) lasts until that monster's next turn, so the party always has one whole turn to step out. One tell is a long attack clip, the Heliostat's beam (2.4 s with the hit at 2.0 s): the turn engine resolves a monster's action within one second (ActorActionResolutionMaxTicks), so it is the one to watch when slice 1 plays the Hatch Warden and the first Heliostat in turn-based mode. If the clip is cut, the beam becomes a `detonate`-style wind-up to the next turn.
- **Flood.** The water rises with its mover in real seconds (twelve) whatever the turns do; the koi come on the clock, eight turns after the trigger. In turn-based mode the party therefore has the risen water to itself longer, never shorter. 576 of air stays under the ceiling, so the flood asks for no breath in either mode.
- **Breath.** Fifteen seconds are nine turns. A turn's swim is about 390 units (130 movement points at 384 a second), so a breath carries 3,500 units in turn-based mode against 5,760 in real time. Lane W's dives fit: the Lily tank's chest 3 turns, the third valve 4, the Thawed's sunk canister 5, the Drowned seedbank 6 of the 9. After the ninth turn every member loses a sixth of its health about once a turn (five times in six turns). A fight under water spends breath at one turn a turn: the meter must show ninths (lane S; proof P6).

| Kind | In turn-based mode |
| --- | --- |
| drop | The plate's event runs on the party's step; a console's or a wheel's on the click, which costs no turn. The slab and the bodies fall in real time and are down before the next attack stage; they act in it, first. Broken first: two free turns. Second form: the same, the move is in the same event. |
| burst | As the drop. The occupants leave the vault in their own turns, about half a second of walking each, so the file is longer and the party has more turns per body. |
| cells | The bars open in real time on the step or the lever; the dormant occupants wake and join the next attack stage. A gate broken first (D11-1, 200): that stall's occupant alone wakes, after two free turns. |
| hatch | The plate breaks on the step. Flyers rise and act in the next attack stage. Walkers climb in their turns: the Tillers' three seconds of ramp (L-1) are about six turns. |
| dome | The dome breaks on the step and its walker stands up at once on the floor, acting in the next attack stage; no climb, so no turns spent coming out. Broken first from range: two free turns, then it comes. |
| thaw | The lid's clip plays in real time; the occupant is shown two turns after it starts (a 2 s timer). Six canisters (R-1) and five tubes (D02-2, 2 s apart): one every two turns. |
| flood | See `flood` above: the rise is real time, the koi eight turns. |
| reveal | Indoors the reveal is an event of the lever, the valve or the step and runs at once. On the decks the clock that asks Kore.partyNear runs once a completed turn, and a turn's walk is about 390 units, so a pack may stand up one turn's walk inside its ring: L-4's 768 becomes 380 at the least, still outside a blow's reach. |
