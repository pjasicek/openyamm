# Kore: the build order and the budget request (lane S, rulings K-27 and K-28, 2026-12-04)

Two things the orchestrator needs before work starts: the order in which Kore is built, with slice 0 and the
outdoor-destructibles lane in it, and what to ask the user for.

## 1. The build order

Slices are built one after another. Lanes named "beside" run at the same time as a slice and never hold it up.

| Step | What is built | What it needs first | It is done when |
| --- | --- | --- | --- |
| A. The shared library (K-22) | The Lantern and Directives library both planets run, with the way home and `partyNear` in it; Hesper's gate ring and beacons send the party home; Hesper's three texts reworded | S-5 or its build-time copy; S-13 for the exact refusal | Hesper's route is re-run once and passes; a Hesper party can go home from a beacon without a spell |
| B. The engine's small items for slices 0 and 1 | W-1 (the held hour) first of all; then S-1, S-2, S-3, S-4, S-7, S-8, S-10, S-11, E-1, W-10's `dormant`; W-12 only if slice 0 asks for it | Nothing | Each has its test |
| C. Slice 0: two throwaway proof maps (K-27) | `kr_p0.blv` and `kr_p1.odm` (lane W's `world/SLICE_0.md`): glass over the miniature, both forms of the slab drop, a swimmer, the held hour indoors and outdoors, four vegetation patches for frame rate, a hanging fixture, an unseen-box row, and the proof field itself at the decks' 180 cells (K-33). The drop, the swimmer and breath also in turn-based mode (K-24) | W-1; lane C's three stand-in rows | All fourteen proofs pass or have taken their fallback. Every fallback changes room geometry or tree counts, so no real map is generated before this |
| Beside C: art | Tile sets, skies, the plant atlas, the prop kit, the first bodies, the eleven box pictures, item icons | The budget (section 2). Until it is granted: stand-in bodies and unvoiced lines (K-28) | |
| D. M-2: the star chart with two planets | Every planet drawn and chosen; Kore's unnamed state; the course line | Nothing | Kore can be picked on the chart. Until then tests reach it by the console |
| E. Slice 1: the proof of play | The Rind (`kr_rind.blv`), D01 the Lock, D02 the Cold Stacks, the west third of Firstleaf, D04 the Glasshouse | A to D | From a finished save: the Web, Kore, break the first ice shelf, look down, the Lock's ceiling drop, read the manifest and be interrupted, plant a seed, kill the Pale Lady, eat, go home from the beacon lamp. The ceiling drop and the Hatch Warden are also played in turn-based mode (K-24) |
| Beside E: the W-9 lane (K-15) | Outdoor destructibles to the indoor contract, outdoor trigger volumes with an event output, the bake reading the scene's destructibles | Nothing | Before slice 2. Lane C's stand-in rows retire. No deck is released with a row standing in for a structure |
| F. Slice 2: spring | The rest of Firstleaf, D05 the Apiary, D06 Heartwood, D03 the Rimeworks | E; W-9 | Two Almanacs taken; the Season Lock opens; seven Cradles, three type beds and seven halts work |
| G. W-7 | A water volume tied to a mover | Nothing | Before slice 3 (D09's cisterns and the siphon) |
| H. Slice 3: autumn | Lastleaf, D08 the Granary, D09 the Sunken Terraces, D10 the Rot, D12 the Threshing Hall; the Regard; W-6 for the wheels and the drum | F, G | The third Almanac; the diving dungeon; the Sire and Old Share (E-3 for its charge) |
| I. Slice 4: Midsummer | D13 the Sun Rail, D14 Midsummer, the turned year (skies, weather, the chart's last state), the completion certificate | H | Turn the Year, and the first night |
| J. Slice 5: balance | Standard and MAW against finished MM6, MM7 and MM8 parties; solo; co-op | I | Standard within a tenth of Hesper per stage (it is, on paper). MAW's stage 4 corrected by a Directive factor in Kore's MAW balance file (K-29). Voice recorded |
| K. Built last (K-5) | D07 the Aviary and D11 the Byre, with their type seeds, relics and Directives | J | They can still be cut: nothing counts them until they exist |
| With the co-op lane | M-1 (a guest answers a choice box, CO-113) and the per-party test inside `partyNear` (CO-111, K-30) | Nothing of Kore's | Neither gates a slice |

## 2. The budget request (K-28)

Hesper's figures are what its ledger shows (`level_generation/projects/hesper_hive/SPENDING.md`, 676 rows, summed
by lane). Kore's are estimates at Hesper's own rates.

### Meshy (3D models)

| Lane | Hesper spent | Kore, estimated | How Kore's figure is made |
| --- | --- | --- | --- |
| Creatures | 940 | 1,050 | 13 new models at about 60 (Hesper's new bodies ran 25 to 95), less for the eight rigid machines, which are modelled in Blender and only painted; 30 reused bodies repainted at about 15 each; about ten rigid parts (crests, tail fans, crowns, four Warden skins) |
| Props | 1,015 | 1,000 | About 45 kinds at Hesper's 22 a prop: the hull, monorail, glasshouse and comb kits, silos, the Cradle's states, the type bed, the handcar, the beacon lamp, the fault tag, canisters, tubes, taps and basins. Trees and hedges are Blender scripts and cost nothing here |
| Items on the ground | 180 | 280 | About 25 models at Hesper's 11: the seeds share one in seven tints, the type seeds one |
| **Total** | **2,135** | **2,330** | **Cap asked for: 2,500** |

### ElevenLabs (voice, music, sound)

| Lane | Hesper spent | Kore, estimated | How Kore's figure is made |
| --- | --- | --- | --- |
| Voice | 8,451 (65 lines) | 12,400 | 95 lines at Hesper's 130 a line with its retakes: 87 of the Lantern's, five of the ship's in a second voice, the Web's reworded greeting, two for Hesper's way home |
| Music | 18,781 (12 takes) | 20,300 | Ten tracks, one a map or a tile set as Hesper's rule has it (H-101), at 1.3 takes a track: the Rind and its three dungeons, Firstleaf, Lastleaf, the glasshouses, the Apiary, Heartwood, the granaries, the Rot, the sun-works, the turned year |
| Sound effects | 2,736 (149 takes) | 2,800 | About 100 sounds at 1.5 takes: 13 new bodies, five missiles, the hazards, what breaks, the Cradle, the handcar, the gate |
| Ambience | 2,475 (15 takes) | 2,500 | Twelve beds: the Rind, each deck before and after the ending, seven dungeon beds |
| **Total** | **32,443** | **38,000** | **Cap asked for: 40,000** |

### What costs no credits

Textures (seven tile sets of about eight faces, about twenty terrain materials), the skies, 47 item icons, the
eleven box pictures, the chart's three discs and the Lantern's portrait are Codex image work, as on Hesper.

### The request, in two sentences

Kore needs about what Hesper spent: a Meshy cap of 2,500 credits and an ElevenLabs cap of 40,000, before slice 1's
creature, prop and voice lanes start. Until they are granted, slices 0 and 1 run on stand-in bodies and unvoiced
lines, and nothing is spent.
