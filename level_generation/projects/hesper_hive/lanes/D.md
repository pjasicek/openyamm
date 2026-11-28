# Lane D · the four dungeons

The four playable Studio projects are in `maps/d01`, `d02`, `d03` and `d05`. Each contains a layout and encounter description, the generator and its Studio project, a faithful walking scenario and the camera positions used by the native game. `maps/common.py` contains their shared geometry functions.

## Installed encounters

| Map | Connected rooms | What the party does | Native views |
| --- | ---: | --- | --- |
| Imp Crucible, 9211 | 11 | Walks the ramp and bridge, waits through a live spawn, uses a Fire Bolt on the northern vent, saves and reloads the spent state, breaks the remaining vents, defeats the Mother for four Embers and collects the sealed hoard. | [Twelve views](../../../../output/hesper_hive/D/d01_final/sheet.jpg) · [Northern vent](../../../../output/hesper_hive/D/d01_final/vent-states.jpg) |
| The Kennels, 9212 | 16 | Opens all eight hinged cage doors, defeats Vharg and the pack, waits for the jaw gate, defeats Three-Jaws and collects its collar and the pen chest. | [Ten views](../../../../output/hesper_hive/D/d02_final/sheet.jpg) · [Released cage](../../../../output/hesper_hive/D/d02_final/cage-states.jpg) |
| The Derelict, 9213 | 9 | Walks to the armoury for the Ancient blaster, takes down the command room’s two shield drones, defeats the Custodian, opens the command chest and walks back to the hull hatch. | [Seven views](../../../../output/hesper_hive/D/d03_final/sheet.jpg) · [Shielded and exposed Custodian](../../../../output/hesper_hive/D/d03_final/shield-states.jpg) |
| Hall of Sins, 9215 | 28 | Tests the High Pyre’s Ward, climbs twelve steps and strikes the heart through its cage with a Fire Bolt. The cutscene extinguishes the beam and its light. After reloading, the party kills the exposed High Pyre, receives the crown and loots the reliquary. | [Nine views](../../../../output/hesper_hive/D/d05_final/sheet.jpg) · [Ward Heart](../../../../output/hesper_hive/D/d05_final/heart-crop.jpg) · [Native cinematic](../../../../output/hesper_hive/D/d05_final/ward-cinematic.jpg) |

The newly generated Hesper face textures, 3D cast, props and local ambience run in the isolated Hesper root. The halls use track 93002, and the Ancient ship uses 93003. The placed sound IDs 60001–60004 supply the Crucible, Kennels, Derelict and Ward ambience respectively. The Ward cue at 0.42 seconds removes the red `hh_wardray` faces and switches off the Ward light. The render captures use the ordinary game, including the two frames at 0.25 and 1.30 seconds of its 2.65-second cinematic.

The four complete walking scenarios passed 37, 25, 36 and 32 steps respectively. The Derelict verifies both named escort deaths, waits twelve seconds on each side of a real save/reload and checks that the boss still has zero shield.

The four BLVs serialize 25 decorations. The native target check compares every explicit cog and the entity-index fallback used by `evt.SetSprite`, checks each destructible and resolves the actual Ward cue and reload events. The northern, southeast and southwest vents use live keys 7–9 and spent keys 4–6. The heart uses 9, its cage 0 and the eight braziers 1–8. The physical hit and reload scenarios check these identities independently. [Native decoration audit](../../../../output/hesper_hive/D/decoration-targets.log)

The Studio audit found all 64 rooms reachable with their gates open and found no coplanar or UV stretch errors. `AmbientSound1` in the Ward is read by the audio runtime. The Derelict’s torn outer hull leaves a flat central entrance threshold in front of its return interaction. From `(-58,-838,0)` at native yaw 1512 the party activates the face by keyboard, accepts the actual travel dialog and returns to Cinder. [Native hatch test](../../../../output/hesper_hive/D/d03-exit-fixed.log)

## Native art and lighting

| Installed native map | BLV SHA-256 prefix | Lightmap source hashes |
| --- | --- | ---: |
| Imp Crucible | `597f410510770f9c` | 22 |
| The Kennels | `11cc457b2126c950` | 21 |
| The Derelict | `aa5e8b8343a2f985` | 20 |
| Hall of Sins | `2975cde8733cb252` | 20 |

The four `.lighting` files are installed alongside these BLVs. Each of their 83 recorded sources matches the staged world, geometry, scene and original art. The Derelict includes the alloy-growth transition, the pressure hatch and the Armoury light made from the same wall plate. [Five-map dependency verification](../../../../output/hesper_hive/review/model-quality/lighting.txt)

The vent, open cage, open jaw gate, exposed Custodian and spent Ward use saves produced by walking the encounters. For the Custodian comparison, both photographs load the original placed actor from real saves and return it to the command dais. At the same camera the game reports 2,500 shield points with both escorts alive and zero after their deaths. The exposed chitin grafts and arm hardware remain visible at full health in both saves. The vent and Ward tests reduce the target to its last hit point before firing the native projectile. The faithful scenarios also use an immortal party and explicit actor damage for the high-health bosses.

## Model collision

The Hesper kit uses the same Map Studio `collision: model` binding as Xeen's world hull. The four dungeons carry 1,962 hidden physical faces for their fixed props. The Ward cage’s southwestern rib stops a Fire Bolt with its heart still at 1 HP. A shot from the next opening breaks the heart, removes the Ward and opens the encounter’s route to the reliquary. On Cinder a twin shot through the rib arch’s east post leaves a 280-HP Hound unharmed. The same spell through its middle leaves the Hound at 220 HP. [Native contact sheet](../../../../output/hesper_hive/review/model-quality/collision.jpg) · [Measured inputs and executable checks](../../../../output/hesper_hive/review/model-quality/collision.txt)

The 55-step movement scenario checks the kennel, locker and altar dais indoors and seven structural models outdoors. It walks the gate and arch both through their openings and against their supports. It also runs identical input toward a live Hound with and without its actor body enabled. The party stops 79 units from the Hound’s centre with normal collision. [Scenario](../tests/decoration_collision.yml) · [Ward encounter](../maps/d05/playtest.yml)

The final Cinder map preserves the original indices, horizontal positions and facings of all 352 decorations. The scattered spires, glass and bone piles keep their calibrated ground footprints. All 337 fitted outdoor colliders align with the meshes drawn by the game to within half a map unit on each axis. In the Kennels, a live Ash Hound ordered toward the far bars turns around the enclosure and walks freely along the open aisle. [Original layout comparison](../../../../output/hesper_hive/D/collision/grove-layout.txt) · [Rendered and physical vertices](../../../../output/hesper_hive/D/collision/final-proxy-alignment.log) · [Hound walk](../../../../output/hesper_hive/D/collision/fitted-hound-path-native.log)

## Doorways and room finishes

The close-up inspection covers all 64 rooms. We photographed both sides of the 71 internal passage boundaries, plus floor and wall changes, ribs, grilles, fixtures and the four returns. The fixed native tours contain 204 camera positions across the four maps. Twenty-two more views show the Crucible hoard, all eight cages, the alpha gate and the Hall reliquary from inside and outside after the party opened them. [Crucible hoard](../../../../output/hesper_hive/D/joins/d01/open-gates/sheet.jpg) · [Kennel doors](../../../../output/hesper_hive/D/joins/d02/open-gates/sheet.jpg) · [Reliquary](../../../../output/hesper_hive/D/joins/d05/open-gates/sheet.jpg)

The Crucible’s furnace grate, the square 256 × 256 jaws in the Kennels and Hall and the Derelict’s 192 × 256 pressure hatch match their outdoor faces. The floors now carry through the reveals. Whole courses of chitin bracing meet the floor and lintel. The physical walking scenario takes the final 96 units on foot and presses each entrance and return at eye height, then checks the map on the other side. [Four matched native views](../../../../output/hesper_hive/D/joins/return-doors.jpg) · [Eight keyboard approaches](../../../../output/hesper_hive/D/joins/door-walk.log)

On the Derelict, distance around each room carries the source texture phase through 14 turning points in the Spine, Hold, Cryo Bay, Engine Bay, Junction, Med Bay and Command Deck. The cyclic `hh_graft` strip shows alloy advancing into flesh and back. Its two ends reuse the underlying plates and veins. The command ceiling has a continuous blue metal rail. Three full cast grilles sit flush on the engine wall. The Armoury’s blue fixtures occupy the same 96 × 192 portion of the base alloy on opposite walls. The open locker faces the doorway and displays all three blasters. [Growth and command rail](../../../../output/hesper_hive/D/joins/d03/ship-hull-joins.jpg) · [Engine grilles](../../../../output/hesper_hive/D/joins/d03/engine-grilles.jpg) · [Lamp casting](../../../../output/hesper_hive/D/joins/d03/lamp-plate.jpg) · [Armoury](../../../../output/hesper_hive/D/joins/d03/after-armoury/01-open-locker-and-fittings.png)

The Kennels’ feed store holds its full-size skull beyond the trough and chest. Its horn previously passed through the closed iris. The long bone kennel now runs along the western wall of the alpha pen with a clear central approach. The 27-step feed-store check opens each side of the shut iris by keyboard, walks through and takes treasure from the chest. The installed meshes of all 25 indoor props fit their host rooms at all four render distances. [Feed-store iris and skull](../../../../output/hesper_hive/D/joins/d02/feed-iris.jpg) · [Alpha-pen kennel](../../../../output/hesper_hive/D/joins/d02/alpha-kennel.jpg) · [Feed-store keypresses](../../../../output/hesper_hive/D/joins/d02/feed-walk.log) · [Native mesh clearances](../../../../output/hesper_hive/D/joins/prop-clearances.log)

## Reproduce

Regenerate a map’s Studio project with `python3 maps/<key>/gen.py`, then run `oymap fmt`, `oymap validate` and build and install through the Hesper assembler or Studio CLI. The current `openyamm-studio/build-hesper/oymap` preserves the native signed experience shadow field for high-XP placed monsters. Use the map’s `output/hesper_hive/locks/hh_<key>.lock` and `tools/slot.sh 8` for a Studio build.

From the repository root `python3 level_generation/projects/hesper_hive/maps/bake.py d01 d02 d03 d05` bakes and installs all four indoor maps. `python3 level_generation/projects/hesper_hive/tests/decoration_targets.py output/hesper_hive/root` checks their decoration targets. The walking scenarios are `maps/<key>/playtest.yml`. Run `build-hesper/game/openyamm --asset-root <absolute-root> --headless-run-scenario <absolute-scenario>` in a 6 GB slot. Each scenario starts with the incoming MM6 party and loads its Hesper map.

`python3 level_generation/projects/hesper_hive/tools/capture_dungeons.py d01 d02 d03 d05` writes the room photographs, saved encounters, native logs and contact sheets to `output/hesper_hive/D`. The ordered tours and their checkpoint assertions are checked in with each map. The older `D/d01_tour` contains the original MM6 block-out.

Add `--joins <label>` to photograph the fixed close-up positions in `maps/<key>/join_tour.yml`. Images and contact sheets go to `output/hesper_hive/D/joins/<key>/<label>`. `tests/texture_joins.py` checks the actual fitted BLV/ODM corners and underlying alloy phase. `tests/indoor_prop_fit.py output/hesper_hive/root` reads the native decoration positions, bound meshes and room geometry. Run the additional iris and chest scenario in `maps/d02/feed_store.yml` through the same headless game entry point.
