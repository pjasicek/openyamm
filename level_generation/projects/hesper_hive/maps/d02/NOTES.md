# D02 The Kennels (`hh_d02.blv`)

Concept: "rows of bone cages along a long hall, a raised overseer walkway, gnawed bones of big alien beasts. The
alpha's pen waits behind a jaw-shaped gate." Fight: Kennelmaster Vharg pulls the lever and every cage opens at once;
Three-Jaws, the Cerberus, comes out last. Reward: Collar of Three-Jaws (lane W's kill hook, with Empty the Kennels).

## Source

`gen.py` writes `rooms.yml`, `objects.yml`, `wiring.yml`; `project.yml` is hand-written. Helpers `../common.py`.

## Layout (16 rooms)

| Room | Job |
| --- | --- |
| Kennel Gate (entry) | arrival, exit door south; Kreegan handlers |
| Feed Store | off the entry: meat trough, a chest |
| Overseer Stair | 18 steps of 16 up to the west walkway (288) |
| Cage Hall | 768 × 3168, 704 high, troughs; the jaw gate in its north wall under the overseers' crossing |
| Bone cages ×8 | 448 square, 256 high, under the walkways, hinged cage doors (one hound each) |
| West / East Walkway | galleries at 288 open to the hall (parapets), joined by the crossing over the jaw gate |
| Kennelmaster's Den | off the east walkway; a chest |
| Alpha's Pen | 12-sided behind the jaw gate (a two-leaf gate parting up and down); Three-Jaws, the boss chest |

## Mechanics (wiring)

- `evt:release` (step into the cage hall, once, while Vharg (group 31) lives): every cage door opens (the hounds,
  group 30, come out) with "Vharg hauls on the lever. Every cage swings open!". The lever on the east walkway
  (`switch:lever`) opens them too if Vharg is already dead.
- `evt:alpha` (timer, once): hounds and Vharg dead → the jaw gate opens, Three-Jaws (group 32) comes out.
- `evt:jaw_gate`: says why the gate does not open by hand.
- Empty the Kennels and the Collar come from lane W's kill hook on Three-Jaws (no wiring).

## Installed map

Map 9212 uses the Hesper bone, grate, jaw, flesh and chitin surfaces. A horn brazier lights the cage hall, the alpha pen holds a bone kennel and the skull sits in the Feed Store. The Cinder Reach return is (-14144, 3376, 1184), facing south. Track 93002 plays with the kennel ambience.

The 256 × 256 tooth gate matches the square outer jaw. The Feed Store’s original 192-unit iris stays on the side of the entrance hall. The store extends east and south to house a 300-unit-high horned skull clear of that door, the native chest and the meat trough. Across the four distance meshes the skull has 63 units of wall clearance. The alpha’s long kennel runs north–south against the western flank of the pen, retaining 22 units to the hull and a clear path up the middle to the hoard. `feed_store.yml` opens the door from each side with the interaction key and opens and loots the store chest. [Feed-store views](../../../../../output/hesper_hive/D/joins/d02/feed-iris.jpg) · [Alpha pen](../../../../../output/hesper_hive/D/joins/d02/alpha-kennel.jpg)

The private-root Studio audit reaches all sixteen rooms with the gates open. The walking scenario checks all eight separate cage movers, the closed alpha gate while Vharg lives, the jaw gate after his death and that of his pack, the collar award and the alpha's chest. See `playtest.yml` and `tour.yml`.

## Revision (lane KD2, 2026-11-25; maps/REVISION_D01_D03.md)

18 rooms. The Cage Hall has a rib vault to 960 over x -256..256 (maps/kit.py `rib_vault`), bone arches every 384
springing from the walkway parapets, none over the crossings; a second overseers' crossing at mid-hall (y
1248-1376, top 288). Every cage has chamfered back corners and a bed of bone and straw (rise 48) with its ember vent
in front; w2 and e2 are 640 deep (the Hellmaws'). The Alpha's Pen has rough walls (step 128, depth 32; its cone has
an outline 64 inside the walls, as rough walls need) banded basalt/chitin/flesh, and the alpha's rock (two 48 steps,
8-gon) at its north side, where Three-Jaws lies; the alpha's chest stands at its foot. The Feed Store has the
Endurance cask south of the meat trough. Vharg's Stash (secret, `door:stash`, behind the den's plain north wall)
holds the Accuracy cask and a Spoils Cage. `playtest.yml` crosses the new crossing, opens the secret, loots the stash
and drinks both casks.
