# Finishing a map

A map that Map Studio built from a project is mostly right. What is left are finishing touches: a barrel half in
the floor, a brazier in a hallway, a chest nobody can reach, a dark room. Finish each map in three passes, in this
order: the automated checklist, the visual checklist, then the player pass. Below `O=openyamm-studio/build/oymap`,
`A=assets_dev`, `M=<mod repo>`, `W=mm6|mm7|mm8`, `P=$M/studio/<project>` (as in [the root](README.md)).

## 1. The automated checklist

```bash
$O audit $P --assets $A --dressing --reach --solve            # the project: builds a private copy, reads it
$O audit <stem>.blv --world $W --assets $A --mount $M/output/mount --strict --reach --solve --dressing   # as installed
$O audit $P --assets $A --dressing --reach --solve --json     # the same for a script: findings[] of
                                                               # code, severity, message, hint, object
```

Run it after every batch of edits. Every **error** must go. One kind of overlap is not yours to fix: a model copied
as it is from a shipped map (a sketch structure `kind: model` with `from: {map, models}`, as the example's boat)
brings the shipped model's own faces in one plane; the audit compares the copy with the shipped models face by face
and says each such pair as `info` ("as the shipped model ..."). Change the copy and its pairs are errors again. Every **warning** is fixed, or kept with one line under
"Dressing exceptions" in the project's README.md saying why (a set piece, a water creature). `object` names what to change: the project's id (`deco:brazier2`) when the
audit reads a project, else the map's own number (`decoration 12`, `item 4`, `spawn 2`, `actor 3`, `chest event 7`;
look the number up in `$P/ids.lock.yml`). `--reach` and `--solve` feed the unreachable checks; `--dressing` turns the
dressing and finishing rules on.

The finishing rules (`finish.*`):

| Code | Severity | What it means | Fix |
|---|---|---|---|
| `finish.sunk` | error / warning | A decoration's or an item's base lies under the floor or ground at its middle: an error when the floor hides half of a decoration (24 or more), a warning from 16 (96 for trees, rocks and plants). | Set its `floor_height` to the floor, or move `at` off the step. |
| `finish.floating` | warning | Outdoors, a decoration without collision (flowers, small plants) or a tree or rock stands more than 24 over the ground or the model under it. | Lower it onto the ground (drop `floor_height`), or say `hangs: true` when meant. |
| `finish.narrow` | warning | In a passage (walls on both sides under 400 apart, there and 128 ahead or behind), a prop, with the props beside it, leaves no gap of the party's width (74, twice the game's party radius 37). | Move it against a wall, or into a room. |
| `finish.fire_in_way` | warning | A standing fire or light (brazier, flambeaux, campfire, beacon, candelabrum, a torch or lantern on a pole) in a hallway, or within 128 in front of a doorway, a door or a house door. Torches and lanterns within 24 of a wall count as wall-mounted and are left alone. | Move it into a room or a niche, or beside the opening; light hallways from the walls. |
| `finish.overlap` | warning | Outdoors, two props more than 8 into each other, or a prop more than 8 into a building's wall (indoors `prop.overlap` and `prop.wall` say this). | Move one apart by the overlap. |
| `finish.monster_in_geometry` | warning | A placed monster or a monster spawn point with no floor under or over it, or more than half its radius into a wall. | Move it to the room's open floor. |
| `finish.monster_off_floor` | warning | A placed monster more than 64 over the floor under it: unless it flies, the game stands it on that floor as the map starts (it was meant for a ledge beside it). | Put it on the ledge meant, or keep the height only for a flyer. |
| `finish.unreachable` | warning | A chest, an item, a treasure spawn, or (without `--solve`) a monster in a sector that neither the walk with every door open nor the solve (levers, keys, teleports) reaches. With `--solve` the stranded monsters are `reach.stranded`. | Open a way there, or move the thing to a room the party reaches. |
| `finish.slope` | warning | Outdoors, an item or a prop on ground too steep to walk: the party slides off before it gets there. | Move it to level ground. |
| `finish.water` | warning | Outdoors, a monster spawn, a placed monster, a prop or an item in water (not on a bridge or a pier). | Move it onto land, unless it is a water creature or a water plant. |

The older rules that `--dressing` also runs, for the same pass:

| Code | Means |
|---|---|
| `support.floating`, `support.overhang`, `support.edge` (errors) | A prop in the air, half over an edge, or on a step's edge. |
| `thing.floating` (warning) | An indoor decoration over its floor that does not hang (`hangs: true` when it does). |
| `prop.overlap`, `prop.wall`, `prop.squeeze`, `item.hidden` | Indoor props into each other or into a wall, a gap too tight, an item inside a prop. |
| `dressing.door`, `dressing.doorway`, `dressing.walking_line`, `dressing.wall`, `dressing.clump`, `dressing.road` | Props in a door's swing, a doorway, the line between two openings, against a wall the wrong way, in clumps, on a road. |
| `chest.look`, `chest.entrance`, `chest.facing`, `chest.placement`, `chest.title` | Chests that look wrong, block an entrance, face a wall, stand badly or lack a title. |
| `reach.sector`, `reach.spawn`, `reach.stop`, `reach.stranded` | What the walk and the solve do not reach, and where they stop. |

Fix in the project, never in the built map, with one `oymap edit` transaction per batch (dry run first):

```yaml
# fix.yml
- op: set
  id: deco:brazier2
  fields: {at: [1520, -640]}           # out of the hallway
- op: set
  id: item:ring
  fields: {floor_height: 0}            # out of the floor
- op: remove
  id: deco:sack3
```

```bash
$O edit $P --assets $A --ops fix.yml --dry-run
$O edit $P --assets $A --ops fix.yml --author agent:<name> --label "finishing: hallway brazier, sunk ring"
$O audit $P --assets $A --dressing --reach --solve
```

`$O query $P --id deco:brazier2` shows an object's fields first. Then `bash $M/pack.sh` rebuilds and packs. A changed
indoor map loses its lighting bake (`pack.sh` says so): bake last, once the map is final ([MAPS.md](MAPS.md#lighting)).

## 2. The visual checklist

The audit does not see textures, light or taste. Take one picture of every room and outdoor area, from where the
party enters and from the far side, with the HUD off ([Game runs](../agents/GAME_RUNS.md)). A tour is a YAML file
(keep it in the project as `tour.yml`, as the example's `studio/house/tour.yml` does); `position` is the party's feet,
`yaw` and `pitch` in radians:

```yaml
output_dir: "@OUTPUT@"
exit: true
settle_seconds: 1.0
shots:
  - {name: entrance, position: [-2944, 0, 0], yaw: 0, pitch: 0.05, commands: ["render hud off"]}
  - {name: chapel, position: [-1370, 845, 0], yaw: 2.19, pitch: 0.07}
```

```bash
mkdir -p "$PWD/output/shots"
sed "s|@OUTPUT@|$PWD/output/shots|" $P/tour.yml > "$PWD/output/shots/tour.yml"
tools/run_game.sh --isolated <stem>_tour --world $W --map <stem>.blv --extra-mount "$M/output/mount" \
    --warmup 3 --seconds 150 --set video.vsync=true --set "debug.screenshot_tour_path=$PWD/output/shots/tour.yml"
```

Read every picture at full size and look for:

- **Props**: floating, sunk, poking through a wall, a table or another prop; a chest or a pile in a doorway.
- **Textures**: seams where two faces meet, stretched or squashed textures (`texture.squashed` in the audit), the
  wrong texture for the room's theme, a visible tiling pattern on a large wall.
- **Light**: a room too dark to read, or flat and overlit; a fire or a torch without light; light leaking under a
  door.
- **Scale**: doors, steps, tables and beds the size of the party; ceilings neither cramped nor hangar-like.
- **Fill**: an empty room with nothing to find or look at, or one so crowded the party has to weave.
- **Reading**: every door, switch, lever and chest recognisable as one from a few steps away; the way on visible.

Fix what you see in the project, rebuild, take the same tour again and compare the pictures before and after.

## 3. The player pass

The author (or another player) plays the map and marks what is wrong where it is:

```bash
tools/run_game.sh --isolated <stem>_play --world $W --map <stem>.blv --mods $M/mods --set video.vsync=true \
    --set debug.console=true --visible --seconds 0
```

In the game's debug console (the `` ` `` key), `pin <what is wrong>` (for example `pin the brazier blocks this corridor`) writes
the note, the party's pose and a picture into `pins_inbox/` in the repository. Then the agent works the pins:

```bash
$O pins import pins_inbox --project $P               # file each pin into its project (review/pins.yml)
$O pins list $P --status open
$O pins claim $P pin:p3 --by agent:<name>            # take one before working on it
$O pins tour $P --pin pin:p3 --out output/pin_tour.yml --shots output/pin_shots   # the 'before' picture
# fix it with $O edit, rebuild with pack.sh, take the tour again: the 'after' picture
$O pins resolve $P pin:p3 --by agent:<name> --text "moved the brazier into the alcove" --picture output/after.png
$O pins reply $P pin:p3 --by agent:<name> --text "<a question, or why it stays>" --picture output/before.png
```

The player then accepts (`$O pins accept $P pin:p3`) or reopens (`$O pins reopen $P pin:p3 --text "..."`) each
resolved pin; only the player accepts. A pin the agent will not fix is answered with `reply` and the reason, or
`decline` when the player agrees. Keep the pictures worth keeping with `$O pins keep`.

## 4. Done

A map is finished when:

- `$O audit $P --assets $A --dressing --reach --solve` gives no error, and every warning left is under "Dressing
  exceptions" in the project's README.md with its reason;
- the visual checklist found nothing left to fix in the latest tour, and the tour is in the project;
- every pin is accepted or declined, none open, claimed or resolved;
- the lighting is baked on the final map and the mod's scenario still passes.
