# Kore: the production plan (for the orchestrator)

Written 2026-12-04, after the user granted the budgets and asked for "the entire plan end to end that 8 subagent
lane workers can follow and one complete doc for the orchestrator which will drive it". This is that document. The
eight lane documents are in `lanes/`. Nothing of Kore is built when this plan starts.

Paths are relative to `level_generation/projects/web_world2/kore/` unless they start at the repository root
(`/home/pjasicek/github/OpenYAMM`).

## 1. The goal, and when it is done

Kore, the second Web of Worlds planet, playable end to end from a finished MM6, MM7 or MM8 save: the Web of Worlds,
the Rind (the arrival), two outdoor decks, fourteen dungeons, the ending and the turned year. It looks like the
concept paintings, pays like Hesper, works in co-op and under MAW, and is built in five waves after a wave of
foundations and proofs. It is done when gate G5 closes (section 8).

You, the orchestrator, do not build. You start and restart the eight lanes, keep them inside the rules and the
budgets, settle what they cannot (with deciders), judge each gate, and show the user the result of each wave.

## 2. Read first

0. An orchestrator taking over production that is already under way: `orchestrator/HANDOFF.md` first.
1. `AGENTS.md` and `CLAUDE.md` at the repository root. They bind you and every lane.
2. `BASELINE.md`: the index of the verified design and its numbers.
3. `DECISIONS.md`: rulings K-1 to K-37. Settled. The next ruling is K-38.
4. `baseline/systems/BUILD_ORDER.md` and `baseline/world/SLICE_0.md`: the order and the proofs.
5. `lanes/<lane>.md` for the eight lanes, with their companion files (section 6).
6. `views/README.md`: the intended views (K-34), 89 paintings of every deck and dungeon drawn from the baseline,
   each from a camera the game can stand at. They are what every map is built to and judged against.
7. Hesper, the precedent: `devdocs/hesper/README.md`, `HANDOFF.md`, and
   `level_generation/projects/hesper_hive/MAP1_PLAN.md` and `MAP2_PLAN.md` (how a plan like this one ran, and what
   went wrong).
8. The published page, to see what the user has seen: https://claude.ai/artifact/FnyHKCkBfnbZ8TCvJgmK9Z
   (built by `build_page.py` from `kore_data.py` and the baseline).

## 3. What the user has said (keep these in front of every judgment)

- The world: "not kreegan 'dark' world"; "the atmosphere, the settings, the tile sets, the dungeons, the difficulty
  (similar to hesper, after finishing the main story), the weather, the skies"; no friendly faction.
- People will play it: "in the end, it will be played be real people. if there will be this 'fruit-growing'
  mechanic, player needs to understand and there needs to be a UI for this making stuff ultra simple."
- Rooms: "dungeons - i would like like some more 'spacious' rooms compared to hesper (some of the dungeons there
  felt a bit cramped)".
- Breaking, water, surprises: "destructible geometry, both outdoor, and indoor"; "swimmable water ... even in
  dungeons"; "the 'surprise' encounters - e.g. check verhoffin ruins - like you go and suddenly wall explodes and
  skeletons from them go after you, or they fall through a ceiling. I liked that."
- The Lantern: "I want lantern written in, her 'humor' there ... like 'on event' and occasionally on some
  'surprises'". Her voice was set on Hesper: ironic, dry, a companion, never cringe.
- Open questions go to deciders and must converge; they do not go back to the user. What does go to the user:
  money beyond the caps, whether Kore ships in a release, and the result of each gate.

## 4. Budgets (K-31) and the ledger

| | Cap | Split |
| --- | --- | --- |
| Meshy | 5,000 credits | Lane C 2,300 · lane P 1,900 · your reserve 800 |
| ElevenLabs | 90,000 credits | Lane L: voice 45,000 · music 24,000 · sound effects 5,000 · ambience 4,000 · your reserve 12,000 |
| Codex image generation | no limit | Through `level_generation/creatures/claude_shared/codex_slot.sh` (sixteen shared slots) |

`SPENDING.md` is the one ledger: a row for every Meshy job and every ElevenLabs call (date, lane, what, credits,
the lane's running total, the grand total). A lane appends its row before it starts the job, holding
`output/kore/locks/spending.lock` (`flock`) for the write. A lane at four fifths of its split tells you before the
next job; you move reserve or stop it. The plans so far use about 1,300 of lane C's split, 945 of lane P's and
33,300 of the voice split, so there is room; do not let that become licence for retries without a reason. Meshy has
two accounts: jobs go through `tools/creature_meshy.py` only.

Hesper's three reworded or new clips (the Web's greeting, the two way-home lines) are booked here, under lane L.

## 5. Rules for every lane

Put these in front of every worker (the start prompt in section 9 does it by pointing here).

1. **The repository's rules** in `AGENTS.md` and `CLAUDE.md` hold in full: new code only, the coding style, shared
   gameplay systems, worlds as packages, the creature, texture and model playbooks, `tr()` for player-visible text
   in C++.
2. **No git commands**, not even read-only ones. Other sessions share this checkout: targeted edits only, never
   restore or rewrite a whole file you did not make.
3. **Heavy jobs** go through `orchestrator/heavy_slot.sh <cap GB> <command>`, which holds one of Kore's three
   heavy slots (`output/kore/locks/heavy_slot_<n>.lock`) for the job's life and runs it through `tools/heavy.sh`
   inside the slot: a C++ build 24 (with `-j16`), a Blender bake 16, an `oymap` map build 8, a lighting bake 12, a
   game run 6. A lane runs at most two heavy jobs of its own at once and never holds a slot while it waits on
   something else. Never run a C++ build beside a large map conversion.
4. **Stopping processes**: never kill a parent or grandparent, never a PID you have not just checked with
   `ps -o pid,ppid,cmd -p <pid>`; only your own worker PIDs, preferably the one you saved at launch, or `timeout`.
5. **Game runs** as `devdocs/agents/GAME_RUNS.md` says: `./tools/run_game.sh --isolated <unique name>`, minimized,
   waiting on your own PID. Never put `--set` before `--headless-run-scenario`. Frame-rate measurements need a
   quiet machine: ask the orchestrator for the slot.
6. **Binaries**: every lane runs the game, `oymap` and `openyamm_model_texture_cook` that lane E publishes in
   `output/kore/bin/`, never `build/`. Lane E builds in `build-kore/` and `openyamm-studio/build-kore/` and takes
   `output/kore/locks/build.lock` to build. One exception: `tools/install_model.py` cooks with the repository's
   shared cooker in `build/`, as every world's installs do; lane E adds a `--cooker` pass-through in wave 0, and
   until it lands the default is allowed.
7. **Code before data**: an engine or Studio item lands, with its test, and its binary is published before any
   file in Kore's package uses its key. Until then the lane that needs it uses the written fallback.
8. **Kore stays out of other worlds.** A change to shared code or data is opt-in by world or by data, costs
   nothing when Kore is not mounted, and is proven not to change MM6 to MM9, Xeen or Hesper (lane E's "before"
   binary and the stock scenarios). The one planned change to Hesper is K-22 (the way home and the shared Lantern
   library), with its three reworded lines.
9. **Kore is not in the default mounted worlds and not in a release** until the user says so. Today every world
   folder in `assets_dev/worlds/` is mounted, so until lane E's mount switch lands (wave 0, its first item after
   the held hour) Kore's package is built into the private root `output/kore/root/` (hard links of `assets_dev`
   plus Kore, as Hesper's first root was) and every lane runs the game with `--asset-root output/kore/root`. Once the
   switch lands and keeps Kore unmounted by default, the package moves to `assets_dev/worlds/kore` and lanes run
   with Kore mounted explicitly. (Section 10, item 3.)
10. **Where things go**: sources and generators under `level_generation/projects/web_world2/kore/`; model sources
    under `assets_source/worlds/kore/`; the package under `assets_dev/worlds/kore/` (in `output/kore/root/` until
    the mount switch, rule 9), written only by lane W's `build.py` and by `tools/install_model.py --world kore`
    (with `--root output/kore/root` until the switch). Never hand-edit an installed file. Never edit a file
    in `assets_dev` in place (its files are hard-linked to mirrors): write a temporary file and rename. The same
    holds for `output/kore/root/` and any scratch copy made of it with hard links: a tool that writes in place
    through a hard link changes every copy (lane T's scratch root changed lane W's root on 2026-12-05). Point
    tools that write at a private output folder, never at a linked root. Since 2026-12-05 evening every folder of
    `output/kore/root/` is a real folder and every file outside `worlds/kore` a hard link of its `assets_dev` file
    (PhysFS lists only real folders): the root follows `assets_dev` only when `build.py` runs, and writing in place
    into the root's `engine/` or another world's folder changes `assets_dev` itself.
11. **Maps**: a map and its lighting bake are installed together, by `python3 build.py --maps <key>` run by the map
    lane holding that map's lock (`output/kore/locks/<stem>.lock`). `build.py --maps` runs the map project's own
    steps (generate, `oymap`, bake, write `built.json`), which lanes O and D provide in `maps/<key>/`, and then
    installs the results; lane W writes that call. After an install the lane loads the map once
    in a window before it reports. Regeneration of maps freezes while a shared kit or the indoor generator changes.
12. **Architecture is built geometry.** Structures, landmarks and dungeon shells are modelled or generated
    geometry with tile-set textures. Meshy makes props, creatures and dressing only.
13. **Judge visual work by the picture** (K-34): every visual deliverable ends with a side-by-side sheet, the
    target painting left and the game right, from the same camera. A map's targets are its intended views
    (`views/README.md`): its tour carries the shots of `views/tours/<map>.tour.yml` unchanged from the first build,
    and every round of work on the map ends with the sheet of all of them (the map lane's `sheet.py` with lane T's
    `look_metrics.py`: the painting, the capture cropped to its middle 1350 by 900, the look numbers under each). Where an intended view and an older
    concept painting disagree, the view wins. Review shots for the user have the HUD off.
14. **Stand-ins are named.** Whatever a lane uses while it waits for another lane (a stand-in body, a placeholder
    texture, a fallback for an engine item) is listed in its state file, and you list all of them at every gate.
15. **Lights**: a few props carry a decoration light; everything else glows by emission.
16. **An event that speaks shows no map status text** in the same moment: the Lantern's line is the text.
17. **The baseline is the design.** A lane that must change it asks the file's owner (section 7) in its Requests;
    it does not edit another lane's source. A change to a K ruling goes to you, and you ask deciders.
18. **Spending** is logged before the job (section 4). Paid batches that would use most of what a lane has left
    wait for your word.
19. **Player-visible text** stays English in data and generated scripts; the Lantern's lines are exactly the words
    spoken.
20. **State file**: each lane keeps `lanes/<lane>_STATE.md` (State, Done with links, In flight, Next, Requests,
    Stand-ins) and updates it at every step, so a new worker can take over from it alone.

## 6. The lanes

| Lane | Document | Companion | Owns | Heavy |
| --- | --- | --- | --- | --- |
| E Engine and Map Studio | `lanes/E.md` | `lanes/E_ITEMS.md` (every item: files, contract, test, fallback, proof) | All C++ and Studio work, the published binaries | C++ builds |
| W World data and scripts | `lanes/W.md` | `lanes/W_INVENTORY.md` (layout, generator parts, ids, Lua calls, scenarios) | The package's data and Lua, the shared Lantern library, ids and names, scenarios and route tests | game runs |
| T Look | `lanes/T.md` | `lanes/T_INVENTORY.md` | Tile sets, terrain, plants, skies and weather looks, pictures, icons, calibration targets | few |
| P Models | `lanes/P.md` | `lanes/P_INVENTORY.md` (every model: route, size, wave, credits) | Props, vegetation, structures, deck miniatures, ground items | Blender, a private test field |
| C Creatures | `lanes/C.md` | `lanes/C_WORKLIST.md` (C-01 to C-46) | Every body, rig, clip, install and binding | Blender |
| O Outdoor maps | `lanes/O.md` | `lanes/O_INVENTORY.md` | `kr_p1.odm`, `kr_firstleaf.odm`, `kr_lastleaf.odm` | oymap, bakes, runs |
| D Indoor maps | `lanes/D.md` | `lanes/D_WORKLIST.md` | `kr_p0.blv`, `kr_rind.blv`, `kr_d01.blv` to `kr_d14.blv` | oymap, bakes, runs |
| L The Lantern and audio | `lanes/L.md` | `lanes/L_lantern_triggers.md` (every trigger, the talk rules, 217 clips, sample lines) | Her script, the ship's voice, recording, music, ambience, sounds | none |

One worker per lane at a time. Lanes C and D have separable work lists: you may run a second worker on either when
a heavy slot is free; it counts as a heavy lane, and each worker claims rows in the lane's state file before it
starts them.

**At most three lanes that start heavy jobs run at once** (AGENTS.md; on 2026-11-22 overlapping heavy jobs locked
the machine). Lanes T and L run beside them. A sensible set per wave is in section 8.

## 7. Layout, ownership and hand-offs

Lane W's proposed layout (`lanes/W_INVENTORY.md` section A) is confirmed:

| Path | What | Owner |
| --- | --- | --- |
| `build.py`, `world/` (`world.yml`, `source/*.yml`, `tools/build_world.py`, `events/common/kore_*.lua`, `behaviors/`), `tests/` | The package's generator, sources, Lua and tests | W (`tests/engine/` is E's) |
| `../shared/` (`planet_build.py`, `web_guide.lua`) | What Hesper and Kore share | W |
| `world/NAMES.md`, `world/handoff/<stem>.yml` | Generated: every id and name the other lanes use | W's build |
| `maps/<key>/` | One Map Studio project per map; `maps/indoor/` is lane D's shared generator | O and D |
| `maps/<key>/built.json` | The hand-back after each install: what the map really contains (doors, events, groups, cells, counts) | O and D, one schema (lane O's, in `lanes/O_INVENTORY.md`); lane D may keep its own `ids.lock.yml` beside it |
| `maps/<key>/landmarks_p.py` | Lane P's hook that swaps a map's stand-in shells for its structures | P writes, O and D call |
| `art/` | Lane T's work and deliveries; `world/source/deliveries.yml` lists what `build.py` copies and where | T |
| `lanes/L/` | Lane L's script (`script.yml`), jobs and picks; `build.py` reads `script.yml` for every spoken line | L |
| `baseline/combat/`, `baseline/systems/` | The design's data; from now lane W is their one writer | W |
| `baseline/world/outdoor.yml` and the decks' entries in `breakables.yml` and `environment.yml` | | O |
| `baseline/world/dungeons.yml` and the indoor entries of `breakables.yml` and `environment.yml` | | D |
| `output/kore/<lane>/` | Each lane's logs, stages and captures; `output/kore/review/<lane>/` its review sheets | each lane |
| `output/kore/bin/`, `output/kore/locks/` | Published binaries; the build, package, spending and per-map locks | E; everyone |
| `views/` (`decks.yml`, `dungeons_a.yml`, `dungeons_b.yml`, `make_views.py`, `plans/`, `tours/`, `raw/`, `README.md`) | The intended views: the lists, each map's plan with its cameras, the tour shots, the paintings, the index | you. A lane that needs a view moved or repainted (the room changed for a reason the baseline accepts) asks you; you edit the list, rerun `make_views.py` and the batch, and log it in `STATUS.md`. Never move a camera to make a capture match |
| `SPENDING.md`, `STATUS.md`, `DECISIONS.md`, `PLAN.md` | The ledger, the state of the whole, the rulings, this plan | you |

Who waits for what is in `PLAN_FRAME.md` "Interfaces". In one line each: ids and names come from W; a body is a
file name and a descriptor from C; a prop or structure is a decoration name from P; a tile set is texture names
from T; an engine item is an id with a test from E; a line is a key and a sound id from L; a map's truth is its
`built.json`. Monster groups are numbered by the map lane inside the block lane W assigns to each map.

## 8. The waves and their gates

Each wave lists what every lane does (the lane documents give the tasks), which lanes hold the three heavy slots,
and the gate. A gate is yours to judge. At each gate: read every state file, list every stand-in, run or read the
wave's route scenario, look at the side-by-side sheets of every intended view of the wave's maps yourself, rebuild and republish the page with a section for
the wave, and tell the user what was built, what fell back, and what was spent.

### Wave 0 · Foundations and proofs

- **E** (heavy): the held hour (W-1) first. Then S-1, S-2, S-3, S-4, S-5, S-10, S-11, S-13, E-1, the `dormant` key
  (W-10) for indoor maps and, new, for outdoor sketch actors with `patrol` and a height over the ground (section
  10, item 6), W-12 (a walker placed in the air), and the two-planet star chart (M-2). Publishes binaries after
  each.
- **W** (runs): the package skeleton and `build.py`, ids and `NAMES.md`, the shared Lantern library with Hesper's
  way home (K-22) and one re-run of Hesper's route, `Kore.partyNear`, `Kore.react`, the Cradle Lua on its test map
  `w0`, Fleet Foot's pictures (S-7, which is data).
- **T**: the style lock and its targets; Rime Alloy and Glasshouse sets; the Rind's and Firstleaf's skies; the
  plant atlas; the fault tag; first versions of all 47 icons.
- **P** (heavy): slice 0's pieces, the tree skeletons and the hedge wall, the first deck miniature, the Cradle.
- **C**: slice 0's stand-in rows and bindings (`kr_standins`, lane C writes them), the first Gardeners.
- **D** (heavy): `kr_p0.blv`.
- **O** (heavy, after P's pieces): `kr_p1.odm`, built on the decks' 180 grid (K-33), so that proof P14 settles the
  size before any deck is generated.
- **L**: the trigger inventory frozen, the writers' brief, round one of the script; voice tests against Hesper's.

Heavy slots: E, D, then O; P and C take a slot when one is free.

**Gate G0**: each of the fourteen proofs of `baseline/world/SLICE_0.md` passes or takes its written fallback. The
ceiling drop is played in turn-based mode too (K-24). The vegetation patches give a measured frame rate against the
budget. A fallback that changes the design (rooms, tree counts, a look-down view) goes to deciders and the baseline
is updated by its owner before wave 1. The user is shown the proofs.

### Wave 1 · The way in

The Rind, D01 the Lock, D02 the Cold Stacks, the west third of Firstleaf (lane O's reading stands: four zones, with
the whole deck's land and walls built now), D04 the Glasshouse.

- **D** (heavy; a second worker is useful here): the Rind, D01, D02, D04.
- **O** (heavy): Firstleaf's land, walls and west third.
- **E** (heavy): the outdoor-destructibles lane (W-9 with trigger volumes and the bake, K-15); S-8, E-5.
- **C**, **P**, **T**: what those maps use, in their work lists' wave 1.
- **W**: rows, Directives and Lua for the wave; the route scenario from a finished save.
- **L**: the script's rounds two and three; wave 1's clips; the Rind's and Firstleaf's ambience and music.

**Gate G1**: from a finished MM6 save the route plays: Web of Worlds, Kore, break the first ice shelf, look down,
the Lock's ceiling drop, read the manifest, plant a seed, eat a fruit, kill the Pale Lady, go home by the gate. The
Lantern speaks in her voice. You check the user's four tastes yourself: rooms that feel spacious, an ambush that
surprises, a Cradle understood in one click, a line that is dry and not cringe. Review page; shown to the user;
you ask whether Kore may now be mounted by default and whether it may ship.

### Wave 2 · Spring

The rest of Firstleaf, D05 the Apiary, D06 Heartwood, D03 the Rimeworks. Lane E builds water tied to a mover
(W-7), turning movers (W-6) and `onChargeEnd` (E-3) now, ahead of wave 3.

**Gate G2**: two Almanacs taken and the Season Lock opens; seven Cradles, three type beds and seven halts work;
the deck's structures are real outdoor destructibles and no row stands in for one (K-15).

### Wave 3 · Autumn

Lastleaf, D08 the Granary, D09 the Sunken Terraces, D10 the Rot, D12 the Threshing Hall.

**Gate G3**: the third Almanac; the diving dungeon with its rising water; the Regard; the Sire and Old Share.

### Wave 4 · Midsummer

D13 the Sun Rail, D14 Midsummer, the ending, the turned year. Lane O is in this wave: the decks' after-ending
skies, weather and state are its check. Lane P ends the wave with the props and the two relic models that D07
and D11 will need.

**Gate G4**: Turn the Year plays; the first night falls; the star chart shows its last state; both decks load in
their after-ending state from a save.

### Wave 5 · Balance, and the optional two

- **W** with **C**: Standard and MAW balance against finished MM6, MM7 and MM8 parties; MAW's stage 4 corrected by a
  Directive factor in Kore's MAW balance file (K-29); solo and co-op passes.
- **D**, **C**, **P**, **T**: D07 the Aviary and D11 the Byre, still cuttable (K-5). Lane T makes the paper-doll
  files for the worn Livery and the four relics (section 10, item 9).
- **L**: the last takes; nothing unvoiced.
- **E**: whatever the passes find.

**Gate G5**: per stage, Kore within a tenth of Hesper in Standard and in MAW; a full playthrough from each
campaign's end save; `tools/lighting/stale_bakes.py` clean; no stand-in left; the release checks of
`packaging/RELEASE.md` if the user has said Kore ships.

## 9. Running a lane

**Start prompt** (the same for every lane and every restart; fill in the three blanks):

> You are the worker for lane `<letter>` of Kore's production in the OpenYAMM repository
> (/home/pjasicek/github/OpenYAMM). Read `level_generation/projects/web_world2/kore/PLAN.md` section 5 (the rules,
> all of which bind you) and section 7 (where things go), then your lane document
> `level_generation/projects/web_world2/kore/lanes/<letter>.md` and its companion, then your state file
> `lanes/<letter>_STATE.md` if it exists. This stint: wave `<n>`, `<the tasks or rows you are to do>`. Update your
> state file at every step. When you stop, reply with what is done (with paths), what is in flight, your requests
> to other lanes or to the orchestrator, your stand-ins, and what you spent.

- A lane stops at the end of its tasks, at a request it cannot work round, or at a paid batch that needs your word.
  Read its reply and its state file, answer or route each request, and restart it.
- Requests between lanes go through you: put them in the next start prompt of the lane that must act. Lanes do
  not message each other.
- Other sessions use this checkout (Map Studio for Xeen, the co-op lane, MM9). Before a change to
  `openyamm-studio/` sources or to shared engine code lands, tell the sessions that build from them
  (`ListAgents`, `SendMessage`). The co-op items M-1 (a guest answers a choice box, CO-113), CO-111 (the per-party
  test) and CO-222 (a guest hears no voice line) are the co-op lane's; if nobody holds that lane when wave 2
  starts, lane E takes them. None of them gates a slice.
- Keep `STATUS.md` current: the wave, each lane's state in one line, every stand-in, the open requests, the
  spending totals.

## 10. Settled between the lanes

The writers of the eight lane documents each listed what the plan must settle. These are the answers. Where a lane
document still says otherwise, this section is right.

1. **One install path.** The package is `assets_dev/worlds/kore`, as Hesper's has been since its H-104, once the
   mount switch keeps it out of other sessions' games (rule 9); before that, `output/kore/root/`. Models go
   in by `tools/install_model.py --world kore`; everything else by `build.py`. A lane may stage under
   `output/kore/<lane>/` to check, but what the game loads is installed by those two tools only, under the locks
   of section 7. Map and bake together (rule 11).
2. **The hand-back** of every map is `built.json` (section 7).
3. **Shipping.** Kore is not added to the default mounted worlds and is left out of release packages until the
   user says so at G1 or later. Every world folder mounts today, so lane E adds the switch in wave 0 and lane W
   builds into the private root until it lands (rule 9). Lane W also finds how packaging chooses worlds and keeps
   Kore out of release packages.
4. **Projectile, strike and burst effects** (the five missiles, four strikes, two bursts of the combat baseline)
   are lane W's: recipes and bindings are data. Lane P supplies any model one needs, lane L its sound, lane C the
   sockets and release times. Lane E builds E-5 (a world's own effect bindings) in wave 1; until then lane W's
   build shares the engine file's tail with Hesper's through one writer in `../shared/`.
5. **Boss and actor scripts are lane W's** (`world/behaviors/`); **map events are the map lane's**. `Kore.react`
   takes a trigger key, not a kind, so a starred ambush has its own line.
6. **Outdoor sketch actors** get `dormant`, `patrol` and a height over the ground from lane E in wave 0 (the hung
   rows and the decks' ambushes need them). A reaction is dropped when the voice queue is busy: lane E adds that
   to the voice queue in wave 0 if it is not there.
7. **`partyNear` indoors too.** Indoor hazards and triggers also ask through `Kore.partyNear`, so K-30's fix
   reaches them.
8. **Timers**: the engine's shortest map timer is one second. The combat baseline's half-second deck clock becomes
   one second (lane W corrects `placement.yml`).
9. **Paper-doll files** for the worn Livery and four relics are lane T's, in wave 5.
10. **Tile sets**: lane T publishes the `kr_*` texture names and the tile modules of each set in wave 0, before
    lane D's first dungeon, and copies its masters into `assets_source`. Lane W's build installs the terrain
    library and texture-frame rows from lane T's delivery list.
11. **The broken sky panel** above the Fall cannot be in the tiling seam layer. Lane P builds it as a structure
    with the snow column (it is seen from below), and proof P11 includes it seen from the Fall; if it cannot read,
    the Fall keeps its column and frost circle without it.
12. **Ground layers and plants**: a deck blends eight ground layers and plant rules follow two land sets a map.
    Lane O chooses the eight from lane T's materials. If slice 0 shows two land sets cannot carry four plant kinds
    a deck, that is a decider's question with lane E's estimate for more.
13. **Trees**: the engine's broadleaf trees are 5,000 to 8,000 triangles, over the baseline's 3,000. Lane P
    reduces them or builds Kore's own skeletons to the budget; slice 0 measures the result.
14. **Lane P runs a private test field** (a small outdoor map of its own, with game runs) for the build, capture
    and paint-over loop on structures, as Hesper's landmark lane did.
15. **Held hour indoors**: every open-sky indoor map names its held hour in lane W's `maps.yml`: the Rind has no
    sun; the Glasshouse and the Aviary take Firstleaf's morning, Heartwood's crown `kr_first_crown` (the lamp at 4
    degrees); the Sun Rail takes its own. The Lock (D01) and the Rimeworks (D03) share the Rind's sunless sky; the
    Threshing Hall (D12) takes `kr_last_cab` (Lastleaf's afternoon, the lamp turned to its windows); the Sun Rail
    (D13) holds noon with its sun fixed at the lamp (`kr_sun_rail`, 15 degrees ahead); Midsummer (D14) looks onto
    black space and has no sun (`kr_midsummer`). `kr_p0.blv` is map 9305 and `kr_p1.odm` 9306, proof maps that are
    never shipped.
16. **Copies of other worlds' bodies** are made by a script that can be run again, because the MM6 to MM8 bodies
    are being reworked (`level_generation/creatures/rework_20261202/`). Lane C's copy step names its source
    version.
17. **Small corrections to the baseline**, each in wave 0 by the owner of the file it is in (section 7), with
    lane L writing any line's new words: rows 12471 and 12472 get their own
    `body` (`kr_cull_wyrm.glb`); the row count is what `ROWS.md` says (174); ambush R-2's space is a floor-level
    dome, not a pit, and "R-3" is removed or written; `maw_balance.yml` gains `implants.evolve_factor`; the
    `no_flight` line names nothing the party has not yet seen (neither "ship" nor "deck" before Look Down); the
    Sun Rail door's refusal gets a key; the Great Cull's size factor is applied once, not twice, to rows 12471 and
    12472.
18. **Shields without Hesper**: only one world may declare shield rules today and grade names are global. Lane E
    lets a second world declare its own rules in wave 0, merged by grade name, so Kore's shields work with or
    without Hesper mounted; a decider if that is more than small.
19. **Sound ids**: lane L's blocks inside 64000-65535 are agreed with lane W before the first clip (217 clips need
    a block larger than the 220 lane W first gave; beds need their own).
20. **Who tests audio in the game**: lane L runs no game. Lane W runs the voice scenario and the audio-trace
    checks for it at each gate.
21. **Land-shade states**: at most four breakable structures may overlap in the outdoor bake's shade groups;
    Lastleaf's six crust plates are spaced so that no more than four do.

## 11. Deciders

For a question a lane cannot settle and the baseline does not answer: one decider for a clear call; three or five,
each with its own lens (the player, production, the series, systems, the engine), for a vague one. They read only.
They rule alone first, then see each other's answers and vote again until one answer holds (the second set of
2026-12-04 in `decisions/` is the model: `QUESTIONS_2.md`, `CONVERGE_2.md`). Record the ruling in `DECISIONS.md`
with the vote; have the owners conform the baseline. Never give deciders a shared scratch file. Nothing a decider
has settled waits on the user.

## 12. What you show the user, and when

- At every gate: the page republished with the wave's section (captures beside their paintings, the route's
  result, the stand-ins, the spending), and a short message: what was built, what fell back and why, what was
  spent, what is next.
- At G0: the ship's second voice. No agent can choose a voice by listening, so lane L makes three short samples
  of the ship's lines in different voices (and one of the Lantern's Kore lines in Hesper's voice, to confirm it
  carries over) and the user picks.
- At G1: the two questions that are theirs (mount Kore by default; ship it).
- Any time: a lane about to pass its split; a ruling that changes something they asked for by name.
- Not: questions deciders can settle.

## 13. Risks and their fallbacks

| Risk | Seen where | Fallback |
| --- | --- | --- |
| The look down does not read through glass | G0 | A painting behind the glass; the views that matter most (the Skylight, the Lock's window) keep the miniature if any does |
| The ceiling drop does not combine | G0 | K-19: the hidden group moved under the breaking slab; then a proven kind for that room |
| Frame rate with trees and grass | G0, G1 | Fewer trees inside the budget, shorter view distance, plant density; never smaller rooms or decks |
| A 180-cell deck does not build, bake or load (K-33; no 180 map existed) | G0 (P14) | Deciders: the decks back at 160 by the inverse scale (`baseline/world/CHANGES.md`, revision 3, lists what moved) |
| Outdoor destructibles slip | wave 1 | Rows stand in through slice 1 only; G2 does not close without them (K-15) |
| A body is late | every wave | The row's named stand-in; the gate lists it |
| The Lantern reads as cringe, or talks too much | G1 | Another writers' round; the talk rules' limits lowered; her voice is the user's own brief |
| Rooms feel cramped after all | G1 | The minimums are floors, not targets: lane D enlarges; never below `dungeons.yml` `rules` |
| MAW's last stage | wave 5 | The Directive factor in Kore's MAW balance file (K-29) |
| A second planet strains shared systems (shields, effect bindings, the chart) | wave 0 | Section 10, items 4 and 18; deciders if more than small |
| Machine memory | always | Rule 3; three heavy lanes; no build beside a conversion |

## 14. The first hour

1. Read section 2's list. Create nothing new: `SPENDING.md` and `STATUS.md` exist, empty.
2. Start lane E on W-1 then the mount switch, and lane W on the package skeleton in the private root
   `output/kore/root/` (rule 9; code before data: E first by a few minutes).
3. Start lanes T and L (no heavy jobs).
4. Start lane C on slice 0's stand-in rows, lane P on slice 0's pieces, lane D on `kr_p0.blv`; hold lane O until
   lane P's first pieces and lane E's first binary exist.
5. Have the owners make the small corrections of section 10, item 17, in their first stint.
6. Keep three heavy lanes at most; fill `STATUS.md`; go to G0.
