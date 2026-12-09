# Kore production: the frame (2026-12-04)

The skeleton the orchestrator's plan (`PLAN.md`) and the eight lane documents (`lanes/<lane>.md`) are written to.
It fixes the lanes, the waves, the interfaces, the budgets and the document shapes. The design itself is the
baseline: `BASELINE.md` (index), `DECISIONS.md` (K-1 to K-32, settled), `baseline/world/`, `baseline/combat/`,
`baseline/systems/`.

## The goal

Kore playable end to end from a finished MM6, MM7 or MM8 save: Web of Worlds, the Rind, two decks, fourteen
dungeons, the ending and the turned year, at the look of the concept paintings, balanced like Hesper, in co-op and
under MAW. Built in the order of `baseline/systems/BUILD_ORDER.md`.

## Budgets (K-31, the user)

| | Cap | Split |
| --- | --- | --- |
| Meshy | 5,000 credits | Lane C 2,300 · lane P 1,900 (props, items on the ground) · orchestrator's reserve 800 |
| ElevenLabs | 90,000 credits | Lane L: the Lantern's and the ship's voice up to 45,000 · music 24,000 · sound effects 5,000 · ambience 4,000 · orchestrator's reserve 12,000 |
| Codex image generation | no limit | every lane; through `level_generation/creatures/claude_shared/codex_slot.sh` (sixteen shared slots) |

Every Meshy job and ElevenLabs call is a row in `SPENDING.md` (lane, date, what, credits, running total). A lane
that reaches four fifths of its split tells the orchestrator before the next job.

## The eight lanes

| Lane | Name | Owns | Heavy jobs |
| --- | --- | --- | --- |
| E | Engine and Map Studio | Every C++ and Studio item in the three `ENGINE_WORK.md` files, with tests; the outdoor-destructibles lane (K-15); the two-planet star chart; the deck miniature tool's engine side | C++ builds |
| W | World data and scripts | The world package (`assets_dev/worlds/kore`, written by a `build.py` from the baseline's YAML as Hesper's is), monster, item and map rows, Directives, the shared Lantern library both planets run (K-22), `kore_common.lua` (Cradles, handcars, the way home, `partyNear`), the Web of Worlds data, MAW's Kore balance file, scenarios and the route tests | game runs |
| T | Look: textures, terrain, skies, pictures | The art direction and its calibration targets (paint-overs), seven tile sets with their maps, terrain materials, the plant atlas, sky presets and weather looks, the fault tag's art, item icons, box pictures, chart discs, loading screens | Blender bakes for maps, if any |
| P | Models: props, vegetation, structures | Meshy props by the prop playbook, trees and hedges by the Blender scripts, the structures that are built geometry (the First Tree, the Combine, silos, glasshouses, hull and Season Lock wall modules, the monorail kit, the Spill), the deck miniatures, items on the ground | Blender |
| C | Creatures | Every body in `baseline/combat/monsters.yml`: new bodies, new meshes on old rigs, reskins, attachments; rigs, clips, LODs, colour tiers, installs and bindings; the stand-in rows of slice 0 | Blender |
| O | Outdoor maps | `kr_p1.odm` (slice 0), `kr_firstleaf.odm`, `kr_lastleaf.odm`: terrain, edges, sites, vegetation placement, monorail, structures placed, monster placement from `placement.yml`, mist, weather, bakes, minimaps | oymap builds, bakes, game runs |
| D | Indoor maps | `kr_p0.blv` (slice 0), `kr_rind.blv` and the fourteen dungeons: rooms from `dungeons.yml`, breakables, water, ambush spaces, movers, placement, lighting bakes | oymap builds, bakes, game runs |
| L | The Lantern and audio | The Lantern's script in her voice (K-32) with the event and surprise lines, the ship's voice, recording and install; music, ambience, monster and world sounds | none |

A lane is one worker at a time, restarted by the orchestrator at each wave with its lane document and its state
file. Lanes C and D have separable work lists; the orchestrator may run a second worker on either when heavy slots
allow, each claiming rows in the lane's state file.

## The waves

At most three lanes that start heavy jobs run at once (AGENTS.md). Lanes with no heavy jobs (T mostly, L) run
beside them.

| Wave | What is built | Lanes and their part | Gate that closes it |
| --- | --- | --- | --- |
| 0 · Foundations and proofs | The world package's skeleton, the shared Lantern library, the first engine items (the held hour first), the look locked, slice 0's two proof maps | E: W-1, then S-1, S-2, S-3, S-4, S-7, S-10, S-11, E-1, `dormant`, the star chart. W: package, ids, library, Hesper's way home, Cradle Lua on a test map. T: style lock, Rime Alloy and Glasshouse sets, the Rind's and Firstleaf's skies, plant atlas, fault tag. P: slice 0's pieces, tree skeletons, hedge wall, the first deck miniature. C: slice 0's stand-in rows, the first Gardeners. D: `kr_p0.blv`. O: `kr_p1.odm`. L: the script's inventory and first writers' round | G0: the thirteen proofs of `baseline/world/SLICE_0.md` each pass or take their written fallback; a fallback that changes the design goes to deciders; the baseline is updated |
| 1 · The way in | The Rind, D01 the Lock, D02 the Cold Stacks, the west third of Firstleaf, D04 the Glasshouse | D: the three indoor maps and the Rind. O: Firstleaf's west third. C, P, T: what those maps use. W: their data, Lua and the route scenario. L: their voiced lines, the Rind's and Firstleaf's sound. E: outdoor destructibles beside it | G1: from a finished save the route plays to the Pale Lady and home; review page; shown to the user |
| 2 · Spring | The rest of Firstleaf, D05 the Apiary, D06 Heartwood, D03 the Rimeworks | all | G2: two Almanacs; the Season Lock opens; seven Cradles, three type beds, seven halts; real outdoor destructibles on the deck |
| 3 · Autumn | Lastleaf, D08 the Granary, D09 the Sunken Terraces, D10 the Rot, D12 the Threshing Hall | all; E: water tied to a mover, turning movers, `onChargeEnd` | G3: the third Almanac; the diving dungeon; the Regard; the Sire and Old Share |
| 4 · Midsummer | D13 the Sun Rail, D14 Midsummer, the ending, the turned year | D, C, T, W, L, E | G4: Turn the Year and the first night; the chart's last state |
| 5 · Balance, and the optional two | Standard and MAW balance, solo and co-op passes, the last voice takes, then D07 the Aviary and D11 the Byre | W, C, D, L, E | G5: Kore within a tenth of Hesper per stage in Standard and MAW; a clean release check |

## Interfaces (who waits for what)

- **Ids and names** are lane W's (`baseline/systems/progression.md` section 11): maps 9301-9399, monsters
  12000-12999, items 13000-13999, objects 24000-24999, decorations 5001-5999, sounds 64000-65535, QBits
  121000-121999. Every file is `kr_*`.
- **A body** is promised by lane C as a model file name and a descriptor (`monsters.yml` `body.file`, `picture`);
  lanes O and D place rows, never models. Until a body exists its row wears a stand-in from the same lane.
- **A prop or structure** is promised by lane P as a decoration row name; lane T supplies every texture it does
  not paint itself; lanes O and D place by name.
- **A tile set** is promised by lane T as texture names per `baseline/world/dungeons.yml` `tiles`; lane D builds
  with placeholders of the same names until they land.
- **An engine item** is promised by lane E by its id (W-1, S-4, E-1...) with a test; a lane that needs one names it
  in its requests and uses the written fallback until it lands.
- **A line** is promised by lane L as a key in lane W's Directives data and a sound id; lane W plays unvoiced text
  until the clip exists.

## Document shapes

`PLAN.md`: the orchestrator's complete document (goal, read first, budgets, rules for every lane, lanes, waves and
gates, interfaces, how to start and restart a lane, deciders, reviews and what the user is shown, risks and
fallbacks, the state at the start).

`lanes/<lane>.md`: each lane's document, in this order:

1. **Mission**, in three sentences.
2. **Read first**, an ordered list of real paths.
3. **What you own**, and what you never touch.
4. **What you get from other lanes, and what they wait for from you.**
5. **Work, wave by wave** (0 to 5): each task with its source in the baseline, where its result goes, and how it
   is known to be done.
6. **How**: the repo's playbooks, tools and commands for this lane, and the Hesper lane files that did the same
   job, with what went wrong there.
7. **Checks before you say done.**
8. **Budget and logging.**
9. **Your state file** `lanes/<lane>_STATE.md`: State, Done (with links), In flight, Next, Requests.

Rules common to all lanes live in `PLAN.md`, not in the lane documents: heavy jobs through `tools/heavy.sh`, never
killing a process you did not start, no git commands, targeted edits in a shared tree, Kore staying out of other
worlds, open questions to the orchestrator (who asks deciders), judging visual work by a side-by-side picture.
