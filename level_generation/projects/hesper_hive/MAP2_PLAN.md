# Hesper map 2, Vharakesh, and the finale: production plan

Started 2026-11-25 by the orchestrator (Claude session openyamm-84) on the user's order: "implement the second (final)
slice end to end. for all the stuff, use deciders, up to 3 per decision if really vague, they need to converge to
common solution."

Goal: map 2 (Vharakesh: the Brimstone Shelf and the Crown) and its seven dungeons D08-D14 playable end to end, joined
to Kreegfall through the Brimstone Gap, ending with the Hive Queen and the planet cleansed, at the look of the design.

## Read first

1. The design: `concept/map2/` (`design.py` data, `layout.json`, `art/` with 42 paintings, `plans/`; page
   https://claude.ai/artifact/FtCS1h9jfaDrQuzk4LT6Yp). Dungeon plans `maps/d08..d14/PLAN.md`, creatures
   `maps/MAP2_CREATURES.md`.
2. Decisions: `DECISIONS.md`, all rows; map 2: H-68 to H-77 and later rows.
3. Map 1 as built, which map 2 follows in method and quality: `MAP1_PLAN.md` (its rules apply here unchanged) and the
   lane files `lanes/K*.md` (K9 outdoor build, K8 GLB landmarks and the paint-over loop, KD/KD2 dungeons and the kit
   `maps/kit.py`, K7a/K7b creatures, KC colours with `tools/kc_apply.py`, K10 Lua, KI implants, KS death rates).
4. `CALIBRATION.md` and `tools/look_metrics.py`; judge every view by eye against its painting first.

## Rules (in addition to MAP1_PLAN.md's, which all apply)

- **Stopping processes** (AGENTS.md): never kill a process's parent or grandparent, and never kill a PID you have not
  just checked with `ps -o pid,ppid,cmd -p <pid>`. Kill only your own worker PIDs, preferably the exact PID saved at
  launch, or use `timeout`.
- **Decisions.** Design calls never go to the user. Write the question in your lane file and send it to the
  orchestrator (SendMessage to "main" if you can, else in your reply); take the option cheapest to undo meanwhile.
  The orchestrator asks one decider for a clear call, up to three independent deciders for a vague one, and makes
  them converge on one ruling (DECISIONS.md, "deciders (n), converged").
- **Tiling and seams (the user, 2026-11-25: "REALLY take care and check the tiling").** Every wall, floor, ceiling,
  BModel and GLB face must tile cleanly. A run of N repeats of a texture plus one special piece (a door, an emblem, a
  vent, a lamp, a grate, a trim) must look seamless:
  - wall lengths and heights are whole multiples of the texture's world size (or the texture is scaled to fit a whole
    number of repeats); no partial or stretched tiles at ends, corners or around openings;
  - special pieces sit on the tile grid: their edges fall on texel/tile boundaries of the neighbouring texture, the
    surrounding courses, plates, panel lines and rivets continue through the jambs and over the lintel (slice 1's door
    fits, devdocs/hesper/HANDOFF.md "Doors, wall fittings and terrain"), and the piece shows whole, never cropped;
  - joins between different textures meet on a structural line (a girder, a band, a frame), never mid-pattern;
  - texture phase is continuous across adjoining faces (wall, jamb, sill, vault), as in slice 1's 138-join check;
  - checked: `tests/texture_joins.py` (or an extension of it) over every map you build, plus a close-up capture of every
    door, special panel and texture join in each room or landmark, judged by eye. A visible seam, half tile or stretched
    special piece is a fail, whatever the metrics say.
- **Never break the shared root** (twice on 2026-11-25: V-AU's world.yml, KI's implants.txt). Never install data into
  `output/hesper_hive/root` that the current `build-hesper/game/openyamm` cannot read. Since H-104 the root is
  assets_dev, which every session's game mounts: the rule now covers `build/` and the other sessions' binaries too. A new table column, key or format
  goes: engine change built into build-hesper first, then a headless load on a private hard-linked root (as
  `output/hesper_hive/V-AU/proot`), then the install, then one headless Kreegfall load on the shared root.
- **Windowed load after every model install** (2026-11-26: six weapon GLBs with colour ramps but no region mask made every windowed Vharakesh load exit at warmup for 8 minutes; headless runs skip model loading and never saw it). After installing any GLB or actors.yml change into the shared root, run one windowed (minimized, `--isolated`) load of a map that places the model and check game.log for "load failed".
- **Two slots per lane** (2026-11-25: one lane queued 9 Blender jobs and held all five slots while 40 jobs waited).
  A lane and its forks together have at most two heavy jobs running or queued at once; submit the next only when
  one ends (V-L's `maps/vharakesh/landmarks/tools/vl_heavy.sh` is the pattern: a lane-wide two-lock gate in front of
  `tools/slot.sh`). Batch small Blender steps into one Blender run instead of one job per model.
- **Creature colours** follow H-77: install every creature through `tools/kc_apply.py` (export, then kc_apply, then
  install); a plain install turns tiers red.
- **Death clips** follow KS: set `death_rate` so deaths land in the MM range (median about 1.3 s).
- **Levels** follow H-72: Shelf packs 100-110 at the Gap, Crown 90-125, bosses 125-145, the Hive Queen 160; map-1
  families used on map 2 get new map-2 tiers (new rows), map 1's rows unchanged.
- **Arrival** is kind (map 1's lesson): at most two monsters within reach of any arrival point for the first minute.
- **Five Hesper heavy slots** (`tools/slot.sh`), `heavy.sh` behind them.
- **Spending:** Meshy about 3,840 of 5,000 credits left; ElevenLabs about 25,900 of 50,000 (after V-AU); log every job in
  SPENDING.md. Codex image generation free.
- **Hesper ships** (H-104, 2026-11-27, reversing H-67's "stays out of shipped releases"): the world package is
  `assets_dev/worlds/hesper`, written by `build.py` from this project (the source of truth stays here); Hesper's
  engine rows (icon policy line, terrain library rows, texture frame rows, MAW's `rulesets/maw/worlds/hesper/`) are
  written by `build.py` too. `output/hesper_hive/root` only links assets_dev now, so every lane command that names it
  keeps working; installs into it land in assets_dev. Lane HR (`lanes/HR.md`) has the cooks and the release checks.
  No commits by lanes: the user commits.

## Lanes

| Lane | Scope | Wave |
| --- | --- | --- |
| V-W world | Map rows (map 2 and D08-D14), monster rows and level curves to 160 (Hesper data only), map-2 tiers of map-1 families, Directives, Web beacons 3 and 4, wells F1-F6 and casks Lua, the Crown Shield passes and "Break the Crown", Hornholt's muster and raze, sky stages (H-70) and the planet-cleansed state on both maps, the Gap opening from Kreegfall, the Lantern's Grandmaster grant, the finale's game-state side | 1 |
| V-T art | Terrain materials (sulphur crust, glassy cliff, buried hull plates), face textures (Ancient overgrown variants, hh_bonegilt, hh_portal, Hornholt's), sky presets (storm with the eclipsed sun over the Crown, eclipse, cleansed) and the lightning storm weather, loading screens | 1 |
| V-C1 new creatures | The Hive Queen with her egg sacs; the Hellwyrm whelps and the Cinder Matriarch (MM9 Dragon King rig) | 1 |
| V-C2 reworked creatures | Lancers, Harrowers, Nobles and the named Nobles (Ssekh, Mraal, Xith, the Gatekeeper, the Hierarch, the Conductor, the Forgemaster, Huntmaster Vreth), the Bulwark, siege turrets, great cannons, lightning turrets, capacitor columns, conduits; the H-73 silhouette sheet | 1 |
| V-D1 dungeons | D08 Hellforge, D09 Hellwyrm Roost, D10 Storm Spire, D11 Demon Gate | 1 |
| V-D2 dungeons | D12 Forsaken Palace, D13 Hive-Ship (L), D14 Brood Throne (L) and the finale inside it | 1 |
| V-O outdoor | Vharakesh on the 160 grid from `concept/map2/layout.json`: terrain, edges, the Gap link, shells for landmarks, encounters, hazards (lightning, geysers, turrets, cannons, gate surges), Hornholt, sky stages, minimap, bake, route | 2 |
| V-L landmarks | GLB BModels by the paint-over loop: Gap mouth, Shelf camp, Ruins of the Eaten and the Archive spire, Hellforge, Roost mouth, Storm Spire and the rib causeway, the Crown rim, passes and shield dome, Hornholt, Demon Gate, Forsaken Palace, the hive-ship hull, the Brood Throne shaft | 2 |
| V-P props | Map-2 Meshy props: geysers, Ancient ruin dressing, Hornholt dressing, lightning circles, Crown dressing | 2 |
| V-AU audio | Map-2 music (storm coast, the Crown, the finale), ambience, the Queen's and bosses' voices | 2 |
| V-Q integration | Vharakesh look pass handover if V-O has not met the paintings; Kreegfall refill per H-79 (normal refill, with Lua keeping quest-critical groups such as Ashgate and the fort dead once their QBits are set; V-W left it at "never"); a tiling and seam audit of map 1 (Kreegfall, D01-D07) to the same rule, fixing what fails; the full route from the finished MM6 save through Kreegfall, the Gap and Vharakesh to the Queen and home; other-worlds parity, unit tests, release scenarios, stale bakes | 3 |

## Orchestrator handover (2026-11-26)

The first orchestrator (claude3d session 1a5ac6ef, `~/.claude-pjasicek2`) hit its usage limit at 2026-11-26 03:20; its
agents stopped mid-work. A claude2d session (`~/.claude-pjasicek`) took over the same day with fresh agents briefed
from the lane files:

| Lane | Takes over | Scope |
| --- | --- | --- |
| V-O2 | V-O | Vharakesh look pass from round 6, V-P props checked in game, route additions (geyser leg, music asserts, dome gone), outdoor tiling, re-bake (log in lanes/V-O.md) |
| VD3 | V-D1, V-D2, V-P's tail | D14 Root Hearts, D11 set pieces with the collapsed `hh_demon_gate_fallen`, D13 build, D09/D10 regen on KT's final kit, every unjudged part tile/join, the look items, finale sounds (lanes/VD3.md) |
| V-C2b | V-C2 | Demon arm-and-hand gate fixes, the six named Noble bosses, the H-73 silhouette sheet (log in lanes/V-C2.md) |
| V-Q | (wave 3, not started) | Starts when the three above report |

Do not resume the old session's agents beside these.

### VD3 result and the dungeon look backlog (orchestrator, 2026-11-26)

VD3 finished: D08-D14 rebuilt, baked, installed, every playtest passing, seams_blv FAIL 0 with every end and join
judged (lanes/VD3.md). Accepted as playable. Read by the orchestrator on vd3-d10.jpg and vd3-d12.jpg, the look still
falls well short of the paintings in places. That goes to a later dungeon look lane (V-DL, after KI2's build):
- D12 Court of Horns: the thrones read as spikes in red panels, not thrones; the star inlay barely shows; the walls
  are flat red slabs instead of gothic windows with lava light.
- D12 Bridge of Fangs: no lava either side; plain red walls. Mraal's pit: the tour camera sits against a wall, so its
  "Pass" means nothing (fix the camera first).
- D10 Coil Well: pale green-grey walls and too bright (mean 50 against 36); the chitin ramp lacks the ribs and
  green-banded column of the painting.
- D10 Storm Crown: brightness now matches, but the floor is plain where the painting has green floor circles and the
  red lightning.
- Carried: D08's green arcs (the only beam effect is white-blue; a green one needs a world-scoped effect), the D10
  Ward cage's pale paint (hh_kit_claude), and the D14 Nexus rib around a red cube.

### V-O2 result and V-L2 (orchestrator, 2026-11-26)

V-O2 finished rounds 7-10 (lanes/V-O.md, V-O2 section): palette, sky and light now match the paintings, the route
passes 438/438 with music, dome and cinematics checks, the crater shot works. The orchestrator's read of
sheet_r10.jpg: the remaining gap is landmark geometry (flat plank ribs and horns, pyramid crags, checker-wallpaper
Ruins cones, a square Demon Gate, a small Hellforge, a slab on the Archive spire). Lane V-L2 (lanes/V-L2.md) reworks
those shapes in V-L's generators and owns the Vharakesh rebuild, bake and route while it runs.

### V-L2 result, V-DL start (orchestrator, 2026-11-26)

V-L2 finished (lanes/V-L2.md, sheets review/calibration/vl2-sheet_d.jpg and vl2-close_d.jpg): a shared round bone
primitive (`vlm.bone()`) for every rib, arch and horn; the Demon Gate rebuilt as a round ring (D11's door now in its
throat, event 164); jagged crags; the Ruins re-shaped without the checker; a painting-scale Hellforge; chitin plates on
the Archive; a stronger palace; coplanar faces removed. Route 438/438, windowed load clean. Cost: 62k landmark
triangles (was 19k), a 103 MB `.lighting` (was 63), a 25 min bake. Still short of the paintings: the Hellforge (reads
as one pale arch), the pale Ruins towers, the Gap crags from l01's camera, Hornholt's crowding. Not done: the new
minimap is not in the root (needs a build.py run: V-Q).

V-DL (lanes/V-DL.md) now runs the dungeon look pass from maps/LOOK_BACKLOG.md and owns every D01-D14 rebuild
(picking up KX's tier-size bindings); KX rebuilds Kreegfall only. Vharakesh's rebuild for KX's sizes falls to V-Q.

### V-DL result (orchestrator, 2026-11-26)

V-DL finished (lanes/V-DL.md, sheets review/calibration/vdl-d08..d14.jpg): ivory ribs and tusks via the kit and
maps/vdl.py decorations, lava falls (hh_lavafl) and crusted pools, hh_obsidian_ember and hh_flesh_veined, bone props in
level_generation/props/hh_dungeon_vdl/; all fourteen rebuilt, baked, installed; playtests pass; seams FAIL 0; actor
sizes 0 off; the D08 armoury holds the Blaster Cannon. Read by the orchestrator (vdl-d12, vdl-d14): D12's court now
reads as its painting; the bridge's huge ivory arches with purple collars and D14's nexus trunks are bolder than the
paintings, and D14's throne room is still flat red. Left: D08's green arcs (engine), the capacitor glass (V-C2b),
D09's streaked columns. A further look pass would be a later, optional lane.

### V-Q result (orchestrator, 2026-11-26)

V-Q finished (lanes/V-Q.md): the full campaign passes 2122/2122 on the shared root (MM6 save -> Kreegfall, D01-D07,
the Gap, Vharakesh, D08-D14, the Queen, the cleansing, home); unit 3258/3258, runtime 128/128, Hesper suite 64/65 (one
chance-based Kinetic Coil floor, passes alone), release 16/16, regression all pass; seams Kreegfall and Vharakesh FAIL
0 (gap_return's 26 listed); no Hesper bake stale; hh_cinder retired from play (kept mounted as a test field). Left:
Map Studio's continuous wall UVs round doors (gap_return), stale_bakes.py per-preset liquid hashing (Xeen listed on
the Hesper root only), D01's Crucible grate to whole repeats (H-97), V-C2b's named bosses.

## Final state (orchestrator, 2026-11-27)

Every lane is finished. V-C2b installed every demon and named boss (all pass the arm and hand gate; the Forgemaster's
slam is 8/9, two rows 0.4 mm over the limit, installed as is; open calls in lanes/V-C2.md "Open questions (V-C2b)").
V-RB: the hh_vharakesh and hh_cinder bakes were not stale (only the generated header line of decorations.yml
changed); their recorded hash was updated (lanes/V-Q.md "V-RB"), route 438/438, travel and windowed loads clean;
stale_bakes lists no Hesper map. H-98: MM6 tier sizes stay as shipped. The engine work is committed and pushed
(v3.5); the Hesper world content stays uncommitted for the user.

Map Studio drift (lane HR, 2026-11-27): today's oymap adds 4 vertices per door and renumbers face ids; the next
Hesper BLV rebuild brings that in and needs re-bakes and the seam and door checks. HR kept the installed D05, D08,
D11 and D13 BLVs (only their Lua changed: translatable counter texts).
