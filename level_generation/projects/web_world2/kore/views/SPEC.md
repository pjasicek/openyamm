# Kore intended views: what each list holds (2026-12-04)

An intended view is a painting of one part of one map, from a camera the game can stand at, showing what that
part should look like when built. On Hesper the paintings matched to fixed tour cameras did more to calibrate the
built maps than any number did (`hesper_hive/CALIBRATION.md`, `hesper_hive/concept/kreegfall_art/index.md`): every
round of map work ended with a sheet, painting left and game capture right, from the same camera. Kore gets the same
thing for every outdoor map and every dungeon, drawn from the baseline (the rooms, sites and positions in
`kore/baseline/world/*.yml`), not from the concept.

The older concept paintings in `kore/art/raw/` (one a dungeon, seven a deck) stay as mood. Where an intended view and a
concept painting disagree, the intended view wins, because it is drawn from the baseline.

## Files

| File | Written by | Holds |
| --- | --- | --- |
| `views/decks.yml` | the deck agent | Firstleaf and Lastleaf: one overhead atlas each and 12 eye-height views each |
| `views/dungeons_a.yml` | dungeon agent A | R00 (the Rind, 7 views), D01 to D07 |
| `views/dungeons_b.yml` | dungeon agent B | D08 to D14 |
| `views/make_views.py` | the orchestrator | Reads the three lists, draws each view's plan with its camera, writes the Codex briefs |
| `views/raw/<id>.png` | Codex | The paintings (git-ignored, as `art/raw/`) |
| `views/README.md` | the orchestrator | The index the lanes read: every view, its camera, what it targets, how it is built |

## How many

- Each deck: 1 atlas (overhead, north up, the whole walled deck) and 12 eye-height views that together show every
  zone, every dungeon door, the arrival, the Season Lock gate, one halt with the monorail, one Cradle, the two bosses'
  grounds and the walls with the lamp.
- R00 the Rind: 7 views.
- A dungeon of size S: 3 views; M: 4; L: 5 (size from `dungeons.yml`). Every dungeon's set: the entry room, each named
  big room, the boss arena, and its signature (a pool, a vista through glass, the look of an ambush space before it
  goes off). At most one view a dungeon may be a **moment**: the ambush or set piece happening (a slab falling with
  bodies dropping, a wall bursting, a floor flooding), so lanes D, C and E have a target for the effect.

## One entry

```yaml
- id: d04_v2_palm_hall          # <map key>_v<n>_<slug>; map keys: first, last, rind, d01 ... d14
  map: kr_d04.blv
  title: The Palm Hall
  kind: room                    # atlas | landmark (outdoor eye height) | room (indoor eye height) | moment
  room: 3                       # indoor: the room's n in dungeons.yml; outdoor: the zone's name
  camera:
    at: [1024, -2048, 176]      # map units. Indoor: x east, y north, z = room floor z + 176 (party eye). Outdoor:
                                # cell [x, y] on the deck's grid (x east, y south) plus `z` = ground height + 176
    yaw: 90                     # degrees: 0 east, 90 north, 180 west, 270 south (the tour's yaw is this in radians)
    pitch: 0                    # degrees, negative looks down; keep within -15 to +15 unless the view is a look up/down
  light: "Held 08:30 (lamp due east at 40 degrees) ... / indoor: lit by the glass roof's daylight panels, warm"
  in_frame: >-                  # what the camera sees, left to right, near to far, with sizes and distances from the
                                # baseline (room box, ceiling height, openings, pools, props, breakables, the next room)
  paint: >-                     # the Codex prompt body for this one image (see "The paint text")
  built: >-                     # how the map lane builds what is in frame: sectors/BModels, tile set faces, props,
                                # decorations, lights, liquids, sky; name the baseline item where there is one
  checks:                       # 3 to 5 things a game capture from this camera must show to pass the sheet
    - "..."
  refs: [d04_glasshouse, t02_glasshouse]   # older paintings in kore/art/raw/ to attach for the look (1 to 3)
```

The outdoor lists add `deck: first | last` and give `camera.at` as `[cell_x, cell_y, z]`.

## The camera

- The game's camera has a 60-degree vertical field of view (`IndoorRenderer.cpp:72`, `OutdoorGameView.cpp:333`). The
  paintings are 1536 by 1024 (3:2), so 82 degrees across; the gate sheet crops the game's 1600 by 900 frame to its
  middle 1350 by 900, which is the same view.
- Eye height is 176 over the floor (the party, `dungeons.yml` `rules`). Stand the camera where the party can stand:
  on a floor, not inside a wall, not over a pool, not on a vista's sky.
- Choose cameras that show the most of what was designed: down the long axis of a big room, from a door into the
  room, from a rise over a deck zone. Check with the room box and the ceiling height that what you name is in frame
  (82 degrees across, 60 up and down).
- Outdoors the view reaches about 158 cells (`view_distance` 5, K-37 amending K-36): the far wall reads as a pale
  band from the terrace; haze thickens from about 87 cells.

## The paint text

Written for Codex image generation, which also reads `kore/art/STYLE.md` (the shared look, always attached) and a
plan of the map with this camera's position and view cone drawn on it (made by `make_views.py`). It says:

1. **The lens and stand**, in plain words: "first-person game camera at human eye height, 60-degree vertical field of
   view, level" (or "tilted slightly down"), where it stands and which way it looks.
2. **What is in frame, near to far, in sizes a painter can use**: "the hall is 40 m long and 12 m high";
   the party is 192 units tall, so use metres = units / 100 (round). A dungeon door is
   about 4 m, a big room 20 to 40 m, a deck wall 41 m high (4,096), the First Tree's trunk 20 m across.
3. **The light**: where it comes from (the lamp disc's direction and height outdoors at the held hour; the room's
   lit sources indoors) and the key (bright morning, gold afternoon, cold blue night on the Rind, dim warm interior).
4. **The materials** of the tile set (`T_INVENTORY.md`, `environment.yml`): name them.
5. **Buildable**: big flat walkable floors, walls that are planes, ceilings at their height, repeated props. Nothing a
   low-poly BLV or ODM cannot hold: no organic caves with overhangs unless the room is built that way, no thin
   tangled detail as the main shape.
6. **Creatures only** in a boss arena (the boss, as lane C's target) or a moment. Never people, never text.

Keep each paint text 90 to 180 words.

## Rules

- Draw only from the baseline: `dungeons.yml` and `dungeons.md` (rooms, links, notes), `outdoor.yml` and `outdoor.md`
  (zones, sites, heights, water, trees), `breakables.yml` and `breakables.md` (what breaks, pools, ambush spaces),
  `environment.yml` and `environment.md` (light, held hours, mist, weather, hazards), `combat/placement.yml` and
  `combat/bosses.md` (which boss stands where). If the baseline is silent about something in frame, keep it plain.
- Write YAML that loads (`python3 -c "import yaml; yaml.safe_load(open(F))"`).
- Do not change any baseline file, lane document or any other list. Write only your own list.
- No git commands.
