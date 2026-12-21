# The House of the Blood Moon: the indoor Studio project

This folder is the Map Studio source of `bloodmoon.blv` (map number 9673, MM7 world) as the `bloodmoon_isle` example
mod ships it. The Studio YAML files and `ids.lock.yml` are the editable source. The Court's Rain and Ash
panels in `rooms.yml` use the mod's `bloo_rain` and `bloo_ash` face textures. Pressing the switches in the two side rooms
changes the panels to the game's `sgwater` and `sgfire`. The architecture and furniture are native BLV geometry. Studio's
reference for indoor projects is `openyamm-studio/README.md`; `oymap schema <file>` prints every field.

## The dungeon

A standalone MM7 dungeon after a supplied floor plan and
[The Arcane Library's design walkthrough](https://www.thearcanelibrary.com/blogs/news/how-to-design-dnd-maps). One
square of the plan spans 192 units.

- The party enters from the west, from the isle's shrine door. The pool divides two chapels. Press the eye at the far
  end of each chapel, in either order; the seals on the east wall of the court change to show which locks have
  released.
- The court spans 2,112 by 1,920 units. The shaft drops 512 units to an optional ossuary: a Blood Moon Ghast and
  Abbot Corvin, a Blood Moon Revenant with a name of its own (the mod's boss). The winged eye on its north wall
  returns the party; the library ledger explains the return and the hidden tithe.
- Climb the eastern stairs and open the gate. The galleries descend to two approaches to the guardian. To the north,
  the chalice heals once and poisons on further use. To the south, the lever by the cages disarms the fire grate. The
  distillery is a side room.
- Defeat the 360 HP Devil Worker, then use the altar under the skull ("break the pact"). The treasury opens beyond the
  four beds. Return by either gallery; the pool and court stay open throughout.
- Fourteen placed monsters and five encounter markers draw on skeletons, Moon clerics, the mod's Blood Moon
  Ghouls and the guardian. The
  dungeon has a 12 % rest encounter chance, map treasure level 4, Disarm 5, trap damage 2d20 and a 336-day refill.
- The red dome is visible from the rim, the two wings have different light colours and the pit return is framed by
  violet torches. The exit panel spans the wall's trim on purpose.

| Chest | Loot tier | Rolls | Gold | Trap level | Fixed items |
| --- | ---: | ---: | ---: | ---: | --- |
| Northeast cell | 2 | 2 | 100 | 0 | |
| Library | 3 | 3 | 215 | 2 | |
| Ossuary | 4 | 3 | 420 | 4 | Moon Temple Cloak |
| Distillery | 4 | 4 | 450 | 4 | |
| Treasury (`chest:tithe`) | 5 | 5 | 1,650 | 6 | Ruby Ring, Twilight Kris, the mod's Blood Moon Seal |

## What makes it the mod's map

The dungeon was first made as a stand-alone project whose west door led to Evenmorn Island. For the example mod it
was copied (the authored files only: `project.yml`, `rooms.yml`, `objects.yml`, `wiring.yml`, `ids.lock.yml`,
`lighting.json`, `playtest.yml`, `tour.yml`) and changed in six places:

1. `project.yml`: the one neighbour leads to the isle by a named entrance instead of fixed coordinates:

   ```yaml
   neighbours:
     - id: exit:isle
       to: bloodmoonisle.odm
       kind: door
       arrival: entrance:house_door
       screen: {picture: 8}
   ```

   `arrival: entrance:house_door` names an entrance of the isle's `plan.yml`. The build reads its position and
   facing from `worlds/mm7/maps/bloodmoonisle.studio.yml` in the mount, which the isle's `oymap install` writes:
   (0, -1024, 416), facing 512 (north), just north of the shrine door. So the isle must be installed into the mount
   before this project is validated or built.
2. `objects.yml`: the exit object `exit:island` (under `exits:`) leads `to: exit:isle`.
3. `objects.yml`: the treasury chest `chest:tithe` also holds the mod's quest item 14002, the Blood Moon Seal
   (`items: [143, 29, 14002]`; Studio takes the mod's item numbers as they are).
4. `wiring.yml`: the exit's `title: Return to Bloodmoon Isle`.
5. `playtest.yml`: `id: example.bloodmoon_isle.house`, and its last step checks the isle:
   `assert: {map: bloodmoonisle.odm, party_position: {x: 0, y: -1024, radius: 160}}`.
6. The mod's own monsters, the Blood Moon Ghouls (the mod's `tables/monster_*.yml`, 20401-20403), named as any
   monster:
   - `project.yml`: encounter slot 3 is `{monster: Bloodmoon Ghoul, tier: 1, ...}` (the family's picture name
     without its tier letter), and `objects.yml` `spawn:ghouls` (tier b) draws from it round the idol;
   - `objects.yml` places `monster:ossuary_ghoul` (`monster: Bloodmoon Ghoul A`) and `monster:revenant`
     (`Bloodmoon Ghoul C`, `name: Abbot Corvin`, `group: 62`, `hp: 264`) in the ossuary. The name is the mod's own
     row of the placed monsters' names (`tables/placed_monster_names.yml`, 2001), so the game shows it in full; the
     group is what `scripts/revenant.lua` watches.

   Studio finds these names in the mount, where `pack.sh` (and the first command below) stages the mod's tables
   (`oymap mod stage <mod> --assets assets_dev --mount <mount>`). `oymap edit`, `validate` and `build` read them
   with `--mount <mount>`.

`ids.lock.yml` was kept, so the dungeon keeps its event numbers (the exit is event 5).

## Build and install

`bash pack.sh` does all of this and copies the results into the mod. By hand, from the mod repository's root (the
demo repository's root, or `examples/mods/bloodmoon_isle/` in the OpenYAMM checkout), with the variables of the isle's
step 5 (`../isle/README.md`; repeated below) and after its steps 1-5 have installed `bloodmoonisle.odm` into the same
mount:

```bash
OPENYAMM="$(realpath ../openyamm)"  # the OpenYAMM checkout; in it, for the example itself: "$(realpath ../../..)"
o="$PWD/output"                      # in the OpenYAMM checkout: "$OPENYAMM/output/bloodmoon_isle", as its pack.sh
oy="$OPENYAMM/openyamm-studio/build/oymap"
A="$OPENYAMM/assets_dev"
h="$PWD/studio/house"
"$oy" mod stage mods/bloodmoon_isle --assets "$A" --mount "$o/mount"
"$oy" fmt "$h"
"$oy" validate "$h" --assets "$A" --mount "$o/mount"
"$oy" build "$h" --assets "$A" --mount "$o/mount" --out "$o/house_build"
"$oy" install "$h" --build "$o/house_build" --mount "$o/mount" --assets "$A"
```

- Always pass `--out`: without it `oymap build` writes into `$h/build/`, which is not part of the example.
- `validate` needs `--mount` to resolve `entrance:house_door`; it prints `oymap validate: no issues`.
- `build` prints `built bloodmoon.blv: 24 rooms, 2344 faces, 24 portals, 14 doors, 30 lights, 5 spawns, 28 events,
  5 chests` and a `contact faces not built: 101` note. It writes `bloodmoon.blv`, `bloodmoon.scene.yml`,
  `bloodmoon.lua` and `build.json` into `$o/house_build`.
- `install` writes `worlds/mm7/maps/bloodmoon.blv`, `.scene.yml`, `.studio.yml`,
  `worlds/mm7/events/maps/bloodmoon.lua` and the 9673 row of `engine/data_tables/map_stats.txt` into the mount, next
  to the isle's files and rows.
- The exit's Lua in the installed `bloodmoon.lua` reads
  `evt.MoveToMap(0, -1024, 416, 512, 0, 0, 0, 8, "bloodmoonisle.odm")`.
- On our machine every heavy job runs through `tools/heavy.sh <cap GB>` (a memory guard for Linux with systemd);
  elsewhere run the commands as they are.

## Lighting

The dungeon's bake lives in this folder's `bake/`: `bloodmoon.lighting` and its recipe `bloodmoon.bake.json`, made
with `lighting.json` (world, map, texel size, samples, bounces, light size, ambient, the stained glass emitter; every
field: `docs/INDOOR_BAKED_LIGHTING.md`, "Bake"). `pack.sh` checks the hashes the bake recorded (the packed
`bloodmoon.blv` and `.scene.yml`, the recipe, every texture) and copies it into the mod's `maps/`, or, when one
changed, takes it out of `maps/` (the game does not load an indoor bake of other geometry), names the changed files,
prints the bake command and exits with status 1. To bake again after changing rooms, textures or lights (Blender
with Cycles; the game built, since the baker asks it for the scene):

```bash
HEAVY=16 bash bake.sh house
bash pack.sh
```

`bake.sh` installs the build `pack.sh` left in its output folder's `builds/bloodmoon/` into a private asset root (a
`cp -al` copy of `assets_dev` named `assets`, with `assets_source` linked beside it for the original textures), runs
`tools/lighting/bake_indoor.py -- --assets <root> --profile lighting.json --output <stage>/bake` and keeps the result
in `bake/`. The bake is deterministic: baking the same BLV again gives the same bytes (checked 2026-12-20, under a
minute).

## Checks

```bash
"$oy" audit bloodmoon.blv --world mm7 --assets "$A" --mount "$o/mount" \
    --strict --reach --solve --dressing --lights --textures --doors
SDL_AUDIODRIVER=dummy "$OPENYAMM/build/game/openyamm" --user-data "$o/run_house" --asset-root "$A" \
    --world mm7 --extra-mount "$o/mount" --headless-run-scenario "$h/playtest.yml" --scenario-no-color
```

- Audit: exit status 0 with two infos (`texture.squashed` on 8 plain stone faces of `t5bs`, `click.silent` on
  event 25, the spent altar, after the pact is broken).
- Playtest: 61 steps walk the route, check both gate states, save and reload, take all five chests, test the live
  and disarmed grate, use the chalice and verify the boss lock, then use the exit; it ends on `bloodmoonisle.odm` at
  (0, -1024, 417) facing 512 and prints `Scenario passed: example.bloodmoon_isle.house`. It uses immortality, clears
  enemies automatically and calls events by number; it does not measure fight difficulty or mouse aiming.
- `tour.yml` is a screenshot tour of the dungeon (`@OUTPUT@` is the absolute screenshot folder); run it as the
  isle's step 9 does with `--map bloodmoon.blv`.
