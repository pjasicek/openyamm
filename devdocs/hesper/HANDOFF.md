# Hesper map 1, Kreegfall (2026-11-25)

The map-1 program (`level_generation/projects/hesper_hive/MAP1_PLAN.md`, lanes in `lanes/K*.md`, decisions H-32 to
H-67) replaced slice 1's Cinder Reach with Kreegfall (`hh_kreegfall.odm`, the 160-cell ODM v2 grid) and seven
dungeons (D01-D07, the Hall of Sins grown to an L). Play it from the MM6 ending:

```sh
level_generation/projects/hesper_hive/tools/slot.sh 6 ./tools/run_game.sh --isolated hesper-kreegfall \
  --binary "$PWD/build-hesper/game/openyamm" --assets "$PWD/output/hesper_hive/root" \
  --world mm6 --save "$PWD/output/hesper_hive/W/final_playthrough/saves/hh_finished_mm6.oysav" \
  --visible --seconds 0
```

Press Enter at the MM6 certificate, cast Town Portal, choose Web of Worlds, travel to Hesper. The party lands on
Gate Mesa in Kreegfall's south-west corner; the Brimstone Gap in the north-east is closed until map 2 exists.
Implants and Lava Walk show only with Hesper mounted (H-67); Hesper is not in v3.4. Since 2026-11-27 (H-104, lane
HR) Hesper is part of `assets_dev` (`assets_dev/worlds/hesper`) and of the next release; `output/hesper_hive/root`
links assets_dev, so the commands below load the same files with `--assets "$PWD/assets_dev"`.

# Hesper hive, slice 1

The [interactive HTML review](../../output/hesper_hive/viewer.html#models) opens on the model close-ups, footing
and collision checks. It also includes the terrain and door comparisons, the two selected creature films,
the outdoor score, attack voices and both playable saves. The review works offline.

## Loot chests

The [chest review](../../output/hesper_hive/review/chests/viewer.html) lets you rotate and open both models and compare them with the previous chests from the same in-game cameras. The [offline edition](../../output/hesper_hive/review/hesper-loot-chests.zip) includes the meshes, photographs and selected concept art.

The Spoils Cage appears in eight Cinder Reach caches and four chests in each of the Imp Crucible, Kennels and Hall of Sins. Two rib banks swing away from the fixed bowl in 0.75 seconds. A steady amber point light stays inside as the ribs open. The review’s **Amber core light** control shows its contribution independently of the glowing membrane. All three Derelict chests use the Breach Cache. A single rear-hinged hatch opens in 0.82 seconds, and its emissive cyan strip shines through the hive growth. Studio indoor maps select a model with `objects.chests[].decoration`. A Hesper sci-fi map can use `hh_breach_cache` with its own loot, event and facing.

At Derelict Ridge and the Fallen Pod, the open bowls sit above the graded terrain. Two caches at the Hall approach and North Pass moved clear of horn spires. The four feet bear on the terrain at all eight sites, with at least 6.16 game units of clearance under the inner well across the four mesh levels and eight terrain subdivisions. [Terrain and bowl measurements](../../output/hesper_hive/review/chests/work/grounding/final-chamber.log) · [Open lid and approach clearance](../../output/hesper_hive/review/chests/work/grounding/final-access.log)

The party can aim at the body or a visible lid. First-person Interact reached all 23 chests and played each lid's open and close clips. Both designs retained their emptied inventories after a save and reload. The rib banks and capsule hatch clear the walls and nearby decorations through their full swing at all four levels of detail. [Native loot and reload check](../../level_generation/projects/hesper_hive/tests/chest_models.yml) · [Indoor interactions](../../output/hesper_hive/review/chests-native/loot-run/every-indoor-chest.log) · [Outdoor interactions](../../output/hesper_hive/review/chests-native/loot-run/every-outdoor-chest.log) · [Wall and prop clearances](../../output/hesper_hive/review/chests-native/indoor-fit.txt)

Previously visited Hesper maps in an older save reset their local state on first entry, including their actors and chest contents. The party keeps its inventory, gold and quest bits. The old Cinder and Derelict saves both retained their 4,321 gold and quest bit, and their emptied chests supplied fresh loot. [Previous-save replay](../../output/hesper_hive/review/chests-native/baseline-run/installed-upgrade.log)

## Derelict turrets

The Corrupted Sentinel and its larger Grafted Warden variant are bolted to the deck. Their heads traverse at 90° per second and the paired barrels pitch and recoil as they fire energy bolts. The Derelict rolls one machine per gun position. When an older save contains overlapping live turrets, the map moves the surplus guns onto clear deck mounts and preserves their health and the party’s progress. [In-game comparison](../../output/hesper_hive/viewer.html#turrets) · [Native encounter](../../level_generation/projects/hesper_hive/tests/derelict_turrets.yml)

## Calibration review

The [gate arrival](../../output/hesper_hive/review/calibration/r1-arrival.jpg) and [road to the Kennels](../../output/hesper_hive/review/calibration/r1-road.jpg) pair the paintings with the native 10:00 views. The [HTML calibration review](../../output/hesper_hive/viewer.html#calibration) includes all sixteen exterior cameras, the five regional skies, the 22:00 sky and the four dungeon baselines. The next gate concerns the landmark silhouettes. The [playthrough receipt](../../output/hesper_hive/review/calibration/r1-play.sha256) identifies the OpenGL executable, map, bake and saves used for the calibration.

## Play from the MM6 ending

From the repository root, this command opens the recovered New Sorpigal save in a private game window. Press
**Enter** when the MM6 completion certificate appears. Cast Town Portal, choose **Web of Worlds**, select Hesper
and travel. The caster spends 20 SP each way. From the Gate Mesa, the Lantern's Directives lead through the
Imp Crucible, the Kennels, the Derelict and the Hall of Sins, where the party can break the First Ward.

```sh
level_generation/projects/hesper_hive/tools/slot.sh 6 ./tools/run_game.sh --isolated hesper-slice \
  --binary "$PWD/build-hesper/game/openyamm" --assets "$PWD/output/hesper_hive/root" \
  --world mm6 --save "$PWD/output/hesper_hive/W/final_playthrough/saves/hh_finished_mm6.oysav" \
  --visible --seconds 0
```

The starting save has four level-60 characters with fitted MM6 gear. Miranda knows Town Portal, Elana can heal
and resurrect, Corak carries a Lionheart Sword and Telar has a Stellar Bow. The save comes from defeating
the MM6 Hive Reactor and Queen and taking the Hive exit. The [current completion save](../../output/hesper_hive/review/chests/saves/hh_slice_done.oysav) returns the party to Enroth after the six Directives and Ashjaw on the rebuilt maps. [Full route and reload](../../output/hesper_hive/review/chests/work/play/slice_route.log)
The [native route](../../level_generation/projects/hesper_hive/tests/slice_route.yml) checks both casts, the
Lantern's dialogue, all ten pods, all four dungeons, the boss drops, Ward I, the homeward trip and reload. It uses
scripted combat and poses between encounters. The party presses all eight dungeon doors and accepts their
travel confirmations. The calibrated [162-step route and reload](../../output/hesper_hive/review/calibration/r1-route.log) includes an eight-hour camp before casting home. An Overseer can drain Miranda’s spell points. The [157-step baseline](../../output/hesper_hive/review/calibration/r0-route.log) records the earlier route.
The [in-game screenshots](../../output/hesper_hive/slice-review.jpg) follow the party from the Web to the
First Ward and back to the New Sorpigal fountain.

The [prepared-party combat check](../../level_generation/projects/hesper_hive/tests/prepared_party_combat.yml)
uses the same starting save. Miranda and Elana buff the party, then the normal Attack key drives the fight
against a 1,620-HP spawning pod on the western flats. Five independent encounter rolls took 52–63 presses.
At the guarded mesa-road pod, a party opening with Acid Burst and Lightning Bolt and casting Power Cure during
the fight won four of five trials. [Western flats combat log](../../output/hesper_hive/O/party_combat/canonical.log) ·
[Outcomes on both sites](../../output/hesper_hive/review/pod-duel/combat-results.log)

## Doors, wall fittings and terrain

The [before-and-after photographs](../../output/hesper_hive/texture-joins.jpg) use the same native camera on each side.
The review covered 204 indoor camera positions across 64 rooms and 71 passages, plus 40 outdoor positions.
The four dungeon entrances and returns show their complete paintings. The Kennels and Hall have square tooth gates,
the Derelict has a 192 × 256 pressure hatch, and the Crucible's grate fits its iron throat. Hull plates, rivets and
stone courses continue through the split faces around the door frames. Across 138 exterior joins the largest
texture-coordinate displacement was one logical texel. The Hall's horn standards flank the approach.
[Exterior doors](../../output/hesper_hive/O/fit_review/exterior-doors.jpg) ·
[Exterior wall measurements](../../output/hesper_hive/O/fit_review/panels-final.log)

The Kennels' feed-store skull clears the closed iris. Opening it from either side leaves a path to the chest
and trough. The bone enclosure in the alpha den follows the west wall. The fit check uses the actual vertices
of every indoor prop at all four model detail levels.
[Feed-store iris](../../output/hesper_hive/D/joins/d02/feed-iris.jpg) ·
[Alpha den](../../output/hesper_hive/D/joins/d02/alpha-kennel.jpg)

In the Derelict's armoury, two blue fixtures sit on the original hull plating. The engraved lines continue behind the
cast housing and the weapon locker faces into the room. In seven overgrown compartments, the red membrane and
violet arteries cross onto the alloy. The native check measured 48 shared edges and decoded the installed colour,
normal, glow and material maps. Their pixels agree at all three graft joins and around the lamp mounts.
[Armoury close-up](../../output/hesper_hive/D/joins/d03/lamp-plate.jpg) ·
[Relief and parallax](../../output/hesper_hive/T/joins/relief-pair.jpg) ·
[Native material checks](../../output/hesper_hive/T/joins/native-uv.log)

The ash ridges now turn continuously over the bank on the road to the basalt arch. The comparison also shows two
views of a stock New Sorpigal grass bank under the same terrain renderer.
[Cinder and New Sorpigal](../../output/hesper_hive/E/uv_review/bank-native-comparison.jpg) ·
[Bridge ends and terrain](../../output/hesper_hive/O/fit_review/exterior-joins.jpg)

## Sloped ground and wide props

The northeast watchtower used to hang 735 units above the cut bank. It now stands 768 units inland on the
palisade. The Derelict hull extends down into the ridge at both ends. All six active vents and their spent shells
sit on dry banks. The pressure hatch, cache and vent can still be used on foot. The map has 719 native faces
in 13 terrain structures, including the Ward beam on the Hall roof. [Matched photographs](../../output/hesper_hive/viewer.html#materials)

The current support check samples all 351 placed decorations at all four mesh detail levels, the six spent
vent shells, ten spawning pods over a full turn, and twelve native structural foundations. It tracks hot scoria,
the Glassfall fissure and larger cold talus by their map bindings because they share one mesh at different scales.
The west bridge end now reaches the bank, and the forward keel extends 64 units farther into the ridge. The bridge pier checks include the full width of the bearings and their inner edges beside the vaults. Studio checks the terrain that the game draws at each of its eight subdivision settings. The uphill shoulders of four nests also support their complete rotating shells.
The natural bridge has 456 units of clearance under its vault. [Native bearing measurements](../../output/hesper_hive/review/model-quality/grounding.txt) · [Matched footing photographs](../../output/hesper_hive/review/model-quality/footings.jpg)

## Model surfaces and collision

Eight large props use their original 4K paint and normal maps on desktop. The horn spire, crashed pod, Ward
cage and trophy skull also carry repeating material detail. The close-ups include six large creature ranks
at party scale. [Native comparisons and density table](../../output/hesper_hive/viewer.html#models) · [Full texture audit](../../output/hesper_hive/review/model-quality/audit.md)

The maps use Studio's shared `collision: model` binding for the solid parts of structures. Cinder has 337 hidden solid models. A rib-arch post shields a Hound from a Fire Bolt, and the open span admits a shot. The Ward cage
stops a Fire Bolt at a rib. The neighbouring gap admits a shot that breaks the heart. All six large creature
controls stop the party at their body cylinders. [Structure checks](../../output/hesper_hive/review/model-quality/collision.txt) · [Creature walking checks](../../output/hesper_hive/review/model-quality/creature-contacts.txt)

## Carbine and creature movement

The Trooper fires a primary energy bolt and keeps his distance. In an eight-second Gate Mesa fight he fired
four shots, backed from 1,500 to 1,808 units and left the knight at 298 of 440 HP. A separate close camera
recorded the muzzle flash, bolt flight and a 41-point energy hit. [Combat receipt](../../output/hesper_hive/E/trooper/trooper-combat.log) ·
[Firing sequence](../../output/hesper_hive/E/trooper/trooper-energy-sequence.jpg)

The Drudge uses the MM9 Lesser Demon claw with a 0.341 s contact marker. The Drudge and Trooper run, both commanders’ flight, the six kennel ranks and all three Ashkites use their pre-review motion. The Pyre-Gog has its original fire missile and spells. Its restored swipe remains in the clip library. [Animation comparisons](../../output/hesper_hive/viewer.html#motion)

The Cinderling’s wing-assisted leap reaches at 0.733 s. The Pyre-Gog’s orb leaves its hand at 0.800 s on a throw and 1.867 s on a cast. The engine aligns these poses with the combat event. [Installed timing check](../../output/hesper_hive/review/motion-selection/attack-timing.log)

## Build and verify

The [slice plan](../../level_generation/projects/hesper_hive/PLAN.md) defines the scope. The
[project status](../../level_generation/projects/hesper_hive/STATUS.md) records the current art and native checks.
Maps, tables, Lua and binding sources are under `level_generation/projects/hesper_hive`; `build.py` writes the world
package into `assets_dev/worlds/hesper` and Hesper's engine rows into `assets_dev/engine` (H-104, 2026-11-27).
`output/hesper_hive/root` links assets_dev. Source models live in `assets_source/worlds/hesper`; production model
cooks include Hesper (its `world.yml` is in assets_dev). Model installs: `tools/install_model.py --world hesper`
(the old `--root output/hesper_hive/root` lands in the same place). Hesper's own liquids are a world liquids file
(`worlds/hesper/liquids/liquids.yml`, devdocs/WORLD_DECORATION_CONTRIBUTIONS.md "World liquids").

```sh
python3 level_generation/projects/hesper_hive/build.py --check
python3 level_generation/projects/hesper_hive/tests/check_slice_models.py
python3 level_generation/projects/hesper_hive/tests/attack_timing.py
python3 level_generation/projects/hesper_hive/tests/texture_joins.py
```

Rebuild the HTML page from the retained native photographs and installed audio with
`level_generation/projects/hesper_hive/tools/slot.sh 4 python3 level_generation/projects/hesper_hive/tools/build_slice_viewer.py`.

`build.py --models --maps cinder d01 d02 d03 d05` rebuilds the package, cooks the local source models and
installs the Studio maps. Rebuild the minimap with `maps/cinder/tools/minimap.py` and the five lightmaps with
`maps/bake.py cinder d01 d02 d03 d05` from the Hesper project. An outdoor bake has the map's lamps beside it
(`<map>.lamps`: the lights of the decorations that never change, so the ground and the buildings do not pay for them
as dynamic lights). A bake ends with them; after moving or changing a lit decoration, `maps/bake.py --lamps-only
<map>` renews them in seconds
([Lamps](../../tools/lighting/baked_outdoors/README.md#lamps-decoration-lights-beside-the-bake)).
The staged desktop model check covers 35 monster
bindings, 23 decoration rows and four drops. The [kit sheet](../../output/hesper_hive/M/kit-review.jpg) shows the
architecture, spawning pods, loot containers and crystal. The [measured layouts](../../level_generation/props/hh_kit_claude/README.md)
cover the original 19 kit models and the two articulated chests.

The final OpenGL build passed 3,186 game unit tests, two world-travel runtime tests, 43 stock scenarios and
four world-data checks. Studio passed all 525 tests. The shared game test build includes a missing namespace
import in the Xeen status-line test. [Game suite](../../output/hesper_hive/E/uv_review/game_all_units.log) ·
[Stock scenarios](../../output/hesper_hive/E/uv_review/stock_campaign.log) ·
[Studio suite](../../output/hesper_hive/O/grounding/studio-tests.log)

Vharg carries the Overseer's collar prod and pistol. The Cinderling attacks with a forward leap. The kennel
jaw gate uses the second painting with opposing rows of teeth. The Ancient gate ring and spawning pod met the
65% atlas threshold. [Design decisions](../../level_generation/projects/hesper_hive/DECISIONS.md)

The outdoor walk crosses both lava bridges, uses the dungeon entrances and returns, and reads both boundary
warnings. Its 130 steps and the separate 52-step encounter scenario passed.
[Walking log](../../output/hesper_hive/O/grounding/final-walk.log) · [Encounter log](../../output/hesper_hive/O/grounding/final-encounter.log)

The party can loot the hive cache and break the vent on the Brimstone road. Five 52-step runs verified that all
six Cinderlings from the vent died. The spent vent stayed cold after a save reload and a return from the Hall.
[Latest cache and vent walk](../../output/hesper_hive/W/cinder_props/roundtrip.log) · [Five swarm checks](../../output/hesper_hive/W/cinder_props/group_verification.txt)

The five lightmaps match all 155 recorded source hashes. The Imp Crucible vent collapses when a Fire Bolt hits
it. Breaking the Ward Heart plays its camera sequence and leaves the braziers burning when the party returns.
[Lighting audit](../../output/hesper_hive/D/bake/verification.log) · [Vent](../../output/hesper_hive/D/d01_final/vent-states.jpg) · [Ward cinematic](../../output/hesper_hive/D/d05_final/ward-cinematic.jpg)

In the Derelict, either bridge escort can repair the Grafted Custodian. Killing both brings its shield down
and the shield stays down after reload, even with another drone alive beside the boss.
[Custodian encounter check](../../output/hesper_hive/W/custodian_drone_links/final.log) ·
[Shielded and exposed Custodian](../../output/hesper_hive/D/d03_final/shield-states.jpg)

The [Cinder Reach gallery](../../output/hesper_hive/O/cinder-reach.jpg) covers eleven landmarks and the minimap.
The spawning pod opens during its death animation. Breaking the First Ward extinguishes the red beam above
the Hall. The planet-wide sky change belongs to the later Brood Throne ending.
[Pod before and after](../../output/hesper_hive/O/spawn-pod.jpg) · [Ward and sky](../../output/hesper_hive/E/matched-hall.jpg)

The native game also shows the Web, all five regional sky presets, Cinder at night and the Crown's eclipse.
[Web of Worlds](../../output/hesper_hive/E/web-six.jpg) · [Regional skies and Crown eclipse](../../output/hesper_hive/review/calibration/r1-skies.jpg)

## Outdoor music and attack voices

Cinder Reach has a 2:07 score built around a low hive vibration and widely separated metallic calls. The map's
ash wind and weather gusts are audible around it. The HTML includes loudness-matched excerpts of the old and new
scores and recordings of the actual game mix in Glassfall. The new track loops with a 0.26 dB level difference
across the join. [Compare the recordings](../../output/hesper_hive/viewer.html#sound) ·
[Native mix check](../../output/hesper_hive/AU/cinder_reach/audio-checks.log)

The Drudge uses the MM6 Devil Spawn cry, the Trooper the shorter MM7 Devil Warrior bark, and the Overseer and
Kennelmaster Vharg the flying MM6 Devil King's call. The descriptors refer directly to the installed native
recordings. Each voice can be compared with the old shared cry in the HTML. The package has 39 Hesper effects
and lines and three original music tracks. [Provider receipts](../../level_generation/projects/hesper_hive/SPENDING.md)

<details>
<summary>November 23 pause record and original lane assignments</summary>

Written by the orchestrator session (openyamm-f9) when the user paused the work. Read [README.md](README.md) first,
then `level_generation/projects/hesper_hive/PLAN.md` (slice 1 scope, lanes, quality bars, rules), then this file.
Each lane's own handoff is `level_generation/projects/hesper_hive/lanes/<lane>.md` (State, work in flight, Next,
Interfaces, Requests); this file is the summary and the order to resume in.

## 1. Where it stands

Slice 1 is the target: from a finished MM6 save, Town Portal → Web of Worlds → Hesper → Cinder Reach and four
dungeons (D01 Imp Crucible, D02 Kennels, D03 Derelict, D05 Hall of Sins) → Ward I breaks → home. Eight lanes worked
for about half a day, then stopped at a checkpoint. **Nothing has been seen in the game yet**: every piece is written
or made, and checked as files, images or with Studio's validator, but the root has not loaded once and no map is
installed. Nothing is running or queued; no partial files.

| Lane | State at pause | First next step |
| --- | --- | --- |
| **W** world and data | `tools/install_model.py --root` done (tracked, unstaged). Root `output/hesper_hive/root` and `build.py` work. `world.yml`, id ranges, 46 monster rows (6 families, 6 bosses, 10 spawn pods), 4 items, map rows, the Lantern (NPC 6001, three topics), Directives 1–6 + Ashjaw in `hesper_common.lua` with a kill hook; `web_of_worlds.yml`. Generator `world/tools/build_world.py` (`--check` 0). Directive stub test passes. Tests written, not run: `make_finished_mm6.yml`, `slice_route.yml`, `regression.sh` | Load the root in the game (`make_finished_mm6.yml`); the first try failed at data load on two faults, both fixed, not re-run |
| **E** engine | Web of Worlds tab + star chart screen (data-driven, zero cost without a planet), unlock rule, beacons, travel through Town Portal's cast path, `townportal [web]` console command; ash fall + rising embers via a world `weather.yml`; cleansed sky by QBit (outdoor only); terrain `emissive.pulse` shader. Unit tests and two scenarios written. Last `build-hesper` build passed; files edited after it | Incremental build, run `WebOfWorldsTests`, the scenarios and the capture tour `output/hesper_hive/E/web_tour.yml` on `output/hesper_hive/E/fixture_root`; compare with `concept/site/captures/` |
| **T** art | 20 face textures (Hive + Ancient alloy) with relief/gloss/glow maps; Cinder Reach terrain mapping + new `hh_ember_crust`; sky presets `hh_cinder`, `hh_creep`, `hh_brim`, `hh_crown`, `hh_cinder_cleansed` with cooked cloud bands; 3 loading screens; planet icons; ash flake sheet. All checked only as images; presets never loaded by the engine | Run `art/tools/hh_testview.py tour hive` and `output/hesper_hive/T/sky_run.sh`; check the log for `kind=sky_presets` warnings; then install into the root (each INDEX's "Install") |
| **M** props | 19 props: Codex masters and Meshy Smart Topology models all downloaded; UV layouts pass for crucible chimney (71.4 %) and horn spire (66.9 %), fail for gate ring (55.7 %) and spawn pod (58.1 %); chimney and spire retextured at 4K; Ward Heart crystal built in Blender. Finish script never run end to end | `scripts/finish.sh hh_crucible_chimney`, `scripts/finish.sh hh_horn_spire --from maps`, look at the renders, then `scripts/run_prop.sh <prop>` for the rest |
| **C1** new creatures | Cinderling and Pyre-Gog: Codex reference views, Meshy models (1.15 m, 1.75 m); Cinderling rigged (56 bones, wings, tail) with 8 clips from the local Mixamo set; crucible prop model downloaded. No UVs, textures, LODs, install | Fix the Cinderling's attack (spin → leap), death pose and wing joins; Pyre-Gog auto-rig and clips |
| **C2** reworked creatures | UV use measured on every old model (sentinel armour 4.7 %, claws 3.2 %, bodies 32–39 %). Hellworld reference views for all. Locked new UVs: Kreegan body 33.2 → 65.0 %, Overseer body 69.2 %, head 70.4 %, gear 75.0 % (small overlap to fix). Kreegan body 4K paint downloaded. Hound base scene with 9 clips; Derelict grafts as geometry | Kreegan: AO bake, compose, tier ramps, apply to Drudge and Trooper; then hounds' UVs |
| **O** Cinder Reach | `maps/cinder/gen.py` writes the Studio project; validates clean. Gate Mesa, Fallen Pod, kennel compound (D01, D02), Derelict Ridge (D03), Hall of Sins ziggurat (D05) with the beam, Glassfall, lava forks with arch and rib bridge, closed north (creep wall) and east (lava lake). 38 spawn markers (~150 monsters, measured against MM6–MM8), 10 pods, meteor drops, 6 imp vents, Ashjaw at night, 8 chests. Never built | Build, read the land heights back into `gen.py`, rebuild, render; publish door positions |
| **D** dungeons | `maps/common.py` + `gen.py` for d01 (11 rooms, built once in an early MM6-world form: validate 0, audit 0, 10 captures), d02 (16 rooms) and d03 (9 rooms), written, never built; all validate against the root. d05 designed in `lanes/D.md`, not written | `output/hesper_hive/D/build_all.sh d01 d02 d03`, capture tours, d01 playtest to 4/4 on the root |
| **AU** audio | Not started (wave 2) | Ambience, creature sounds, the Lantern's voice, 2–3 music tracks; deliver through `level_generation/sounds/hh_*/install.yml`, ids 60000–61999 |

Spending at pause: Meshy **140 of 5000** credits (M 115, C1 15, C2 10); ElevenLabs 0; about 100 Codex images.
Meshy workspace leases are still held by C1 and C2 (tokens in each project's `work/` and in `lanes/C1.md`).

## 2. Open questions for the user

1. **Vharg's weapon** (H-24): the Overseer's existing collar prod (done) or a whip as the concept says (a new model)?
2. **Cinderling attack** (H-27): C1 proposes authoring a forward leap at the party instead of the current spinning
   swipe.
3. **Props below the atlas bar** (H-29): if the gate ring and spawn pod still miss 65 % after a retry, accept ≥ 55 %
   (the guidelines' floor) with a note?
4. **Full model cooks** (settled by H-104): Hesper is in `assets_dev`, so full cooks include it.
5. **Jaw door texture**: `hh_door_jaw` reads more like a spine than a jaw; a second version is cheap.

Every other design call was made by the lanes as the cheaper-to-undo option and recorded as H-3 … H-29 in
`DECISIONS.md`.

## 3. Requests between lanes (consolidated, still open)

- **W ← O:** Gate Mesa arrival as continent 8's death point: (11776, -512, 2016), facing 180°. Install T's textures
  and M's bindings in the root. Music numbers for the map rows once AU has tracks.
- **W ← D:** Cinderling spawn count in d01: 3–5 per point, not 5–10. Link the corrupted drones' shield support to the
  Grafted Custodian (row 10059) in `shields.yml`. A Lua call to drop a monster's shield (High Pyre when Ward I breaks):
  needs E too.
- **W ← C2:** monster keys `hh_drudge_a/b/c`, `hh_trooper_a/b/c`, `hh_overseer_a/b/c`, `hh_vharg`, `hh_hound_a/b/c`,
  `hh_cerberus`, `hh_three_jaws`, `hh_ashjaw`, `hh_custodian_grafted`, `hh_drone_corrupt`, `hh_sentinel_corrupt`;
  the Overseer fragment must use `HH Kreegan C` / `HH Kennelmaster Vharg` (the merge skips it with a warning now).
- **W ← C1:** names `HH Cinderling A/B/C`, `HH Crucible Mother`, `HH Pyre-Gog A/B/C`, `HH High Pyre`; models
  `hh_cinderling.glb`, `hh_pyregog.glb`.
- **W ← M:** a stationary monster row for `hh_spawn_pod` (H-5); decoration numbers; merge `binding.yml` once written.
- **W ← T:** install the art into the root per each INDEX; `loadingScreens` in `world.yml`.
- **W ← E:** the `web_of_worlds` contribution line, `rendering/weather/weather.yml`, `rendering/sky/sky.yml`, the
  Lantern's rows and Lua (formats in `lanes/E.md` "Interfaces").
- **E ← W:** let a world's `potion_effects.yml` add potions by its own item ids (the Crucible Ember cannot be drunk
  yet); confirm QBit 784 opens the tab.
- **E ← T:** load sky textures from `worlds/<id>/rendering/sky/` (today only `engine/rendering/sky/`); an eclipse key
  for `hh_crown` (a black disc before an ember corona cannot be done in data); optional `cleared_icon` and signal icon
  in the star chart data; optional world-added terrain library rows.
- **E ← O:** the meteor effect id and the ash fall format for the scene.
- **T ← W:** a Lantern portrait, a Crucible Ember icon, continent 8's skies. **T ← O:** an emissive red beam
  texture for Ward I. **T ← E:** `emissive.pulse` values on the ember and crust layers, a Hesper lava liquid entry.
- **M ← O:** a decoration row for `hh_imp_vent_dead`; is `hh_horn_palisade` placed panel by panel?
- **M ← D:** priorities `hh_imp_vent` (+ dead twin), horn tusks, fire bowls, Ward Heart and cage.
- **O ← D:** arrival point and facing outside each dungeon door. **D ← O:** dungeon exits land in front of each door
  facing south; door cells D01 (43, 55), D02 (36.5, 58.2), D03 about (32.3, 31.8), D05 (68, 34.6).

## 4. How to resume

Run it as before: one orchestrator session, lanes as background agents, each briefed with PLAN.md, its own
`lanes/<lane>.md` and its section of the concept page. A lane reads its lane file first and continues its Next.

Order that gets to something playable soonest:
1. **E**: incremental build of `build-hesper`, unit tests, the Web of Worlds capture tour against the mockup. Other
   lanes then run `build-hesper/game/openyamm`.
2. **W**: load the root in the game, fix what the load refuses; run `regression.sh` (MM6–MM9 and Xeen unchanged).
   Wire E's interfaces and T's install; merge the binding fragments.
3. **T**: the two cancelled in-game checks, then install.
4. **O** and **D** in parallel: first builds, capture tours, door positions exchanged; d01 playtest 4/4.
5. **M**, **C1**, **C2**: finish and install their first models (chimney, spire, Kreegan Drudge/Trooper, Cinderling)
   so the maps can drop their placeholders. Then the rest.
6. **AU** once creatures move; then **D** writes d05; then the slice route test from the finished MM6 save.

Lessons from the first half-day:
- **Heavy slots were the bottleneck.** With three slots and eight lanes, seven or more jobs queued and lanes waited
  most of the session. Next time start fewer heavy lanes at once (E, W, O/D first; art lanes mostly need Codex and
  Meshy, which are not heavy), or run four slots when memory allows (`tools/heavy.sh` still guards RAM).
- **Studio binary:** lanes used `openyamm-studio/build-xeen/oymap` (newer); `openyamm-studio/build/oymap` (16
  November) wrongly refuses textured buildings in a world without wall kits.
- **Paths in game runs** must be absolute (a relative playtest path failed in d01).
- Lanes that run sub-agents of their own (C1, C2 did) must stop them too at a pause; both did.

## 5. Uncommitted changes to tracked files

All targeted edits beside other sessions' changes; nothing is staged or committed:
- `tools/install_model.py` (`--root`, lane W).
- Engine (lane E): `game/tables/WebOfWorldsTable.{h,cpp}` and `game/ui/GameplayWebOfWorlds.{h,cpp}` (new), hooks in
  the game data loader and repository, `GameplayOverlayTypes.h`, `GameplayUiController.h`,
  `GameplayPartyOverlayRenderer.cpp`, `GameplayPartyOverlayInputController.cpp`, `GameApplication.cpp` (console),
  `WeatherModel.{h,cpp}`, the weather renderer, `game/shaders/terrain_material_layers.sh`, CMake lists,
  `tests/WebOfWorldsTests.cpp`, `tests/CMakeLists.txt`, `level_generation/projects/hesper_hive/tests/`. Exact list in `lanes/E.md`.
- `assets_dev/engine/ui/gameplay/town_portal.yml` (compact tab buttons and the Web button; unused without a planet).
- `AGENTS.md` (one pointer line to this folder).

**Release 3.2 (session openyamm-c7, 2026-11-23) leaves all of this out.** For each shared file the orchestrator
wrote HEAD plus every other session's hunks, without the Hesper ones, to `output/release32_nohesper/<path>` (30 files)
for c7's release commit. The Hesper hunks stay unstaged in the working tree, so after the release `git diff` of these
files shows only the Hesper work.

Everything else (the project folder, creature and prop projects, `art/`, `output/hesper_hive/`) is new and untracked
or git-ignored by `level_generation/.gitignore`.

</details>
