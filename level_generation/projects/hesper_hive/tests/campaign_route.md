# The Hesper campaign route (lane V-Q)

`campaign_route.yml` plays Hesper end to end in one headless scenario, from the finished MM6 save to the party back
in Enroth with the planet cleansed. Map moves are real: every door is entered through its click or event and the
travel dialog. The run moves between maps with `follow_map_move`. Saves and loads are used only where a piece already
used them (the route's door peeks, the crown reload, the checkpoints).

It is generated: edit the pieces or `tools/gen_campaign.py`, never the YAML.

```sh
cd level_generation/projects/hesper_hive
python3 tools/gen_campaign.py         # rewrites the three scenarios and checks their keys against the loader
tests/run_campaign.sh                 # the full run (one 6 GB slot); log output/hesper_hive/V-Q/campaign/full.log
tests/run_campaign.sh map2            # from the full run's map-1 checkpoint, to rerun map 2 alone
```

Rerun the generator after any piece changes: a Kreegfall or Vharakesh rebuild (rerun their `gen_playtests.py`
first), a dungeon playtest, or the slice route. The generator stops with a message when `encounter.yml`'s actor
indices no longer match the installed Kreegfall scene. `--check FILE...` checks any scenario's keys only.

## Expected length

The file has about 2,100 steps: 750 on Kreegfall and D01-D07, 1,370 for the Gap, Vharakesh, D08-D14 and home. Logged
single runs give the scale. The slice route (180 steps) took under a minute and Kreegfall's walk 45 s. Vharakesh's
route (438 steps) finished in 12 minutes of wall time, slot wait included. The dungeon playtests take a few minutes
each. Expect **30 to 60 minutes** for the full run. `run_campaign.sh` stops it after two hours. A failure stops at
the first failing step. Rerun from the checkpoint (`map2`) when the failure is past the jaw gate.

## Order and sources

| Part | From |
| --- | --- |
| The MM6 ending save, Town Portal's Web tab, the Kreegfall arrival, the Lantern, Beachhead, the twelve pods | `tests/slice_route.yml` (up to its `time set`) |
| Ash before the cleansing (`weather status` shows `precipitation=ash`) | new, H-84 |
| Raze Ashgate, Ashgate's first cask, the Creep beacon, Ashjaw | `maps/kreegfall/encounter.yml` segments (Ashjaw's daytime `hidden` assert dropped: the save's hour decides it) |
| The road legs from Gate Mesa to D01, D02, D05, D03, D04, the Gap fort, D07, D06 | `maps/kreegfall/walk.yml` segments |
| D01, D02, D05, D03: the slice route's door click and travel dialog; D01, D02, D05 out by the slice route's exits | `tests/slice_route.yml` |
| D04, D06, D07: a pose before the door and its map event (as the Vharakesh route enters doors) | `maps/kreegfall/gen.py` DUNGEONS, the installed map Lua's event ids |
| Each dungeon from its arrival (D03, D04, D06, D07 leave by their own exits) | `maps/dNN/playtest.yml` without its `new_game_flow` header |
| Break the Gap Fort | `tests/vw_gap_link.yml`'s pose and clear (no `min`: the walk up the canyon may already have cleared the fort) |
| Map-1 bits assert and the checkpoint `saves/hh_campaign_map1.oysav` | new |
| The jaw gate, the Gap mouth, the Shelf, every door, the Crown, Hornholt, back through the Gap | `maps/vharakesh/route.yml` |
| Burn the Pods: the Shelf (rows 10360-10367), Purge the Ruins (the Ruin Warden, 10349) | new: the route does not play them |
| D08-D12: in by the route's door event, the playtest, out by its exit, then back on the door pose the route continues from | route segment + playtest |
| D13 then D14 (the Queen, the finale, the Ascent Root) from the route's "Kill the Ship" slot | route's D13 door + both playtests |
| The crater shot (10 s), the cleansed bits, no ash on Vharakesh; the route's shaft peek into D14 after the finale | new, H-79 / H-84 |
| Kreegfall without ash, the Lantern's "Hesper: cleansed." and "a frozen moon" | new, H-79 (c, e) |
| Camp on Gate Mesa, Town Portal's Web tab to Enroth, save and load, every Directive bit | `tests/slice_route.yml`'s ending, then new |

## What the composition changes

- The Vharakesh route sets QBits through the console where map 1 or a dungeon would. Here they come from play. The
  route's `qbit set 120055` is dropped: the Gap fort is cleared on Kreegfall. Its Wards step (`qbit set 120005 120070
  120071 120016 120017 120054`) becomes an assert of the same bits. Its `qbit set 120027` (Kill the Ship) is replaced
  by D13 and D14 themselves.
- The Crown Shield is already down when the route reaches the south pass. Ward III breaks in D10 with Wards I and II
  already broken on map 1, which completes Break the Crown there. The route's `sprite_shown` assert for the dome and
  curtains becomes `sprite_hidden`.
- D13 and D14 are played after D11 and D12. The route only peeks into D13 (save, in, load back), and D14 is reached
  through D13's Descent. The route's later shaft peek into D14 still runs, after the finale.
- After each Vharakesh dungeon the party is set back on the door pose it had after the route's save and load. The
  route's next leg is tested from there.
- The ending makes room before the camp: after fourteen dungeons the packs are full, a reward the packs had no room
  for waits on the cursor (MM's rule), and a held item keeps the member selection from changing. The route drops
  spare ordinary loot (ids under 10000, never Hesper's) until the held item fits (lane V-Q's first runs).
- Before the camp the High Priest casts Cure Insanity on every member. The Hive Queen's blows carry Insane, and
  immortal mode stops damage, not conditions. An insane member rests to 0 spell points, and the camp asserts member 0's
  spell points. Without the cure the route passed only when member 0 happened to stay sane (2 of 7 runs, lane RT).
- The crater shot's once-flag is the saved global `hh_crater_shot` (H-93), checked with a `lua_event`.
- `HESPER_ROOT=<root> tests/run_campaign.sh ...` runs it on another root (a private snapshot).

## Risks V-Q should expect on the first run

- Town Portal's Web tab is clicked at fixed points (`hud_click(130, 280)`, `(520, 365)`, from the slice route).
  Beacons 3 and 4 and the cleansed planet change the star chart. If the click misses, take the points from a capture.
- The Lantern's topic labels ("Planet status", "Signal") come from the slice route. Map 2 adds "The Crown" and
  "Implants", which should not move them.
- Hornholt's muster happens on the first Vharakesh load after D10, not on the route's console bits. The route's
  `actor_visible 249 hidden: false` checks it.
- A playtest that never met the campaign's state can trip on it. D10 runs with Wards I and II already down, and the
  map-2 dungeons run with the level-60 MM6 party. Fix the piece, not the campaign.
