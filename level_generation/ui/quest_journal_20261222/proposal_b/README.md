# B: The Atlas

**Idea.** Place comes first. Pick a land, then a region from the strip of map thumbnails; the region's own map stands in
the middle with its quests pinned at the real doors and dungeon entrances. The list beside the map and the pins select
each other, and the description with giver and hand-in opens under both.

**The request, point by point**

- *List per location, per continent*: land tabs, region strip, one list per region. Cards show done of total (by where a
  quest is given) and gold and grey `?` counts (by where you must go now, like the game's own markers).
- *Finished, in progress*: gold `?` ready, grey `?` open, tick done, cross closed, diamond not met. The four counters over
  the list also hide or show each kind.
- *Description and place on click*: text, items to bring, giver and hand-in with portrait and house; the reward only once
  done; "Their words" repeats the giver's speech. The corner button opens the large map with zoom.
- *From data*: everything is computed from the shared data. No objective markers, no geography between regions.

**Hard cases**

- *Several quests at one door*: one badge with a count of its leading state (`+` = others besides); a click lists them.
  *Close doors*: badges are pushed apart and tied to a dot at the true spot.
- *Given here, handed in there*: listed in both regions while open. The giver's map shows an arrow badge, the other map
  the `?`; the description has a small cut-out of the other map that jumps there. Two ends on one map get a dashed line.
- *Dungeons*: arch-shaped badge at the entrance. *No position*: a "not on the map" note lists them, and the selected quest says
  why. Quests without a region go to "Elsewhere".
- *No map image* (Chedian, the Oracle): a board with one mark for each quest takes the map's place.
- *144 rows in Chedian*: they are journal steps; rows with one title are one quest, which leaves 84. The strip lists their
  cities (the giver's, else the hand-in's) and scrolls. A land without any places (Xeen, 122 quests) is one large board
  with a wide list; more than 20 unmet quests in one place become one line.
- *Unmet*: `rows` lists "???" without pins, `count` folds them into one line, `hint` adds diamond pins and the house to ask
  at. Regions with no quest met yet are darkened. Search leaves unmet quests out and says so.
- *Long titles* wrap to two lines. *No title*: the first two lines of the journal sentence stand in (`titles=0`).
- *Prices 1515-1523* are left out of lists and counts; quest 1140 names the stables still to agree while it is open.

**Use.** Mouse: click, wheel scrolls the list and zooms the map, drag pans. Keyboard (the pad's D-pad would do the same):
Up/Down in a column, Left/Right between regions and list, PageUp/PageDown (shoulders) for lands, Enter for the large
map, Escape back. Touch: rows are 42 px or more; single badges are 32 to 38 px, so the list is the
safe target.

**Native work.** A new Quests view in the journal (thumbnails, clipped map, badges, two scroll lists, search shared with
the trainer finder) and its `journal.yml` layout; a generated `quest_places` table and a `Title` column; the save needs the
time each quest was given, finished or closed. "Darkened" needs the visited maps (the study infers them). Thumbnails need small
mips of the map images. Badge spreading is a short loop run when the region or zoom changes.

**Weaknesses**

- Weakest where data is thin: Chedian has cities but no maps or positions, so there the idea falls back to a board and a
  list. "Frosgard" and "Frosgard City" are separate places in the data, which makes its strip long.
- "What can I do now" across a land takes reading the strip; there is no single list of all open quests except by search.
- Three regions of the screen compete; the list column is narrow (about 21 letters a line) and the map is 476 px.
- With `spoilers=rows` a new game shows nearly empty maps; `hint` suits this design best.
- Card totals count where quests are given, `?` counts where they are handed in. It is right, but has to be learnt.
- The four "Shared" quests belong to no land and are not shown. Own notes (OY-56) are not covered.

Extra parameters: `titles=0`, `progress=sample` (invented progress for Chedian, to show the board and long titles),
`xeen=1`, `region=<name>`, `quest=<id>`, `spot=<id,id>`, `says=1`.
