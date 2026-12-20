# The House of the Blood Moon

A standalone MM7 dungeon built in OpenYAMM Map Studio from the supplied floor plan and
[The Arcane Library's design walkthrough](https://www.thearcanelibrary.com/blogs/news/how-to-design-dnd-maps).
The Studio YAML files and `ids.lock.yml` are the editable source. All props, textures, monsters and sounds come
from local OpenYAMM content. The architecture and furniture are native BLV geometry.

## Play

Run `level_generation/projects/bloodmoon/play.sh` from the checkout. It opens a private session with the local
new-game settings and leaves your saves alone. To play with an established party, pass `--save /absolute/path/to/party.oysav`.
An equipped midgame party is the intended starting point. The launcher prints the session directory.

The launcher reads `output/bloodmoon/mount`. The ZIP at `output/bloodmoon/bloodmoon.zip` contains that directory.
Extract it under `output/bloodmoon` to replace a missing mount. Keep the scene, Lua, lighting and map table with the BLV.
The mount includes a snapshot of the development map table with row 9673 added. Use it with this checkout.
There is no new entrance on an existing outdoor map. The west door leads to Evenmorn Island.

## Route and rewards

- The party enters from the west. The pool divides two chapels. Press the eye in the far end of each chapel,
  in either order. The seals on the east wall of the court change to show which locks have released.
- The court spans 2,112 by 1,920 units. The shaft drops 512 units to an optional ossuary with two wights.
  Use the winged eye on its north wall to return. The library ledger explains the return and the hidden tithe.
- Climb the eastern stairs and open the gate. The galleries descend to two approaches to the guardian.
  To the north, the chalice heals once and poisons on further use. To the south, the lever by the cages
  disarms the fire grate. The distillery is a side room.
- Defeat the 360 HP Devil Worker, then use the altar under the skull. The treasury opens beyond the four beds.
  Return by either gallery. The pool and court stay accessible throughout.
- Fourteen placed monsters and five encounter markers draw on skeletons, Moon clerics, wights and the guardian.
  The dungeon has 12% rest encounter chance, map treasure level 4, Disarm 5, trap damage 2d20 and a 336-day refill.

| Chest | Loot tier | Rolls | Gold | Trap level | Fixed items |
| --- | ---: | ---: | ---: | ---: | --- |
| Northeast cell | 2 | 2 | 100 | 0 | |
| Library | 3 | 3 | 215 | 2 | |
| Ossuary | 4 | 3 | 420 | 4 | Moon Temple Cloak |
| Distillery | 4 | 4 | 450 | 4 | |
| Treasury | 5 | 5 | 1,650 | 6 | Ruby Ring, Twilight Kris |

## Rebuild and verify

Run these commands from the repository root. Use a fresh output directory to refresh the map table after base
content changes. The lighting pass is optional. Rebuild it after changing geometry or illumination.

```bash
p=level_generation/projects/bloodmoon
o=output/bloodmoon
oy=openyamm-studio/build/oymap
"$oy" validate "$p" --assets assets_dev
tools/heavy.sh 8 "$oy" build "$p" --assets assets_dev
tools/heavy.sh 8 "$oy" install "$p" --mount "$o/mount" --assets assets_dev
tools/heavy.sh 8 "$oy" audit bloodmoon.blv --world mm7 --assets assets_dev --mount "$o/mount" \
    --strict --reach --solve --dressing --lights --textures --doors
tools/heavy.sh 6 build/game/openyamm --user-data "$o/run" --asset-root assets_dev --world mm7 \
    --extra-mount "$o/mount" --headless-run-scenario "$p/playtest.yml" --scenario-no-color
```

For the Blender bake, make a private root as in Studio's slice test. The installer writes the map and its row
in that root. Keep the linked base files read-only. The baker resolves the original textures through the sibling
`assets_source` link. The following uses a fresh temporary directory on the same filesystem.

```bash
stage=$(mktemp -d "$PWD/output/bloodmoon-bake.XXXXXX")
ln -s "$PWD/assets_source" "$stage/assets_source"
cp -al assets_dev "$stage/assets_dev"
tools/heavy.sh 8 "$oy" install "$p" --root "$stage/assets_dev"
tools/heavy.sh 16 blender --background --factory-startup --python-exit-code 1 \
    --python tools/lighting/bake_indoor.py -- --assets "$stage/assets_dev" \
    --profile "$p/lighting.json" --output "$stage/bake"
cp "$stage/bake/bloodmoon.lighting" "$stage/bake/bloodmoon.bake.json" "$o/mount/worlds/mm7/maps/"
```

The 61-step scenario walks the route, checks both gate states, saves and reloads, takes all five chests,
tests the live and disarmed grate, uses the chalice, verifies the boss lock and confirms travel to Evenmorn.
It uses immortality, clears enemies automatically and invokes event IDs. It does not measure fight difficulty
or test mouse aiming. Studio's strict audit and solver reports are in `output/bloodmoon` alongside the plan,
isometric view, interaction list and screenshots. The tour uses `@OUTPUT@` for the absolute screenshot directory.
The red dome is visible from the rim, the two wings have different light colours and the pit return is framed
by violet torches. Studio notes uneven texture scale on eight plain stone faces and a silent repeat click on
the spent altar. The exit panel intentionally spans the wall's trim.
